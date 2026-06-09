from __future__ import annotations

from decimal import Decimal
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from shuyuan_metering import (
    BaseShuyuanMapping,
    QualityAdjustmentFactor,
    ScenarioCoefficient,
    ShuyuanMeasurementInput,
    StandardMedicalField,
    measure_shuyuan,
)


def measurement_input(
    *,
    field_code: str = "loinc:718-7",
    base_shuyuan: str = "12.5",
    scenario_coefficient: str = "1.20",
    quality_factor: str = "0.95",
    total_quality_score: str | None = "91",
) -> ShuyuanMeasurementInput:
    standard_field = StandardMedicalField(
        field_code=field_code,
        display_name="Hemoglobin",
        category="routine_lab",
        description="Standardized routine lab field.",
    )
    return ShuyuanMeasurementInput(
        standard_field=standard_field,
        base_mapping=BaseShuyuanMapping(
            standard_field_code=field_code,
            base_shuyuan=base_shuyuan,
            rationale="Expert configured baseline for routine lab data.",
            configured_by="demo-expert",
            evidence_level="demo_config",
        ),
        scenario_coefficient=ScenarioCoefficient(
            scenario_code="general_clinical",
            standard_field_code=field_code,
            coefficient=scenario_coefficient,
            rationale="General clinical scenario coefficient.",
            source_type="expert_config",
        ),
        quality_adjustment=QualityAdjustmentFactor(
            total_quality_score=total_quality_score,
            factor=quality_factor,
            policy_code="phase2_quality_band",
            source_type="rule_check",
        ),
        assumptions=("Phase 2 uses supplied quality factor only.",),
        participant_id="source-alpha",
        participant_display_name="Source Alpha",
        sample_count=20,
    )


def test_measured_shuyuan_cost_uses_three_layer_formula() -> None:
    result = measure_shuyuan(measurement_input())

    assert result.base_shuyuan == Decimal("12.5")
    assert result.scenario_coefficient == Decimal("1.20")
    assert result.quality_adjustment_factor == Decimal("0.95")
    assert result.measured_shuyuan_cost == Decimal("14.250")


def test_decimal_precision_does_not_use_float_arithmetic() -> None:
    result = measure_shuyuan(
        measurement_input(
            base_shuyuan="0.1",
            scenario_coefficient="0.2",
            quality_factor="0.3",
            total_quality_score=None,
        )
    )

    assert result.measured_shuyuan_cost == Decimal("0.006")
    assert str(result.measured_shuyuan_cost) == "0.006"


def test_zero_base_shuyuan_is_allowed() -> None:
    result = measure_shuyuan(measurement_input(base_shuyuan="0"))

    assert result.measured_shuyuan_cost == Decimal("0.000")


@pytest.mark.parametrize("coefficient", ("0.1", "1.9"))
def test_scenario_coefficient_boundaries_are_allowed(coefficient: str) -> None:
    result = measure_shuyuan(measurement_input(scenario_coefficient=coefficient))

    assert result.scenario_coefficient == Decimal(coefficient)


@pytest.mark.parametrize("coefficient", ("0.099", "1.901"))
def test_scenario_coefficient_outside_product_range_is_rejected(
    coefficient: str,
) -> None:
    with pytest.raises(
        ValueError,
        match="scenario_coefficient must be between 0.1 and 1.9",
    ):
        measurement_input(scenario_coefficient=coefficient)


@pytest.mark.parametrize("coefficient", ("0", "-0.1"))
def test_zero_or_negative_scenario_coefficient_is_rejected(
    coefficient: str,
) -> None:
    with pytest.raises(
        ValueError,
        match="scenario_coefficient must be between 0.1 and 1.9",
    ):
        measurement_input(scenario_coefficient=coefficient)


@pytest.mark.parametrize("factor", ("0", "-0.1"))
def test_zero_or_negative_quality_adjustment_factor_is_rejected(
    factor: str,
) -> None:
    with pytest.raises(
        ValueError,
        match="quality_adjustment_factor must be positive",
    ):
        measurement_input(quality_factor=factor)


@pytest.mark.parametrize("score", ("-1", "101"))
def test_quality_score_must_be_in_0_to_100_range(score: str) -> None:
    with pytest.raises(ValueError, match="total_quality_score must be between"):
        measurement_input(total_quality_score=score)


def test_field_code_mismatch_is_rejected() -> None:
    field = StandardMedicalField(
        field_code="field-a",
        display_name="Field A",
        category="routine_lab",
    )

    with pytest.raises(ValueError, match="standard_field_code must match"):
        ShuyuanMeasurementInput(
            standard_field=field,
            base_mapping=BaseShuyuanMapping(
                standard_field_code="field-a",
                base_shuyuan="1",
                rationale="Baseline.",
                configured_by="demo-expert",
                evidence_level="demo_config",
            ),
            scenario_coefficient=ScenarioCoefficient(
                scenario_code="general_clinical",
                standard_field_code="field-b",
                coefficient="1",
                rationale="Scenario.",
                source_type="expert_config",
            ),
            quality_adjustment=QualityAdjustmentFactor(
                total_quality_score="90",
                factor="1",
                policy_code="phase2_quality_band",
                source_type="rule_check",
            ),
            assumptions=("Explicit assumption.",),
            participant_id="source-alpha",
        )


def test_assumptions_source_type_and_evidence_are_exposed() -> None:
    result = measure_shuyuan(measurement_input())

    assert result.assumptions == ("Phase 2 uses supplied quality factor only.",)
    assert result.scenario_source_type == "expert_config"
    assert result.quality_source_type == "rule_check"
    assert result.base_evidence_level == "demo_config"
    assert result.base_configured_by == "demo-expert"


def test_assumptions_must_be_explicit_sequence() -> None:
    standard_field = StandardMedicalField(
        field_code="field-a",
        display_name="Field A",
        category="routine_lab",
    )

    with pytest.raises(ValueError, match="assumptions must be a tuple or list"):
        ShuyuanMeasurementInput(
            standard_field=standard_field,
            base_mapping=BaseShuyuanMapping(
                standard_field_code="field-a",
                base_shuyuan="1",
                rationale="Baseline.",
                configured_by="demo-expert",
                evidence_level="demo_config",
            ),
            scenario_coefficient=ScenarioCoefficient(
                scenario_code="general_clinical",
                standard_field_code="field-a",
                coefficient="1",
                rationale="Scenario.",
                source_type="expert_config",
            ),
            quality_adjustment=QualityAdjustmentFactor(
                total_quality_score="90",
                factor="1",
                policy_code="phase2_quality_band",
                source_type="rule_check",
            ),
            assumptions="implicit text",
            participant_id="source-alpha",
        )


def test_compliance_risk_is_not_accepted_as_quality_multiplier() -> None:
    with pytest.raises(ValueError, match="compliance risk"):
        QualityAdjustmentFactor(
            total_quality_score="90",
            factor="1.2",
            policy_code="compliance_risk_multiplier",
            source_type="rule_check",
        )


def test_invalid_decimal_conversion_fails_clearly() -> None:
    with pytest.raises(ValueError, match="base_shuyuan must be a valid Decimal"):
        BaseShuyuanMapping(
            standard_field_code="field-a",
            base_shuyuan="not-a-number",
            rationale="Baseline.",
            configured_by="demo-expert",
            evidence_level="demo_config",
        )
