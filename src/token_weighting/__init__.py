from __future__ import annotations

import warnings

try:
    from shuyuan_metering import (
        BaseShuyuanMapping,
        MedicalFieldShuyuan,
        ParticipantShuyuanContribution,
        QualityAdjustmentFactor,
        ScenarioCoefficient,
        ShuyuanMeasurementInput,
        ShuyuanMeasurementResult,
        ShuyuanValueFactors,
        StandardMedicalField,
        WeightedMedicalShuyuan,
        aggregate_measurement_results,
        aggregate_weighted_shuyuan,
        measure_shuyuan,
        measure_shuyuan_batch,
        measurement_results_to_contribution_input_batch,
        to_contribution_input_batch,
        to_participant_contribution_inputs,
        weight_medical_shuyuan,
        weight_medical_shuyuans,
        weighted_shuyuan_to_contribution_input_batch,
    )
except ModuleNotFoundError as exc:
    if exc.name != "shuyuan_metering":
        raise
    from ..shuyuan_metering import (
        BaseShuyuanMapping,
        MedicalFieldShuyuan,
        ParticipantShuyuanContribution,
        QualityAdjustmentFactor,
        ScenarioCoefficient,
        ShuyuanMeasurementInput,
        ShuyuanMeasurementResult,
        ShuyuanValueFactors,
        StandardMedicalField,
        WeightedMedicalShuyuan,
        aggregate_measurement_results,
        aggregate_weighted_shuyuan,
        measure_shuyuan,
        measure_shuyuan_batch,
        measurement_results_to_contribution_input_batch,
        to_contribution_input_batch,
        to_participant_contribution_inputs,
        weight_medical_shuyuan,
        weight_medical_shuyuans,
        weighted_shuyuan_to_contribution_input_batch,
    )


warnings.warn(
    "token_weighting is deprecated; use shuyuan_metering.",
    DeprecationWarning,
    stacklevel=2,
)

MedicalFieldToken = MedicalFieldShuyuan
TokenWeightFactors = ShuyuanValueFactors
WeightedMedicalToken = WeightedMedicalShuyuan
ParticipantTokenContribution = ParticipantShuyuanContribution
aggregate_weighted_tokens = aggregate_weighted_shuyuan
weight_medical_token = weight_medical_shuyuan
weight_medical_tokens = weight_medical_shuyuans
weighted_tokens_to_contribution_input_batch = weighted_shuyuan_to_contribution_input_batch

__all__ = [
    "BaseShuyuanMapping",
    "MedicalFieldToken",
    "ParticipantTokenContribution",
    "QualityAdjustmentFactor",
    "ScenarioCoefficient",
    "ShuyuanMeasurementInput",
    "ShuyuanMeasurementResult",
    "StandardMedicalField",
    "TokenWeightFactors",
    "WeightedMedicalToken",
    "aggregate_measurement_results",
    "aggregate_weighted_tokens",
    "measure_shuyuan",
    "measure_shuyuan_batch",
    "measurement_results_to_contribution_input_batch",
    "to_contribution_input_batch",
    "to_participant_contribution_inputs",
    "weight_medical_token",
    "weight_medical_tokens",
    "weighted_tokens_to_contribution_input_batch",
]
