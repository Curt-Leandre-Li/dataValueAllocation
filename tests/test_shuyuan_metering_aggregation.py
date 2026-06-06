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
    aggregate_measurement_results,
    measure_shuyuan,
)


def measured_field(
    field_code: str,
    participant_id: str,
    base_shuyuan: str,
    sample_count: int,
):
    return measure_shuyuan(
        ShuyuanMeasurementInput(
            standard_field=StandardMedicalField(
                field_code=field_code,
                display_name=field_code,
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
                coefficient="1",
                rationale="Configured scenario.",
                source_type="expert_config",
            ),
            quality_adjustment=QualityAdjustmentFactor(
                total_quality_score="90",
                factor="1",
                policy_code="phase2_quality_band",
                source_type="rule_check",
            ),
            assumptions=("Configured Phase 2 input.",),
            participant_id=participant_id,
            participant_display_name=f"Display {participant_id}",
            sample_count=sample_count,
        )
    )


def test_participant_level_shuyuan_measurement_aggregation_works() -> None:
    contributions = aggregate_measurement_results(
        (
            measured_field("lab-a", "participant-2", "3", 12),
            measured_field("lab-b", "participant-1", "2", 10),
            measured_field("lab-c", "participant-1", "4", 15),
        )
    )

    assert [contribution.participant_id for contribution in contributions] == [
        "participant-1",
        "participant-2",
    ]

    participant_one = contributions[0]
    assert participant_one.participant_display_name == "Display participant-1"
    assert participant_one.total_measured_shuyuan_cost == Decimal("6")
    assert participant_one.total_shuyuan_weight == Decimal("6")
    assert participant_one.model_utility_score == Decimal("6")
    assert participant_one.sample_count == 15
    assert participant_one.feature_count == 2
    assert participant_one.metadata == {
        "contribution_value_name": "measured_shuyuan_cost",
        "standard_field_codes": ("lab-b", "lab-c"),
    }

    participant_two = contributions[1]
    assert participant_two.total_measured_shuyuan_cost == Decimal("3")
    assert participant_two.sample_count == 12
    assert participant_two.feature_count == 1
