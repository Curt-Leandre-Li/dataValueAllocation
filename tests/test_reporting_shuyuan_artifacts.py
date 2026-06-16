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
    ContributionSourceType,
    ParticipantAllocationResult,
    ParticipantSchemeAllocation,
    ServiceFeeAllocation,
)
from daus import (
    ALGORITHM_STRATEGY_MD_DSHAP,
    ContributionSignal,
    ContributionSubject,
    DAUSUtilityConfig,
    DynamicShapleyTask,
    UtilityComputationInput,
    calculate_daus,
)
from quality_assessment import (
    QUALITY_FACTOR_60_70_ASSUMPTION,
    PRIMARY_DIMENSIONS,
    SECONDARY_INDICATORS_BY_DIMENSION,
    QualityAssessmentResult,
    QualityDimensionScore,
    QualityMetricScore,
)
from reporting import (
    PRD_ALLOCATION_CONFIRMATION_TITLE,
    PRD_COMPLIANCE_AUDIT_TITLE,
    PRD_QUALITY_REPORT_TITLE,
    PRD_SHUYUAN_METERING_TITLE,
    QUALITY_REPORT_REQUIRED_FIELDS,
    REQUIRED_AUDIT_EVENT_TYPES,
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


def quality_result(
    *,
    total_score: Decimal = Decimal("65"),
    quality_factor: Decimal = Decimal("0.9"),
    assumptions: tuple[str, ...] = (
        "quality result supplied by Phase 3 public contract",
        QUALITY_FACTOR_60_70_ASSUMPTION,
    ),
) -> QualityAssessmentResult:
    dimension_scores: dict[str, QualityDimensionScore] = {}
    for index, dimension_name in enumerate(PRIMARY_DIMENSIONS):
        indicators = SECONDARY_INDICATORS_BY_DIMENSION[dimension_name]
        metric_weight = Decimal("1") / Decimal(len(indicators))
        metric_scores = tuple(
            QualityMetricScore(
                dimension_name=dimension_name,
                indicator_name=indicator_name,
                score=total_score + Decimal(index) / Decimal("100"),
                weight=metric_weight,
                source_type="demo_fixture",
                evidence="simulated fixture",
            )
            for indicator_name in indicators
        )
        dimension_scores[dimension_name] = QualityDimensionScore(
            dimension_name=dimension_name,
            score=total_score + Decimal(index) / Decimal("100"),
            weight=Decimal("0.1"),
            metric_scores=metric_scores,
        )
    return QualityAssessmentResult(
        total_quality_score=total_score,
        dimension_scores=dimension_scores,
        quality_adjustment_factor=quality_factor,
        adjustment_policy_code="quality_score_threshold_v1",
        adjustment_source_type="demo_fixture",
        assumptions=assumptions,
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
                        contribution_source_type=(
                            ContributionSourceType.MEASURED_DATA.value
                        ),
                        contribution_source_label="measured source-side Shuyuan result",
                        source_assumption=(
                            "source type is provenance only and does not alter allocation"
                        ),
                        diagnostics={
                            "manual_adjustment_delta": Decimal("5"),
                            "manual_adjustment_reason": "committee-reviewed calibration",
                            "manual_adjustment_approver": "demo allocation committee",
                            "floor_minimum": Decimal("80"),
                        },
                    ),
                    ParticipantSchemeAllocation(
                        participant_id="source-beta",
                        participant_display_name="Source Beta",
                        raw_contribution=Decimal("4"),
                        normalized_share=Decimal("0.25"),
                        allocated_amount=Decimal("30"),
                        contribution_source_type=(
                            ContributionSourceType.CONTRACT_AGREEMENT.value
                        ),
                        contribution_source_label="contract-agreed contribution proxy",
                        source_assumption=(
                            "source type is provenance only and does not alter allocation"
                        ),
                        diagnostics={
                            "manual_adjustment_delta": Decimal("-5"),
                            "manual_adjustment_reason": "committee-reviewed calibration",
                            "manual_adjustment_approver": "demo allocation committee",
                            "cap_maximum": Decimal("35"),
                        },
                    ),
                ),
                total_allocated=Decimal("120"),
                assumptions=("uses supplied public contribution values",),
                service_fee_allocations=(
                    ServiceFeeAllocation(
                        recipient_id="service-provider",
                        amount=Decimal("12"),
                        reason="fixed service fee for governance support",
                    ),
                ),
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
            AllocationSchemeResult(
                scheme_id="invalid-floor",
                scheme_name="Invalid floor diagnostic",
                allocator_type="contract_ratio",
                status=STATUS_NOT_APPLICABLE,
                allocations=(),
                total_allocated=Decimal("0"),
                assumptions=("contract constraints are supplied as public diagnostics",),
                not_applicable_reason=(
                    "invalid_configuration: floor total exceeds participant pool"
                ),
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
        quality_report_fields={
            "assessment_object": "simulated oncology field bundle",
            "assessment_purpose": "demo quality factor disclosure",
            "assessment_method": "weighted seven-dimension assessment",
            "assessment_scope": "simulated field-level public quality result",
            "indicator_method": "seven primary dimensions and seventeen indicators",
            "implementation_process": "local MVP report generation from public result",
            "assessment_result": "quality score supplied by public result object",
            "quality_issue_analysis": "demo issues are illustrative only",
            "application_scenario": "general_clinical",
            "report_user": "business review user",
        },
        assumptions=(
            ReportAssumption(
                category="scope",
                text="All inputs are simulated public result objects.",
                source_type="demo_fixture",
            ),
        ),
    )


def md_dshap_daus_result():
    task = DynamicShapleyTask(
        task_id="oncology_task",
        task_label="Oncology task",
        participant_ids=("source-alpha", "source-beta"),
        utility_by_coalition={
            (): Decimal("0"),
            ("source-alpha",): Decimal("12"),
            ("source-beta",): Decimal("4"),
            ("source-alpha", "source-beta"): Decimal("16"),
        },
        source_type="simulation",
        evidence="reporting MD-DShap fixture",
    )
    return calculate_daus(
        (
            daus_input("source-alpha", "Source Alpha"),
            daus_input("source-beta", "Source Beta"),
        ),
        DAUSUtilityConfig(algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP),
        dynamic_shapley_tasks=(task,),
    )


def daus_input(participant_id: str, label: str) -> UtilityComputationInput:
    return UtilityComputationInput(
        subject=ContributionSubject(subject_id=participant_id, label=label),
        measured_contribution_units=Decimal("1"),
        adjustment_signals=(
            ContributionSignal("quality", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
            ContributionSignal("coverage", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
            ContributionSignal("scarcity", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
            ContributionSignal("sample", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
        ),
        contribution_source_type="simulation",
        confidence_level=Decimal("0.8"),
        evidence="reporting DAUS fixture",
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

    for field_key, label in QUALITY_REPORT_REQUIRED_FIELDS:
        assert field_key in report
        assert label in report
    for dimension_name in PRIMARY_DIMENSIONS:
        assert dimension_name in report
    for indicator_names in SECONDARY_INDICATORS_BY_DIMENSION.values():
        for indicator_name in indicator_names:
            assert indicator_name in report
    assert "Total quality score: 65" in report
    assert "Quality adjustment factor: 0.9" in report
    assert QUALITY_FACTOR_60_70_ASSUMPTION in report
    assert "Simulated demo data only; no real patient data." in report


def test_prd_chinese_report_titles_are_present(tmp_path: Path) -> None:
    manifest = write_shuyuan_reporting_artifacts(reporting_bundle(), tmp_path)

    assert PRD_QUALITY_REPORT_TITLE in manifest.artifact_paths[
        "quality_assessment_report.md"
    ].read_text(encoding="utf-8")
    assert PRD_SHUYUAN_METERING_TITLE in manifest.artifact_paths[
        "shuyuan_metering_statement.md"
    ].read_text(encoding="utf-8")
    assert PRD_ALLOCATION_CONFIRMATION_TITLE in manifest.artifact_paths[
        "allocation_confirmation_statement.md"
    ].read_text(encoding="utf-8")
    assert PRD_COMPLIANCE_AUDIT_TITLE in manifest.artifact_paths[
        "compliance_audit_summary.md"
    ].read_text(encoding="utf-8")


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

    assert rows[0]["scheme_id"] == "weighted"
    assert rows[0]["participant_source"] == "source-alpha"
    assert rows[0]["allocated_amount"] == "90"
    assert rows[0]["normalized_share"] == "0.75"
    assert rows[0]["contribution_source_type"] == "measured_data"
    assert rows[0]["source_assumption"] == (
        "source type is provenance only and does not alter allocation"
    )
    assert rows[0]["service_fee_recipient"] == "service-provider"
    assert rows[0]["service_fee_amount"] == "12"
    assert rows[0]["manual_adjustment_reason"] == "committee-reviewed calibration"
    assert rows[0]["manual_adjustment_approver"] == "demo allocation committee"
    assert rows[0]["floor_amount"] == "80"
    assert rows[1]["contribution_source_type"] == "contract_agreement"
    assert rows[1]["cap_amount"] == "35"
    shapley_row = next(row for row in rows if row["scheme_id"] == "shapley")
    assert shapley_row["status"] == "not_applicable"
    assert shapley_row["not_applicable_reason"] == (
        "field-level marginal contribution inputs are required"
    )
    invalid_row = next(row for row in rows if row["scheme_id"] == "invalid-floor")
    assert "invalid_configuration" in invalid_row["constraint_diagnostics"]


def test_allocation_confirmation_statement_summarizes_selected_scheme_only(
    tmp_path: Path,
) -> None:
    manifest = write_shuyuan_reporting_artifacts(reporting_bundle(), tmp_path)

    statement = manifest.artifact_paths[
        "allocation_confirmation_statement.md"
    ].read_text(encoding="utf-8")

    assert "Selected scheme: weighted" in statement
    assert "Total allocated: 120" in statement
    assert "service-provider" in statement
    assert "fixed service fee for governance support" in statement
    assert "committee-reviewed calibration" in statement
    assert "demo allocation committee" in statement
    assert "floor_minimum: 80" in statement
    assert "cap_maximum: 35" in statement
    assert "invalid_configuration: floor total exceeds participant pool" in statement
    assert "This statement summarizes supplied allocation results" in statement
    assert "recomput" not in statement.lower()


def test_compliance_summary_is_not_legal_certification(tmp_path: Path) -> None:
    manifest = write_shuyuan_reporting_artifacts(reporting_bundle(), tmp_path)

    summary = manifest.artifact_paths["compliance_audit_summary.md"].read_text(
        encoding="utf-8"
    )

    assert "not a legal certification" in summary
    assert "Simulated demo data only; no real patient data." in summary
    assert "legal approval" not in summary
    assert "regulatory approval" not in summary
    assert "final compliance determination" not in summary


def test_reporting_discloses_supplied_md_dshap_result_without_recomputing(
    tmp_path: Path,
) -> None:
    bundle = reporting_bundle()
    bundle = ShuyuanReportingBundle(
        run=bundle.run,
        allocation_result=bundle.allocation_result,
        quality_result=bundle.quality_result,
        shuyuan_measurement_results=bundle.shuyuan_measurement_results,
        allocation_simulation_result=bundle.allocation_simulation_result,
        daus_result=md_dshap_daus_result(),
        selected_scheme_id=bundle.selected_scheme_id,
        quality_report_fields=bundle.quality_report_fields,
        assumptions=bundle.assumptions,
    )

    manifest = write_shuyuan_reporting_artifacts(bundle, tmp_path)
    report = manifest.artifact_paths[
        "allocation_confirmation_statement.md"
    ].read_text(encoding="utf-8")
    assumptions = json.loads(
        manifest.artifact_paths["assumptions.json"].read_text(encoding="utf-8")
    )

    assert "algorithm_strategy: md_dshap" in report
    assert "MD-DShap matrix summary" in report
    assert "task_count: 1" in report
    assert "cache_hits:" in report
    assert any(
        item["category"] == "md_dshap"
        for item in assumptions["assumptions"]
    )
    assert "recomput" not in report.lower()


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
    assert any(
        item["text"] == QUALITY_FACTOR_60_70_ASSUMPTION
        for item in assumptions["assumptions"]
    )
    assert assumptions["quality_factor_assumptions"] == [
        QUALITY_FACTOR_60_70_ASSUMPTION
    ]

    audit_lines = second_manifest.artifact_paths["audit_log.jsonl"].read_text(
        encoding="utf-8"
    ).splitlines()
    audit_entries = tuple(json.loads(line) for line in audit_lines)
    assert {entry["event_type"] for entry in audit_entries} == REQUIRED_AUDIT_EVENT_TYPES
    for entry in audit_entries:
        assert entry["sequence"] > 0
        assert entry["actor_type"]
        assert entry["object_type"]
        assert entry["description"]
        assert entry["status"] in {"completed", "not_executed_in_demo"}
    assert any(entry["event_type"] == "report_export" for entry in audit_entries)
    assert any(entry["event_type"] == "calculation_run" for entry in audit_entries)
    assert any(
        entry["event_type"] == "data_upload"
        and entry["status"] == "not_executed_in_demo"
        for entry in audit_entries
    )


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
