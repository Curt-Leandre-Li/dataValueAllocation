from __future__ import annotations

from dataclasses import fields
from decimal import Decimal
import importlib
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import shuyuan_metering
from allocation.contribution_inputs import (
    ContributionInputBatch,
    ParticipantContributionInput,
)
from shuyuan_metering import (
    BaseShuyuanMapping,
    QualityAdjustmentFactor,
    ScenarioCoefficient,
    ShuyuanMeasurementInput,
    StandardMedicalField,
    aggregate_measurement_results,
    measure_shuyuan,
    measurement_results_to_contribution_input_batch,
)


def measurement_input(
    field_code: str,
    participant_id: str,
    base_shuyuan: str,
) -> ShuyuanMeasurementInput:
    return ShuyuanMeasurementInput(
        standard_field=StandardMedicalField(
            field_code=field_code,
            display_name=f"Display {field_code}",
            category="routine_lab",
        ),
        base_mapping=BaseShuyuanMapping(
            standard_field_code=field_code,
            base_shuyuan=base_shuyuan,
            rationale="Phase 2 configured baseline.",
            configured_by="demo-expert",
            evidence_level="demo_config",
        ),
        scenario_coefficient=ScenarioCoefficient(
            scenario_code="general_clinical",
            standard_field_code=field_code,
            coefficient="1.5",
            rationale="Scenario coefficient.",
            source_type="expert_config",
        ),
        quality_adjustment=QualityAdjustmentFactor(
            total_quality_score="90",
            factor="1.1",
            policy_code="phase2_quality_band",
            source_type="rule_check",
        ),
        assumptions=("Configured Phase 2 measurement input.",),
        participant_id=participant_id,
        participant_display_name=f"Display {participant_id}",
        sample_count=10,
    )


def test_phase2_public_contracts_are_exported() -> None:
    for contract_name in (
        "StandardMedicalField",
        "BaseShuyuanMapping",
        "ScenarioCoefficient",
        "QualityAdjustmentFactor",
        "ShuyuanMeasurementInput",
        "ShuyuanMeasurementResult",
    ):
        assert hasattr(shuyuan_metering, contract_name)


def test_measurement_result_contract_exposes_audit_fields() -> None:
    result = measure_shuyuan(
        measurement_input(
            field_code="field-a",
            participant_id="source-alpha",
            base_shuyuan="2",
        )
    )
    result_fields = {field.name for field in fields(result)}

    assert {
        "standard_field_code",
        "display_name",
        "base_shuyuan",
        "scenario_coefficient",
        "quality_adjustment_factor",
        "measured_shuyuan_cost",
        "assumptions",
        "base_evidence_level",
        "scenario_source_type",
        "quality_source_type",
    }.issubset(result_fields)


def test_aggregate_measurement_results_groups_explicit_measured_costs() -> None:
    results = (
        measure_shuyuan(measurement_input("field-a", "source-alpha", "2")),
        measure_shuyuan(measurement_input("field-b", "source-alpha", "3")),
        measure_shuyuan(measurement_input("field-c", "source-beta", "5")),
    )

    contributions = aggregate_measurement_results(results)

    assert [contribution.participant_id for contribution in contributions] == [
        "source-alpha",
        "source-beta",
    ]
    assert contributions[0].total_measured_shuyuan_cost == Decimal("8.25")
    assert contributions[0].model_utility_score == Decimal("8.25")
    assert contributions[0].feature_count == 2
    assert contributions[0].metadata == {
        "contribution_value_name": "measured_shuyuan_cost",
        "standard_field_codes": ("field-a", "field-b"),
    }
    assert contributions[1].total_measured_shuyuan_cost == Decimal("8.25")
    assert contributions[1].feature_count == 1


def test_allocation_adapter_uses_explicit_measured_cost_not_metadata() -> None:
    result = measure_shuyuan(
        measurement_input(
            field_code="field-a",
            participant_id="source-alpha",
            base_shuyuan="10",
        )
    )

    allocation_input = measurement_results_to_contribution_input_batch(
        (result,),
        metadata={"hidden_score": 999, "source": "test"},
        constraints={"minimum_feature_count": 1},
    )

    assert isinstance(allocation_input, ContributionInputBatch)
    assert isinstance(allocation_input.participant_inputs[0], ParticipantContributionInput)
    assert allocation_input.participant_inputs[0].model_utility_score == 16.5
    assert allocation_input.participant_inputs[0].metadata == {
        "contribution_value_name": "measured_shuyuan_cost",
        "standard_field_codes": ("field-a",),
    }
    assert allocation_input.metadata == {"hidden_score": 999, "source": "test"}


def test_public_allocation_contract_still_has_no_quality_weight_fields() -> None:
    participant_fields = {field.name for field in fields(ParticipantContributionInput)}
    batch_fields = {field.name for field in fields(ContributionInputBatch)}

    assert "quality_score" not in participant_fields
    assert "quality_weight" not in participant_fields
    assert "qualityweight" not in participant_fields
    assert "quality_score" not in batch_fields
    assert "quality_weight" not in batch_fields
    assert "qualityweight" not in batch_fields


def test_deprecated_token_weighting_rules_delegate_to_shuyuan_metering() -> None:
    sys.modules.pop("token_weighting.rules", None)

    with pytest.warns(DeprecationWarning):
        token_rules = importlib.import_module("token_weighting.rules")

    assert token_rules.measure_shuyuan is shuyuan_metering.measure_shuyuan
    assert token_rules.measure_shuyuan_batch is shuyuan_metering.measure_shuyuan_batch
