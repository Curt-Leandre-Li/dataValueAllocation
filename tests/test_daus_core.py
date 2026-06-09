from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from daus import (
    DAUS_MODE_ADJUSTED_UTILITY,
    DAUS_MODE_SHAPLEY,
    DAUS_STATUS_APPLICABLE,
    DAUS_STATUS_NOT_APPLICABLE,
    ContributionSignal,
    ContributionSubject,
    DAUSUtilityConfig,
    UtilityComputationInput,
    calculate_daus,
)


def daus_input(
    participant_id: str,
    measured_contribution_units: str,
    *,
    source_type: str = "measured_data",
    model_contribution_score: str | None = None,
) -> UtilityComputationInput:
    source_confidence = Decimal("0.8")
    return UtilityComputationInput(
        subject=ContributionSubject(
            subject_id=participant_id,
            label=f"Participant {participant_id.upper()}",
        ),
        measured_contribution_units=Decimal(measured_contribution_units),
        context_factor=Decimal("1"),
        adjustment_signals=(
            contribution_signal("quality", "100", source_type, source_confidence),
            contribution_signal("coverage", "100", source_type, source_confidence),
            contribution_signal("scarcity", "100", source_type, source_confidence),
            contribution_signal("sample", "100", source_type, source_confidence),
        ),
        model_contribution_score=(
            None
            if model_contribution_score is None
            else Decimal(model_contribution_score)
        ),
        expert_score=Decimal("80"),
        contribution_source_type=source_type,
        confidence_level=source_confidence,
        evidence=f"{source_type} fixture evidence",
        assumptions=(f"{source_type} DAUS test assumption",),
    )


def contribution_signal(
    signal_name: str,
    score: str,
    source_type: str = "measured_data",
    confidence_level: Decimal = Decimal("0.9"),
) -> ContributionSignal:
    return ContributionSignal(
        signal_name=signal_name,
        score=Decimal(score),
        source_type=source_type,
        confidence_level=confidence_level,
        evidence=f"{signal_name} contribution signal fixture",
    )


def test_single_subject_adjusted_utility_formula() -> None:
    result = calculate_daus(
        (
            UtilityComputationInput(
                subject=ContributionSubject(subject_id="a", label="Participant A"),
                measured_contribution_units=Decimal("100"),
                context_factor=Decimal("1.2"),
                adjustment_signals=(
                    contribution_signal("quality", "90"),
                    contribution_signal("coverage", "80"),
                    contribution_signal("scarcity", "50"),
                    contribution_signal("sample", "100"),
                ),
                contribution_source_type="measured_data",
                confidence_level=Decimal("0.9"),
                evidence="measured contribution signal fixture",
            ),
        )
    )

    vector = result.participant_vectors[0]
    assert result.status == DAUS_STATUS_APPLICABLE
    assert vector.adjusted_shuyuan == Decimal("43.200")
    assert vector.measured_contribution_units == Decimal("100")
    assert vector.adjusted_utility == Decimal("43.200")
    assert vector.daus_score == Decimal("43.200")
    assert vector.contribution_share == Decimal("1")
    assert result.used_shapley is False


def test_multi_participant_scores_normalize_to_one() -> None:
    result = calculate_daus((daus_input("a", "50"), daus_input("b", "150")))

    assert result.total_daus_score == Decimal("200")
    assert result.contribution_shares["a"] == Decimal("0.25")
    assert result.contribution_shares["b"] == Decimal("0.75")
    assert sum(result.contribution_shares.values()) == Decimal("1.00")


def test_core_accepts_generic_contribution_signals() -> None:
    result = calculate_daus(
        (
            UtilityComputationInput(
                subject=ContributionSubject(subject_id="subject-a"),
                measured_contribution_units=Decimal("100"),
                adjustment_signals=(
                    contribution_signal("signal_strength", "50"),
                    contribution_signal("signal_reliability", "40"),
                ),
                contribution_source_type="simulation",
                confidence_level=Decimal("0.5"),
                evidence="generic contribution evidence fixture",
            ),
        )
    )

    vector = result.participant_vectors[0]

    assert vector.adjusted_utility == Decimal("20.00")
    assert vector.contribution_share == Decimal("1")
    assert vector.quality_factor == Decimal("1")
    assert vector.coverage_factor == Decimal("1")


def test_duplicate_participant_id_is_rejected() -> None:
    with pytest.raises(ValueError, match="duplicate participant_id"):
        calculate_daus((daus_input("a", "1"), daus_input("a", "2")))


def test_empty_input_returns_not_applicable_result() -> None:
    result = calculate_daus(())

    assert result.status == DAUS_STATUS_NOT_APPLICABLE
    assert result.participant_vectors == ()
    assert result.total_daus_score == Decimal("0")
    assert result.not_applicable_reason == "no DAUS contribution inputs supplied"


def test_negative_values_are_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="measured_contribution_units must be non-negative",
    ):
        UtilityComputationInput(
            subject=ContributionSubject(subject_id="a", label="Participant A"),
            measured_contribution_units=Decimal("-1"),
            context_factor=Decimal("1"),
            adjustment_signals=(
                contribution_signal("quality", "100"),
                contribution_signal("coverage", "100"),
                contribution_signal("scarcity", "100"),
                contribution_signal("sample", "100"),
            ),
            contribution_source_type="measured_data",
            confidence_level=Decimal("0.9"),
            evidence="negative contribution fixture",
        )

    with pytest.raises(ValueError, match="context_factor must be positive"):
        UtilityComputationInput(
            subject=ContributionSubject(subject_id="a", label="Participant A"),
            measured_contribution_units=Decimal("1"),
            context_factor=Decimal("-1"),
            adjustment_signals=(
                contribution_signal("quality", "100"),
                contribution_signal("coverage", "100"),
                contribution_signal("scarcity", "100"),
                contribution_signal("sample", "100"),
            ),
            contribution_source_type="measured_data",
            confidence_level=Decimal("0.9"),
            evidence="invalid factor fixture",
        )


def test_source_types_are_retained_in_vectors() -> None:
    result = calculate_daus(
        (
            daus_input("a", "20", source_type="measured_data"),
            daus_input("b", "20", source_type="expert_estimate"),
            daus_input("c", "20", source_type="simulation"),
        )
    )

    assert [vector.contribution_source_type for vector in result.participant_vectors] == [
        "measured_data",
        "expert_estimate",
        "simulation",
    ]


def test_shapley_and_adjusted_utility_modes_have_consistent_output_shape() -> None:
    adjusted = calculate_daus(
        (daus_input("a", "30"), daus_input("b", "70")),
        DAUSUtilityConfig(shapley_mode="disabled"),
    )
    shapley = calculate_daus(
        (
            daus_input("a", "30", model_contribution_score="60"),
            daus_input("b", "70", model_contribution_score="70"),
        )
    )

    assert adjusted.calculation_mode == DAUS_MODE_ADJUSTED_UTILITY
    assert shapley.calculation_mode == DAUS_MODE_SHAPLEY
    assert adjusted.used_shapley is False
    assert shapley.used_shapley is True
    assert [vector.participant_id for vector in adjusted.participant_vectors] == [
        vector.participant_id for vector in shapley.participant_vectors
    ]
    assert set(adjusted.contribution_shares) == set(shapley.contribution_shares)


def test_required_shapley_without_model_data_returns_not_applicable() -> None:
    result = calculate_daus(
        (daus_input("a", "10"), daus_input("b", "20")),
        DAUSUtilityConfig(shapley_mode="required"),
    )

    assert result.status == DAUS_STATUS_NOT_APPLICABLE
    assert result.used_shapley is False
    assert "field/model contribution evidence" in result.not_applicable_reason


def test_audit_records_include_source_type_config_and_assumptions() -> None:
    result = calculate_daus((daus_input("a", "10", source_type="simulation"),))

    assert result.audit_records
    for record in result.audit_records:
        assert record.source_type in {"simulation", "measured_data"}
        assert record.config["config_id"] == "daus_mvp_v1"
        assert record.assumptions
    assert any(record.source_type == "simulation" for record in result.audit_records)


def test_identical_core_inputs_are_deterministic() -> None:
    inputs = (daus_input("a", "12"), daus_input("b", "8"))

    first = calculate_daus(inputs)
    second = calculate_daus(inputs)

    assert first == second


@pytest.mark.parametrize("bad_value", ("NaN", "Infinity", "-Infinity"))
def test_non_finite_contribution_input_is_rejected(bad_value: str) -> None:
    with pytest.raises(
        ValueError,
        match="measured_contribution_units must be a finite Decimal",
    ):
        UtilityComputationInput(
            subject=ContributionSubject(subject_id="a"),
            measured_contribution_units=Decimal(bad_value),
            adjustment_signals=(
                contribution_signal("quality", "100"),
                contribution_signal("coverage", "100"),
                contribution_signal("scarcity", "100"),
                contribution_signal("sample", "100"),
            ),
            contribution_source_type="simulation",
            confidence_level=Decimal("0.5"),
            evidence="non-finite input fixture",
        )
