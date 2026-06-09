from __future__ import annotations

import inspect
from decimal import Decimal
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation.simulation import (
    AllocationScheme,
    AllocationSimulationRequest,
    run_allocation_simulation,
)
from daus import (
    DAUSContributionInput,
    DAUSUtilityConfig,
    calculate_daus,
    daus_result_to_contribution_input_batch,
)
import shuyuan_metering.daus as legacy_daus
from shuyuan_metering import (
    DausComponentWeights,
    DausParticipantSignalInput,
    DausUtilityResult,
    build_daus_participant_utilities,
    daus_utilities_to_contribution_input_batch,
)


def legacy_signal(
    participant_id: str,
    *,
    total_measured_shuyuan_cost: str,
    scenario_fit_score: str | None = "0.8",
    coverage_score: str | None = "0.75",
    scarcity_score: str | None = "0.5",
    trust_score: str | None = "0.9",
    source_type: str = "measured_data",
    metadata: dict[str, object] | None = None,
) -> DausParticipantSignalInput:
    return DausParticipantSignalInput(
        participant_id=participant_id,
        participant_display_name=f"Display {participant_id}",
        total_measured_shuyuan_cost=total_measured_shuyuan_cost,
        sample_count=9,
        feature_count=2,
        scenario_fit_score=scenario_fit_score,
        coverage_score=coverage_score,
        scarcity_score=scarcity_score,
        trust_score=trust_score,
        contribution_source_type=source_type,
        contribution_source_label="legacy DAUS compatibility input",
        source_assumption="legacy path is compatibility only",
        metadata=metadata or {},
    )


def canonical_input_from_legacy(
    signal: DausParticipantSignalInput,
) -> DAUSContributionInput:
    assert signal.scenario_fit_score is not None
    assert signal.coverage_score is not None
    assert signal.scarcity_score is not None
    assert signal.trust_score is not None
    return DAUSContributionInput(
        participant_id=signal.participant_id,
        role=signal.participant_display_name,
        measured_shuyuan=signal.total_measured_shuyuan_cost,
        quality_score=signal.trust_score * Decimal("100"),
        scenario_factor=signal.scenario_fit_score,
        coverage_score=signal.coverage_score * Decimal("100"),
        scarcity_score=signal.scarcity_score * Decimal("100"),
        sample_score=Decimal("100"),
        expert_score=signal.trust_score * Decimal("100"),
        contribution_source_type=signal.contribution_source_type,
        confidence_level=signal.trust_score,
        evidence=signal.contribution_source_label,
        assumptions=(signal.source_assumption,),
    )


def legacy_result() -> DausUtilityResult:
    with pytest.warns(DeprecationWarning, match="deprecated compatibility only"):
        return build_daus_participant_utilities(
            (
                legacy_signal("source-a", total_measured_shuyuan_cost="30"),
                legacy_signal(
                    "source-b",
                    total_measured_shuyuan_cost="15",
                    scenario_fit_score="0.4",
                    coverage_score="0.5",
                    scarcity_score="0.2",
                    trust_score="0.6",
                ),
            ),
            assumptions=("DAUS test configuration.",),
        )


def canonical_result():
    signals = (
        legacy_signal("source-a", total_measured_shuyuan_cost="30"),
        legacy_signal(
            "source-b",
            total_measured_shuyuan_cost="15",
            scenario_fit_score="0.4",
            coverage_score="0.5",
            scarcity_score="0.2",
            trust_score="0.6",
        ),
    )
    return calculate_daus(
        tuple(canonical_input_from_legacy(signal) for signal in signals),
        DAUSUtilityConfig(
            shapley_mode="disabled",
            assumptions=(
                "DAUS test configuration.",
                "Legacy shuyuan_metering.daus delegates to canonical src.daus.",
            ),
        ),
    )


def test_legacy_daus_import_path_still_works() -> None:
    assert DausComponentWeights
    assert DausParticipantSignalInput
    assert DausUtilityResult
    assert build_daus_participant_utilities
    assert daus_utilities_to_contribution_input_batch


def test_legacy_daus_builder_warns_and_delegates_to_canonical_result() -> None:
    legacy = legacy_result()
    canonical = canonical_result()

    legacy_scores = {
        utility.participant_id: utility.daus_utility_score
        for utility in legacy.participant_utilities
    }
    canonical_scores = {
        vector.participant_id: vector.daus_score
        for vector in canonical.participant_vectors
    }

    assert legacy.status == canonical.status
    assert legacy.input_status == "complete"
    assert legacy_scores == canonical_scores
    assert "Legacy shuyuan_metering.daus delegates to canonical src.daus." in (
        legacy.assumptions
    )


def test_legacy_adapter_and_canonical_adapter_produce_equivalent_inputs() -> None:
    legacy = legacy_result()
    canonical = canonical_result()

    with pytest.warns(DeprecationWarning, match="deprecated compatibility only"):
        legacy_batch = daus_utilities_to_contribution_input_batch(
            legacy,
            metadata={"source": "daus"},
            constraints={"scheme": "weighted_contribution"},
        )
    canonical_batch = daus_result_to_contribution_input_batch(canonical)

    assert [
        item.participant_id for item in legacy_batch.participant_inputs
    ] == [
        item.participant_id for item in canonical_batch.participant_inputs
    ]
    assert [
        item.model_utility_score for item in legacy_batch.participant_inputs
    ] == [
        item.model_utility_score for item in canonical_batch.participant_inputs
    ]
    assert legacy_batch.metadata == {"source": "daus"}
    assert legacy_batch.constraints == {"scheme": "weighted_contribution"}


def test_legacy_output_feeds_weighted_contribution_simulation() -> None:
    with pytest.warns(DeprecationWarning, match="deprecated compatibility only"):
        allocation_input = daus_utilities_to_contribution_input_batch(legacy_result())

    result = run_allocation_simulation(
        AllocationSimulationRequest(
            participant_inputs=allocation_input.participant_inputs,
            total_amount=Decimal("100"),
            schemes=(
                AllocationScheme(
                    scheme_id="weighted",
                    scheme_name="Weighted contribution",
                    allocator_type="weighted_contribution",
                    assumptions=("uses DAUS model_utility_score",),
                ),
            ),
        )
    )

    weighted = result.scheme_results[0]

    assert weighted.status == "applicable"
    assert weighted.total_allocated == Decimal("100.0000000000000000000000")


def test_legacy_missing_component_returns_not_applicable() -> None:
    with pytest.warns(DeprecationWarning, match="deprecated compatibility only"):
        result = build_daus_participant_utilities(
            (
                legacy_signal(
                    "source-a",
                    total_measured_shuyuan_cost="10",
                    trust_score=None,
                ),
            ),
            assumptions=("DAUS test configuration.",),
        )

    assert result.status == "not_applicable"
    assert result.input_status == "input_insufficient"
    assert result.participant_utilities == ()
    assert "trust_score" in result.not_applicable_reason


def test_legacy_rejects_quality_score_as_metadata_scoring_channel() -> None:
    with pytest.raises(ValueError, match="quality_score must not be supplied"):
        legacy_signal(
            "source-a",
            total_measured_shuyuan_cost="10",
            metadata={"quality_score": 99},
        )


def test_legacy_not_applicable_result_cannot_be_adapted_to_allocation() -> None:
    result = DausUtilityResult(
        status="not_applicable",
        input_status="input_insufficient",
        participant_utilities=(),
        assumptions=("DAUS test configuration.",),
        not_applicable_reason="missing explicit signal",
    )

    with pytest.raises(ValueError, match="applicable DAUS utilities are required"):
        with pytest.warns(DeprecationWarning, match="deprecated compatibility only"):
            daus_utilities_to_contribution_input_batch(result)


def test_legacy_module_has_no_independent_daus_calculation_logic() -> None:
    source = inspect.getsource(legacy_daus)

    forbidden_fragments = {
        "math.log1p",
        "utility_score = sum(",
        "component_scores[name] * weight",
        "def _build_participant_utility",
        "def _normalized_score",
        "calculate_shapley_scores(",
    }

    for fragment in forbidden_fragments:
        assert fragment not in source
    assert "calculate_daus(" in source
    assert "daus_result_to_contribution_input_batch(" in source
