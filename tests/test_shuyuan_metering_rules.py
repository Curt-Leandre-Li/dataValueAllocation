from __future__ import annotations

from decimal import Decimal
import sys
from pathlib import Path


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
    field_code: str = "field-a",
    base_shuyuan: str = "10",
    scenario_coefficient: str = "1.5",
    quality_factor: str = "1.1",
) -> ShuyuanMeasurementInput:
    return ShuyuanMeasurementInput(
        standard_field=StandardMedicalField(
            field_code=field_code,
            display_name="Routine lab field",
            category="routine_lab",
        ),
        base_mapping=BaseShuyuanMapping(
            standard_field_code=field_code,
            base_shuyuan=base_shuyuan,
            rationale="Configured baseline.",
            configured_by="demo-expert",
            evidence_level="demo_config",
        ),
        scenario_coefficient=ScenarioCoefficient(
            scenario_code="general_clinical",
            standard_field_code=field_code,
            coefficient=scenario_coefficient,
            rationale="Configured scenario coefficient.",
            source_type="expert_config",
        ),
        quality_adjustment=QualityAdjustmentFactor(
            total_quality_score="90",
            factor=quality_factor,
            policy_code="phase2_quality_band",
            source_type="rule_check",
        ),
        assumptions=("Phase 2 uses configured factors.",),
        participant_id="source-alpha",
        sample_count=12,
    )


def test_shuyuan_measurement_is_deterministic() -> None:
    measurement = measurement_input()

    first = measure_shuyuan(measurement)
    second = measure_shuyuan(measurement)

    assert first == second
    assert first.measured_shuyuan_cost == Decimal("16.5")


def test_base_shuyuan_changes_measured_cost_explicitly() -> None:
    lower = measure_shuyuan(measurement_input(base_shuyuan="2"))
    higher = measure_shuyuan(measurement_input(base_shuyuan="4"))

    assert lower.measured_shuyuan_cost == Decimal("3.30")
    assert higher.measured_shuyuan_cost == Decimal("6.60")


def test_scenario_coefficient_changes_measured_cost_explicitly() -> None:
    general = measure_shuyuan(measurement_input(scenario_coefficient="1.0"))
    scenario_adjusted = measure_shuyuan(
        measurement_input(scenario_coefficient="1.8")
    )

    assert general.measured_shuyuan_cost == Decimal("11.0")
    assert scenario_adjusted.measured_shuyuan_cost == Decimal("19.80")


def test_quality_adjustment_changes_measured_cost_explicitly() -> None:
    discounted = measure_shuyuan(measurement_input(quality_factor="0.8"))
    rewarded = measure_shuyuan(measurement_input(quality_factor="1.2"))

    assert discounted.measured_shuyuan_cost == Decimal("12.00")
    assert rewarded.measured_shuyuan_cost == Decimal("18.00")
