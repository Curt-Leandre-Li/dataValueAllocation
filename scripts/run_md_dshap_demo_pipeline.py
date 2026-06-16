from __future__ import annotations

import argparse
import json
from decimal import Decimal
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation import (  # noqa: E402
    ALLOCATOR_WEIGHTED_CONTRIBUTION,
    AllocationResult,
    AllocationScheme,
    AllocationSimulationRequest,
    ParticipantAllocationResult,
    run_allocation_simulation,
)
from daus import (  # noqa: E402
    ALGORITHM_STRATEGY_MD_DSHAP,
    ContributionSignal,
    ContributionSubject,
    DAUSUtilityConfig,
    DynamicShapleyTask,
    UtilityComputationInput,
    calculate_daus,
)
from daus_adapters import md_dshap_result_to_allocation_scheme  # noqa: E402
from quality_assessment import (  # noqa: E402
    PRIMARY_DIMENSIONS,
    QUALITY_FACTOR_POLICY_CODE,
    QualityAssessmentResult,
    QualityDimensionScore,
    QualityMetricScore,
    SECONDARY_INDICATORS_BY_DIMENSION,
)
from reporting import (  # noqa: E402
    ReportAssumption,
    ReportingRunInput,
    ShuyuanReportingBundle,
    write_shuyuan_reporting_artifacts,
)
from shuyuan_metering import (  # noqa: E402
    BaseShuyuanMapping,
    QualityAdjustmentFactor,
    ScenarioCoefficient,
    ShuyuanMeasurementInput,
    StandardMedicalField,
    measure_shuyuan,
    measurement_results_to_contribution_input_batch,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local MD-DShap demo pipeline.")
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    measurements = tuple(_measurement_results())
    contribution_batch = measurement_results_to_contribution_input_batch(
        measurements,
        metadata={"algorithm_strategy": ALGORITHM_STRATEGY_MD_DSHAP},
    )
    daus_result = calculate_daus(
        tuple(_daus_inputs(contribution_batch.participant_inputs)),
        DAUSUtilityConfig(algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP),
        dynamic_shapley_tasks=(_dynamic_task(),),
    )
    if daus_result.dynamic_shapley_result is None:
        raise RuntimeError("MD-DShap result was not produced.")

    simulation_result = run_allocation_simulation(
        AllocationSimulationRequest(
            participant_inputs=contribution_batch.participant_inputs,
            total_amount=Decimal("1000"),
            schemes=(
                AllocationScheme(
                    scheme_id="weighted",
                    scheme_name="Weighted contribution",
                    allocator_type=ALLOCATOR_WEIGHTED_CONTRIBUTION,
                    assumptions=("uses public Shuyuan contribution inputs",),
                ),
                md_dshap_result_to_allocation_scheme(
                    daus_result.dynamic_shapley_result,
                    scheme_id="shapley_simulation",
                    scheme_name="MD-DShap contribution matrix",
                    assumptions=("sample pipeline uses explicit task utilities",),
                ),
            ),
            assumptions=("sample MD-DShap pipeline run",),
        )
    )
    allocation_result = _allocation_result_from_selected_scheme(
        simulation_result.scheme_results[-1]
    )
    manifest = write_shuyuan_reporting_artifacts(
        ShuyuanReportingBundle(
            run=ReportingRunInput(
                run_id="md-dshap-demo",
                scenario="oncology_precision",
                is_demo_data=True,
                data_disclosure="Simulated demo data only; no real patient data.",
            ),
            allocation_result=allocation_result,
            quality_result=_quality_result(),
            shuyuan_measurement_results=measurements,
            allocation_simulation_result=simulation_result,
            daus_result=daus_result,
            selected_scheme_id="shapley_simulation",
            quality_report_fields={
                "assessment_object": "sample oncology data unit bundle",
                "assessment_purpose": "MD-DShap pipeline validation",
                "assessment_method": "demo seven-dimension quality fixture",
                "assessment_scope": "local sample input only",
                "indicator_method": "seven primary dimensions and seventeen indicators",
                "implementation_process": "local script fixture through public contracts",
                "assessment_result": "quality score supplied by deterministic fixture",
                "quality_issue_analysis": "no real quality issues asserted",
                "application_scenario": "oncology_precision",
                "report_user": "local validation user",
            },
            assumptions=(
                ReportAssumption(
                    category="scope",
                    text="Local MD-DShap demo uses simulated public result objects.",
                    source_type="demo_fixture",
                ),
            ),
        ),
        args.output_dir,
    )

    summary = {
        "artifact_count": len(manifest.artifact_paths),
        "artifacts": sorted(manifest.artifact_paths),
        "daus_status": daus_result.status,
        "algorithm_strategy": daus_result.algorithm_strategy,
        "selected_scheme_status": simulation_result.scheme_results[-1].status,
        "output_dir": str(args.output_dir),
    }
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))


def _measurement_results():
    fields = (
        ("source-alpha", "Source Alpha", "GENE_MUTATION", "Gene mutation", "10", "1.2"),
        ("source-beta", "Source Beta", "PATHOLOGY", "Pathology", "8", "1.0"),
    )
    for participant_id, display_name, field_code, display, base, coefficient in fields:
        yield measure_shuyuan(
            ShuyuanMeasurementInput(
                standard_field=StandardMedicalField(
                    field_code=field_code,
                    display_name=display,
                    category="oncology",
                    description="Sample MD-DShap field.",
                ),
                base_mapping=BaseShuyuanMapping(
                    standard_field_code=field_code,
                    base_shuyuan=Decimal(base),
                    rationale="sample expert base mapping",
                    configured_by="demo expert",
                    evidence_level="demo_fixture",
                ),
                scenario_coefficient=ScenarioCoefficient(
                    scenario_code="oncology_precision",
                    standard_field_code=field_code,
                    coefficient=Decimal(coefficient),
                    rationale="sample oncology scenario coefficient",
                    source_type="expert_config",
                ),
                quality_adjustment=QualityAdjustmentFactor(
                    total_quality_score=Decimal("90"),
                    factor=Decimal("1.0"),
                    policy_code=QUALITY_FACTOR_POLICY_CODE,
                    source_type="rule_check",
                ),
                assumptions=("sample Shuyuan measurement fixture",),
                participant_id=participant_id,
                participant_display_name=display_name,
                sample_count=10,
            )
        )


def _daus_inputs(participant_inputs):
    for participant_input in participant_inputs:
        yield UtilityComputationInput(
            subject=ContributionSubject(
                subject_id=participant_input.participant_id,
                label=participant_input.participant_display_name,
            ),
            measured_contribution_units=Decimal(str(participant_input.model_utility_score)),
            adjustment_signals=(
                ContributionSignal("quality", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
                ContributionSignal("coverage", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
                ContributionSignal("scarcity", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
                ContributionSignal("sample", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
            ),
            contribution_source_type="simulation",
            confidence_level=Decimal("0.8"),
            evidence="sample DAUS input fixture",
        )


def _dynamic_task() -> DynamicShapleyTask:
    return DynamicShapleyTask(
        task_id="oncology_precision_task",
        task_label="Oncology precision sample task",
        participant_ids=("source-alpha", "source-beta"),
        utility_by_coalition={
            (): Decimal("0"),
            ("source-alpha",): Decimal("12"),
            ("source-beta",): Decimal("8"),
            ("source-alpha", "source-beta"): Decimal("20"),
        },
        source_type="simulation",
        evidence="sample MD-DShap task utility fixture",
    )


def _quality_result() -> QualityAssessmentResult:
    dimension_scores = {}
    dimension_weight = Decimal("1") / Decimal(len(PRIMARY_DIMENSIONS))
    for dimension_name in PRIMARY_DIMENSIONS:
        indicators = SECONDARY_INDICATORS_BY_DIMENSION[dimension_name]
        metric_weight = Decimal("1") / Decimal(len(indicators))
        metrics = tuple(
            QualityMetricScore(
                dimension_name=dimension_name,
                indicator_name=indicator_name,
                score=Decimal("90"),
                weight=metric_weight,
                source_type="demo_fixture",
                evidence="sample quality fixture",
            )
            for indicator_name in indicators
        )
        dimension_scores[dimension_name] = QualityDimensionScore(
            dimension_name=dimension_name,
            score=Decimal("90"),
            weight=dimension_weight,
            metric_scores=metrics,
        )
    return QualityAssessmentResult(
        total_quality_score=Decimal("90"),
        dimension_scores=dimension_scores,
        quality_adjustment_factor=Decimal("1.0"),
        adjustment_policy_code=QUALITY_FACTOR_POLICY_CODE,
        adjustment_source_type="demo_fixture",
        assumptions=("sample quality result fixture",),
    )


def _allocation_result_from_selected_scheme(scheme) -> AllocationResult:
    return AllocationResult(
        participant_results=tuple(
            ParticipantAllocationResult(
                participant_id=allocation.participant_id,
                participant_display_name=allocation.participant_display_name,
                raw_contribution=float(allocation.raw_contribution or Decimal("0")),
                normalized_share=float(allocation.normalized_share),
                allocated_amount=float(allocation.allocated_amount),
            )
            for allocation in scheme.allocations
        ),
        total_allocated_amount=float(scheme.total_allocated),
        diagnostics={"source": "MD-DShap demo pipeline"},
    )


if __name__ == "__main__":
    main()
