from __future__ import annotations

import ast
import csv
import json
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation.allocation_pipeline import AllocationPipeline
from allocation.allocation_result import AllocationResult, ParticipantAllocationResult
from allocation.contribution_inputs import ContributionInputBatch
from allocation.participant_resolver import ParticipantInputResolver
from allocation.shapley_allocator import ShapleyAllocator
from allocation.utility_function import ModelUtilityFunctionBuilder
from reporting import (
    AllocationArtifactPaths,
    PRD_SIMULATION_REPORT_TITLE,
    build_metrics,
    build_run_summary,
    build_source_level_rows,
    render_demo_summary_report,
    write_allocation_artifacts,
)
from shuyuan_metering.adapter import weighted_shuyuan_to_contribution_input_batch
from shuyuan_metering.rules import weight_medical_shuyuans
from shuyuan_metering.schemas import MedicalFieldShuyuan


def sample_allocation_result() -> AllocationResult:
    return AllocationResult(
        participant_results=(
            ParticipantAllocationResult(
                participant_id="participant-2",
                participant_display_name="Participant Two",
                raw_contribution=3.0,
                normalized_share=0.3,
                allocated_amount=30.0,
            ),
            ParticipantAllocationResult(
                participant_id="participant-1",
                participant_display_name="Participant One",
                raw_contribution=7.0,
                normalized_share=0.7,
                allocated_amount=70.0,
                diagnostics={"note": "reviewed"},
            ),
        ),
        total_allocated_amount=100.0,
        diagnostics={"normalization": "complete"},
    )


def test_full_mvp_path_writes_reporting_artifacts(tmp_path: Path) -> None:
    expected_total_amount = 120.0
    weighted_shuyuan = weight_medical_shuyuans(
        (
            MedicalFieldShuyuan(
                shuyuan_id="source-alpha-lab",
                canonical_name="routine_lab_measurement",
                raw_field_name="routine lab measurement",
                medical_domain="general_clinical",
                participant_id="source-alpha",
                sample_count=6,
            ),
            MedicalFieldShuyuan(
                shuyuan_id="source-beta-lab",
                canonical_name="routine_lab_result",
                raw_field_name="routine lab result",
                medical_domain="general_clinical",
                participant_id="source-beta",
                sample_count=4,
            ),
        )
    )
    prepared_batch = weighted_shuyuan_to_contribution_input_batch(
        weighted_shuyuan,
        participant_display_names={
            "source-alpha": "Source Alpha",
            "source-beta": "Source Beta",
        },
    )
    allocation_input = ContributionInputBatch(
        participant_inputs=prepared_batch.participant_inputs,
        total_amount=expected_total_amount,
    )
    pipeline = AllocationPipeline(
        participant_resolver=ParticipantInputResolver(),
        utility_function_builder=ModelUtilityFunctionBuilder(),
        allocator=ShapleyAllocator(),
    )

    allocation_result = pipeline.run(allocation_input)
    paths = write_allocation_artifacts(
        allocation_result,
        tmp_path,
        run_id="smoke-run",
        scenario="smoke",
    )

    assert isinstance(allocation_result, AllocationResult)
    assert allocation_result.total_allocated_amount == pytest.approx(
        expected_total_amount
    )
    assert {path.name for path in tmp_path.iterdir()} == {
        "metrics.json",
        "run_summary.json",
        "source_level_allocation.csv",
        "demo_summary_report.md",
    }
    assert not (tmp_path / "mar_adjustment.csv").exists()
    assert json.loads(paths.metrics_json.read_text(encoding="utf-8"))[
        "total_allocated_amount"
    ] == pytest.approx(expected_total_amount)

    with paths.source_level_allocation_csv.open(encoding="utf-8", newline="") as csv_file:
        rows = tuple(csv.DictReader(csv_file))

    assert rows
    assert set(rows[0]) == {
        "participant_id",
        "participant_display_name",
        "raw_contribution",
        "normalized_share",
        "allocated_amount",
    }
    assert [row["participant_id"] for row in rows] == [
        "source-alpha",
        "source-beta",
    ]
    assert sum(float(row["allocated_amount"]) for row in rows) == pytest.approx(
        expected_total_amount
    )


def test_metrics_are_computed_from_allocation_result() -> None:
    metrics = build_metrics(sample_allocation_result())

    assert metrics == {
        "participant_count": 2,
        "total_raw_contribution": 10.0,
        "total_allocated_amount": 100.0,
        "normalized_share_total": 1.0,
        "has_diagnostics": True,
    }


def test_source_level_rows_preserve_participant_output_order() -> None:
    rows = build_source_level_rows(sample_allocation_result())

    assert [row["participant_id"] for row in rows] == [
        "participant-2",
        "participant-1",
    ]
    assert rows[0] == {
        "participant_id": "participant-2",
        "participant_display_name": "Participant Two",
        "raw_contribution": 3.0,
        "normalized_share": 0.3,
        "allocated_amount": 30.0,
    }


def test_json_artifacts_are_deterministic_and_readable_after_writing(
    tmp_path: Path,
) -> None:
    result = sample_allocation_result()

    paths = write_allocation_artifacts(
        result,
        tmp_path,
        run_id="run-1",
        scenario="validation",
        metadata={"dataset_count": 2},
    )
    first_metrics = paths.metrics_json.read_text(encoding="utf-8")
    first_summary = paths.run_summary_json.read_text(encoding="utf-8")
    write_allocation_artifacts(
        result,
        tmp_path,
        run_id="run-1",
        scenario="validation",
        metadata={"dataset_count": 2},
    )

    assert paths.metrics_json.read_text(encoding="utf-8") == first_metrics
    assert paths.run_summary_json.read_text(encoding="utf-8") == first_summary
    assert json.loads(first_metrics)["participant_count"] == 2
    run_summary = json.loads(first_summary)
    assert run_summary == build_run_summary(
        result,
        run_id="run-1",
        scenario="validation",
        metadata={"dataset_count": 2},
    )


def test_markdown_report_contains_participant_rows_and_totals() -> None:
    report = render_demo_summary_report(sample_allocation_result(), title="Allocation")

    assert report.startswith("# Allocation\n")
    assert "- Participant count: 2" in report
    assert "- Total raw contribution: 10.0" in report
    assert "- Total allocated amount: 100.0" in report
    assert "| participant-2 | Participant Two | 3.0 | 0.3 | 30.0 |" in report
    assert "| participant-1 | Participant One | 7.0 | 0.7 | 70.0 |" in report


def test_default_demo_summary_uses_prd_simulation_report_title() -> None:
    report = render_demo_summary_report(sample_allocation_result())

    assert report.startswith(f"# {PRD_SIMULATION_REPORT_TITLE}\n")


def test_write_allocation_artifacts_writes_exactly_expected_files(
    tmp_path: Path,
) -> None:
    paths = write_allocation_artifacts(
        sample_allocation_result(),
        tmp_path,
        run_id="run-1",
    )

    assert isinstance(paths, AllocationArtifactPaths)
    assert {path.name for path in tmp_path.iterdir()} == {
        "metrics.json",
        "run_summary.json",
        "source_level_allocation.csv",
        "demo_summary_report.md",
    }
    assert paths.metrics_json == tmp_path / "metrics.json"
    assert paths.run_summary_json == tmp_path / "run_summary.json"
    assert paths.source_level_allocation_csv == (
        tmp_path / "source_level_allocation.csv"
    )
    assert paths.demo_summary_report_md == tmp_path / "demo_summary_report.md"


def test_source_level_csv_rows_preserve_output_order(tmp_path: Path) -> None:
    paths = write_allocation_artifacts(
        sample_allocation_result(),
        tmp_path,
        run_id="run-1",
    )

    with paths.source_level_allocation_csv.open(encoding="utf-8", newline="") as csv_file:
        rows = tuple(csv.DictReader(csv_file))

    assert [row["participant_id"] for row in rows] == [
        "participant-2",
        "participant-1",
    ]
    assert rows[0]["allocated_amount"] == "30.0"
    assert rows[1]["normalized_share"] == "0.7"


def test_empty_allocation_result_produces_valid_empty_artifacts(tmp_path: Path) -> None:
    paths = write_allocation_artifacts(AllocationResult(), tmp_path, run_id="run-empty")

    assert json.loads(paths.metrics_json.read_text(encoding="utf-8")) == {
        "has_diagnostics": False,
        "normalized_share_total": 0,
        "participant_count": 0,
        "total_allocated_amount": None,
        "total_raw_contribution": 0,
    }
    assert paths.source_level_allocation_csv.read_text(encoding="utf-8") == (
        "participant_id,participant_display_name,raw_contribution,"
        "normalized_share,allocated_amount\n"
    )
    assert "No participant allocation rows." in paths.demo_summary_report_md.read_text(
        encoding="utf-8"
    )


def test_reporting_source_does_not_import_forbidden_modules() -> None:
    forbidden_roots = {
        "auth",
        "bert",
        "database",
        "deployment",
        "frontend",
        "httpx",
        "ingestion",
        "llm",
        "mar",
        "openai",
        "pricing",
        "requests",
        "shuyuan_metering",
        "token_weighting",
        "valuation",
    }

    for path in sorted((SRC_DIR / "reporting").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_roots = {alias.name.split(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_roots = {node.module.split(".")[0]}
            else:
                continue

            assert imported_roots.isdisjoint(forbidden_roots), path


def test_reporting_source_consumes_only_public_allocation_result() -> None:
    allowed_allocation_imports = {
        ("allocation.allocation_result", ("AllocationResult",)),
    }
    forbidden_allocation_modules = {
        "allocation.allocation_pipeline",
        "allocation.contribution_inputs",
        "allocation.participant_resolver",
        "allocation.shapley_allocator",
        "allocation.utility_function",
    }
    forbidden_names = {
        "ContributionInputBatch",
        "ShapleyAllocationInput",
        "ShapleyAllocator",
        "UtilityFunctionBuilder",
    }

    for path in sorted((SRC_DIR / "reporting").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        source = path.read_text(encoding="utf-8")
        for forbidden_name in forbidden_names:
            assert forbidden_name not in source

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert not any(
                    alias.name.startswith("allocation.") for alias in node.names
                )
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.module.startswith("allocation."):
                    imported_names = tuple(alias.name for alias in node.names)
                    assert (node.module, imported_names) in allowed_allocation_imports
                    assert node.module not in forbidden_allocation_modules
