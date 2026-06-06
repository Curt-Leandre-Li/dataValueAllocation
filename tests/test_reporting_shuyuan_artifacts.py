from __future__ import annotations

import ast
import csv
import json
import sys
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation import (
    STATUS_APPLICABLE,
    STATUS_NOT_APPLICABLE,
    AllocationResult,
    AllocationSchemeResult,
    AllocationSimulationResult,
    ParticipantAllocationResult,
    ParticipantSchemeAllocation,
)
from quality_assessment import (
    PRIMARY_DIMENSIONS,
    SECONDARY_INDICATORS_BY_DIMENSION,
    QualityAssessmentResult,
    QualityDimensionScore,
    QualityMetricScore,
)
from reporting import (
    ReportAssumption,
    ReportingRunInput,
    ShuyuanReportingBundle,
    write_shuyuan_reporting_artifacts,
)
from shuyuan_metering import ShuyuanMeasurementResult


REQUIRED_ARTIFACTS = {
    "metrics.json",
    "run_summary.json",
    "source_level_allocation.csv",
    "demo_summary_report.md",
    "quality_assessment_report.md",
    "shuyuan_metering_statement.md",
    "allocation_simulation_comparison.csv",
    "allocation_confirmation_statement.md",
    "compliance_audit_summary.md",
    "assumptions.json",
    "audit_log.jsonl",
}


def quality_result() -> QualityAssessmentResult:
    dimension_scores: dict[str, QualityDimensionScore] = {}
    for index, dimension_name in enumerate(PRIMARY_DIMENSIONS):
        indicator_name = SECONDARY_INDICATORS_BY_DIMENSION[dimension_name][0]
        metric = QualityMetricScore(
            dimension_name=dimension_name,
            indicator_name=indicator_name,
            score=Decimal("80") + Decimal(index),
            weight=Decimal("1"),
            source_type="demo_fixture",
            evidence="simulated fixture",
        )
        dimension_scores[dimension_name] = QualityDimensionScore(
            dimension_name=dimension_name,
            score=metric.score,
            weight=Decimal("0.1"),
            metric_scores=(metric,),
        )
    return QualityAssessmentResult(
        total_quality_score=Decimal("86.5"),
        dimension_scores=dimension_scores,
        quality_adjustment_factor=Decimal("1.0"),
        adjustment_policy_code="quality_score_threshold_v1",
        adjustment_source_type="demo_fixture",
        assumptions=("quality result supplied by Phase 3 public contract",),
    )


def measurement_result() -> ShuyuanMeasurementResult:
    return ShuyuanMeasurementResult(
        standard_field_code="LAB_RESULT",
        display_name="Routine lab result",
        participant_id="source-alpha",
        participant_display_name="Source Alpha",
        sample_count=6,
        base_shuyuan=Decimal("10"),
        scenario_coefficient=Decimal("1.2"),
        quality_adjustment_factor=Decimal("1.0"),
        measured_shuyuan_cost=Decimal("12.0"),
        assumptions=("measurement result supplied by Phase 2 public contract",),
        base_rationale="expert base mapping",
        base_configured_by="demo expert",
        base_evidence_level="demo_fixture",
        scenario_code="general_clinical",
        scenario_rationale="general clinical scenario",
        scenario_source_type="demo_fixture",
        quality_policy_code="quality_score_threshold_v1",
        quality_source_type="demo_fixture",
        total_quality_score=Decimal("86.5"),
    )


def allocation_result() -> AllocationResult:
    return AllocationResult(
        participant_results=(
            ParticipantAllocationResult(
                participant_id="source-alpha",
                participant_display_name="Source Alpha",
                raw_contribution=12.0,
                normalized_share=0.75,
                allocated_amount=90.0,
            ),
            ParticipantAllocationResult(
                participant_id="source-beta",
                participant_display_name="Source Beta",
                raw_contribution=4.0,
                normalized_share=0.25,
                allocated_amount=30.0,
            ),
        ),
        total_allocated_amount=120.0,
        diagnostics={"source": "public allocation result"},
    )


def simulation_result() -> AllocationSimulationResult:
    return AllocationSimulationResult(
        scheme_results=(
            AllocationSchemeResult(
                scheme_id="weighted",
                scheme_name="Weighted contribution",
                allocator_type="weighted_contribution",
                status=STATUS_APPLICABLE,
                allocations=(
                    ParticipantSchemeAllocation(
                        participant_id="source-alpha",
                        participant_display_name="Source Alpha",
                        raw_contribution=Decimal("12"),
                        normalized_share=Decimal("0.75"),
                        allocated_amount=Decimal("90"),
                    ),
                    ParticipantSchemeAllocation(
                        participant_id="source-beta",
                        participant_display_name="Source Beta",
                        raw_contribution=Decimal("4"),
                        normalized_share=Decimal("0.25"),
                        allocated_amount=Decimal("30"),
                    ),
                ),
                total_allocated=Decimal("120"),
                assumptions=("uses supplied public contribution values",),
            ),
            AllocationSchemeResult(
                scheme_id="shapley",
                scheme_name="Shapley simulation",
                allocator_type="shapley",
                status=STATUS_NOT_APPLICABLE,
                allocations=(),
                total_allocated=Decimal("0"),
                assumptions=("requires marginal contribution inputs",),
                not_applicable_reason="field-level marginal contribution inputs are required",
            ),
        ),
        assumptions=("simulation result supplied by Phase 4 public contract",),
    )


def reporting_bundle() -> ShuyuanReportingBundle:
    return ShuyuanReportingBundle(
        run=ReportingRunInput(
            run_id="phase-5-run",
            scenario="general_clinical",
            is_demo_data=True,
            data_disclosure="Simulated demo data only; no real patient data.",
        ),
        allocation_result=allocation_result(),
        quality_result=quality_result(),
        shuyuan_measurement_results=(measurement_result(),),
        allocation_simulation_result=simulation_result(),
        selected_scheme_id="weighted",
        assumptions=(
            ReportAssumption(
                category="scope",
                text="All inputs are simulated public result objects.",
                source_type="demo_fixture",
            ),
        ),
    )


def test_shuyuan_reporting_bundle_generates_all_required_artifacts(
    tmp_path: Path,
) -> None:
    output_dir = tmp_path / "reports"

    manifest = write_shuyuan_reporting_artifacts(reporting_bundle(), output_dir)

    assert set(manifest.artifact_paths) == REQUIRED_ARTIFACTS
    assert {path.name for path in output_dir.iterdir()} == REQUIRED_ARTIFACTS
    assert not (output_dir / "mar_adjustment.csv").exists()
    assert all(path.parent == output_dir for path in manifest.artifact_paths.values())


def test_quality_assessment_report_discloses_dimensions_score_factor_and_demo_status(
    tmp_path: Path,
) -> None:
    manifest = write_shuyuan_reporting_artifacts(reporting_bundle(), tmp_path)

    report = manifest.artifact_paths["quality_assessment_report.md"].read_text(
        encoding="utf-8"
    )

    for dimension_name in PRIMARY_DIMENSIONS:
        assert dimension_name in report
    assert "Total quality score: 86.5" in report
    assert "Quality adjustment factor: 1.0" in report
    assert "Simulated demo data only; no real patient data." in report


def test_shuyuan_metering_statement_uses_supplied_result_fields_and_assumptions(
    tmp_path: Path,
) -> None:
    manifest = write_shuyuan_reporting_artifacts(reporting_bundle(), tmp_path)

    statement = manifest.artifact_paths["shuyuan_metering_statement.md"].read_text(
        encoding="utf-8"
    )

    assert "base_shuyuan: 10" in statement
    assert "scenario_coefficient: 1.2" in statement
    assert "quality_adjustment_factor: 1.0" in statement
    assert "measured_shuyuan_cost: 12.0" in statement
    assert "measurement result supplied by Phase 2 public contract" in statement


def test_allocation_simulation_comparison_contains_public_scheme_results(
    tmp_path: Path,
) -> None:
    manifest = write_shuyuan_reporting_artifacts(reporting_bundle(), tmp_path)

    with manifest.artifact_paths["allocation_simulation_comparison.csv"].open(
        encoding="utf-8",
        newline="",
    ) as csv_file:
        rows = tuple(csv.DictReader(csv_file))

    assert rows[0] == {
        "scheme_id": "weighted",
        "scheme_name": "Weighted contribution",
        "allocator_type": "weighted_contribution",
        "status": "applicable",
        "participant_source": "source-alpha",
        "allocated_amount": "90",
        "normalized_share": "0.75",
        "not_applicable_reason": "",
    }
    assert rows[-1]["scheme_id"] == "shapley"
    assert rows[-1]["status"] == "not_applicable"
    assert rows[-1]["not_applicable_reason"] == (
        "field-level marginal contribution inputs are required"
    )


def test_allocation_confirmation_statement_summarizes_selected_scheme_only(
    tmp_path: Path,
) -> None:
    manifest = write_shuyuan_reporting_artifacts(reporting_bundle(), tmp_path)

    statement = manifest.artifact_paths[
        "allocation_confirmation_statement.md"
    ].read_text(encoding="utf-8")

    assert "Selected scheme: weighted" in statement
    assert "Total allocated: 120" in statement
    assert "This statement summarizes supplied allocation results" in statement
    assert "recomput" not in statement.lower()


def test_compliance_summary_is_not_legal_certification(tmp_path: Path) -> None:
    manifest = write_shuyuan_reporting_artifacts(reporting_bundle(), tmp_path)

    summary = manifest.artifact_paths["compliance_audit_summary.md"].read_text(
        encoding="utf-8"
    )

    assert "not a legal certification" in summary
    assert "Simulated demo data only; no real patient data." in summary


def test_assumptions_json_and_audit_log_are_explicit_and_deterministic(
    tmp_path: Path,
) -> None:
    bundle = reporting_bundle()
    first_manifest = write_shuyuan_reporting_artifacts(bundle, tmp_path)
    first_payload = {
        path.name: path.read_text(encoding="utf-8")
        for path in first_manifest.artifact_paths.values()
    }
    second_manifest = write_shuyuan_reporting_artifacts(bundle, tmp_path)
    second_payload = {
        path.name: path.read_text(encoding="utf-8")
        for path in second_manifest.artifact_paths.values()
    }

    assert second_payload == first_payload

    assumptions = json.loads(
        second_manifest.artifact_paths["assumptions.json"].read_text(encoding="utf-8")
    )
    assert assumptions["is_demo_data"] is True
    assert "demo_fixture" in assumptions["source_types"]
    assert any(
        item["text"] == "All inputs are simulated public result objects."
        for item in assumptions["assumptions"]
    )

    audit_lines = second_manifest.artifact_paths["audit_log.jsonl"].read_text(
        encoding="utf-8"
    ).splitlines()
    assert len(audit_lines) == len(REQUIRED_ARTIFACTS)
    assert {json.loads(line)["event_type"] for line in audit_lines} == {
        "artifact_written"
    }


def test_reporting_source_uses_public_results_without_allocator_or_formula_calls() -> None:
    forbidden_source_fragments = {
        "AllocationPipeline",
        "ShapleyAllocator",
        "ShapleyAllocationInput",
        "compute_raw_contributions",
        "run_allocation_simulation",
        "assess_quality",
        "measure_shuyuan",
        "measured_shuyuan_cost =",
    }
    forbidden_import_modules = {
        "allocation.allocation_pipeline",
        "allocation.shapley_allocator",
        "allocation.utility_function",
        "allocation.contribution_inputs",
        "shuyuan_metering.rules",
        "quality_assessment.scoring",
    }

    for path in sorted((SRC_DIR / "reporting").glob("*.py")):
        source = path.read_text(encoding="utf-8")
        for fragment in forbidden_source_fragments:
            assert fragment not in source

        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                assert node.module not in forbidden_import_modules
