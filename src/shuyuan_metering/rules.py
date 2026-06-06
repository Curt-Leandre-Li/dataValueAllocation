from __future__ import annotations

from collections.abc import Iterable
import warnings

from .schemas import (
    MedicalFieldShuyuan,
    ShuyuanMeasurementInput,
    ShuyuanMeasurementResult,
    ShuyuanValueFactors,
    WeightedMedicalShuyuan,
)


def measure_shuyuan(
    measurement_input: ShuyuanMeasurementInput,
) -> ShuyuanMeasurementResult:
    measured_shuyuan_cost = (
        measurement_input.base_mapping.base_shuyuan
        * measurement_input.scenario_coefficient.coefficient
        * measurement_input.quality_adjustment.factor
    )

    return ShuyuanMeasurementResult(
        standard_field_code=measurement_input.standard_field.field_code,
        display_name=measurement_input.standard_field.display_name,
        participant_id=measurement_input.participant_id,
        participant_display_name=measurement_input.participant_display_name,
        sample_count=measurement_input.sample_count,
        base_shuyuan=measurement_input.base_mapping.base_shuyuan,
        scenario_coefficient=measurement_input.scenario_coefficient.coefficient,
        quality_adjustment_factor=measurement_input.quality_adjustment.factor,
        measured_shuyuan_cost=measured_shuyuan_cost,
        assumptions=measurement_input.assumptions,
        base_rationale=measurement_input.base_mapping.rationale,
        base_configured_by=measurement_input.base_mapping.configured_by,
        base_evidence_level=measurement_input.base_mapping.evidence_level,
        scenario_code=measurement_input.scenario_coefficient.scenario_code,
        scenario_rationale=measurement_input.scenario_coefficient.rationale,
        scenario_source_type=measurement_input.scenario_coefficient.source_type,
        quality_policy_code=measurement_input.quality_adjustment.policy_code,
        quality_source_type=measurement_input.quality_adjustment.source_type,
        total_quality_score=measurement_input.quality_adjustment.total_quality_score,
    )


def measure_shuyuan_batch(
    measurement_inputs: Iterable[ShuyuanMeasurementInput],
) -> tuple[ShuyuanMeasurementResult, ...]:
    return tuple(measure_shuyuan(measurement_input) for measurement_input in measurement_inputs)


# Deprecated Phase 1b compatibility helpers. They are not the canonical MVP
# formula and remain only for legacy callers until the cleanup phase.

SUPPORTED_MEDICAL_DOMAINS = frozenset(
    {"oncology", "infectious_disease", "general_clinical"}
)

TUMOR_GENE_MUTATION_KEYWORDS = frozenset(
    {
        "biomarker",
        "cancer_gene",
        "genomic",
        "mutation",
        "oncogene",
        "somatic",
        "tumor",
        "variant",
    }
)

ROUTINE_LAB_KEYWORDS = frozenset(
    {
        "blood",
        "cbc",
        "chemistry",
        "creatinine",
        "glucose",
        "hemoglobin",
        "lab",
        "laboratory",
        "leukocyte",
        "platelet",
        "routine",
        "wbc",
        "white_cell",
    }
)

INFECTIOUS_DISEASE_KEYWORDS = frozenset(
    {
        "antibody",
        "antigen",
        "culture",
        "infection",
        "pathogen",
        "pcr",
        "viral_load",
        "virus",
    }
)

RARE_INDICATOR_KEYWORDS = frozenset(
    {
        "low_prevalence",
        "orphan",
        "rare",
        "sparse",
        "ultrarare",
        "uncommon",
    }
)

BASE_VALUE_FACTORS = {
    ("oncology", "tumor_gene_mutation"): (3.0, 1.5),
    ("oncology", "routine_lab"): (1.1, 1.0),
    ("infectious_disease", "infectious_marker"): (2.7, 1.4),
    ("infectious_disease", "routine_lab"): (2.1, 1.2),
    ("general_clinical", "routine_lab"): (1.8, 1.2),
}


def weight_medical_shuyuan(
    shuyuan: MedicalFieldShuyuan,
) -> WeightedMedicalShuyuan:
    warnings.warn(
        "weight_medical_shuyuan() is deprecated; use measure_shuyuan().",
        DeprecationWarning,
        stacklevel=2,
    )
    domain = _normalized_domain(shuyuan.medical_domain)
    normalized_text = _normalized_shuyuan_text(shuyuan)
    clinical_value_weight, model_contribution_weight = _base_value_factors(
        domain,
        _field_category(normalized_text),
    )

    value_factors = ShuyuanValueFactors(
        clinical_value_weight=clinical_value_weight,
        model_contribution_weight=model_contribution_weight,
        scarcity_weight=_scarcity_weight(normalized_text),
    )
    return WeightedMedicalShuyuan(shuyuan=shuyuan, value_factors=value_factors)


def weight_medical_shuyuans(
    shuyuan_items: Iterable[MedicalFieldShuyuan],
) -> tuple[WeightedMedicalShuyuan, ...]:
    warnings.warn(
        "weight_medical_shuyuans() is deprecated; use measure_shuyuan_batch().",
        DeprecationWarning,
        stacklevel=2,
    )
    return tuple(weight_medical_shuyuan(shuyuan) for shuyuan in shuyuan_items)


def _normalized_domain(medical_domain: str) -> str:
    domain = medical_domain.strip().lower().replace("-", "_").replace(" ", "_")
    if domain not in SUPPORTED_MEDICAL_DOMAINS:
        raise ValueError(
            "medical_domain must be one of: "
            + ", ".join(sorted(SUPPORTED_MEDICAL_DOMAINS))
        )
    return domain


def _normalized_shuyuan_text(shuyuan: MedicalFieldShuyuan) -> str:
    return " ".join(
        (
            shuyuan.canonical_name,
            shuyuan.raw_field_name,
            shuyuan.medical_domain,
        )
    ).lower().replace("-", "_")


def _has_keyword(text: str, keywords: frozenset[str]) -> bool:
    return any(keyword in text for keyword in keywords)


def _field_category(text: str) -> str:
    if _has_keyword(text, TUMOR_GENE_MUTATION_KEYWORDS):
        return "tumor_gene_mutation"
    if _has_keyword(text, INFECTIOUS_DISEASE_KEYWORDS):
        return "infectious_marker"
    if _has_keyword(text, ROUTINE_LAB_KEYWORDS):
        return "routine_lab"
    return "other"


def _base_value_factors(domain: str, field_category: str) -> tuple[float, float]:
    return BASE_VALUE_FACTORS.get((domain, field_category), (1.0, 1.0))


def _scarcity_weight(text: str) -> float:
    if _has_keyword(text, RARE_INDICATOR_KEYWORDS):
        return 1.5
    return 1.0
