from __future__ import annotations

import warnings

try:
    from shuyuan_metering.schemas import (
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
    )
except ModuleNotFoundError as exc:
    if exc.name != "shuyuan_metering":
        raise
    from ..shuyuan_metering.schemas import (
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
    )


warnings.warn(
    "token_weighting.schemas is deprecated; use shuyuan_metering.schemas.",
    DeprecationWarning,
    stacklevel=2,
)

MedicalFieldToken = MedicalFieldShuyuan
TokenWeightFactors = ShuyuanValueFactors
WeightedMedicalToken = WeightedMedicalShuyuan
ParticipantTokenContribution = ParticipantShuyuanContribution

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
]
