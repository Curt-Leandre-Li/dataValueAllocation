from __future__ import annotations

import warnings

try:
    from shuyuan_metering.rules import (
        BASE_VALUE_FACTORS,
        INFECTIOUS_DISEASE_KEYWORDS,
        RARE_INDICATOR_KEYWORDS,
        ROUTINE_LAB_KEYWORDS,
        SUPPORTED_MEDICAL_DOMAINS,
        TUMOR_GENE_MUTATION_KEYWORDS,
        measure_shuyuan,
        measure_shuyuan_batch,
        weight_medical_shuyuan,
        weight_medical_shuyuans,
    )
except ModuleNotFoundError as exc:
    if exc.name != "shuyuan_metering":
        raise
    from ..shuyuan_metering.rules import (
        BASE_VALUE_FACTORS,
        INFECTIOUS_DISEASE_KEYWORDS,
        RARE_INDICATOR_KEYWORDS,
        ROUTINE_LAB_KEYWORDS,
        SUPPORTED_MEDICAL_DOMAINS,
        TUMOR_GENE_MUTATION_KEYWORDS,
        measure_shuyuan,
        measure_shuyuan_batch,
        weight_medical_shuyuan,
        weight_medical_shuyuans,
    )


warnings.warn(
    "token_weighting.rules is deprecated; use shuyuan_metering.rules.",
    DeprecationWarning,
    stacklevel=2,
)

BASE_WEIGHT_FACTORS = BASE_VALUE_FACTORS
weight_medical_token = weight_medical_shuyuan
weight_medical_tokens = weight_medical_shuyuans

__all__ = [
    "BASE_WEIGHT_FACTORS",
    "INFECTIOUS_DISEASE_KEYWORDS",
    "RARE_INDICATOR_KEYWORDS",
    "ROUTINE_LAB_KEYWORDS",
    "SUPPORTED_MEDICAL_DOMAINS",
    "TUMOR_GENE_MUTATION_KEYWORDS",
    "measure_shuyuan",
    "measure_shuyuan_batch",
    "weight_medical_token",
    "weight_medical_tokens",
]
