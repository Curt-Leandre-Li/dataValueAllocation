from __future__ import annotations

from collections.abc import Iterable

from token_weighting.schemas import (
    MedicalFieldToken,
    TokenWeightFactors,
    WeightedMedicalToken,
)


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

BASE_WEIGHT_FACTORS = {
    ("oncology", "tumor_gene_mutation"): (3.0, 1.5),
    ("oncology", "routine_lab"): (1.1, 1.0),
    ("infectious_disease", "infectious_marker"): (2.7, 1.4),
    ("infectious_disease", "routine_lab"): (2.1, 1.2),
    ("general_clinical", "routine_lab"): (1.8, 1.2),
}


def weight_medical_token(token: MedicalFieldToken) -> WeightedMedicalToken:
    domain = _normalized_domain(token.medical_domain)
    normalized_text = _normalized_token_text(token)
    clinical_value_weight, model_contribution_weight = _base_weight_factors(
        domain,
        _field_category(normalized_text),
    )

    factors = TokenWeightFactors(
        clinical_value_weight=clinical_value_weight,
        model_contribution_weight=model_contribution_weight,
        scarcity_weight=_scarcity_weight(normalized_text),
    )
    return WeightedMedicalToken(token=token, weight_factors=factors)


def weight_medical_tokens(
    tokens: Iterable[MedicalFieldToken],
) -> tuple[WeightedMedicalToken, ...]:
    return tuple(weight_medical_token(token) for token in tokens)


def _normalized_domain(medical_domain: str) -> str:
    domain = medical_domain.strip().lower().replace("-", "_").replace(" ", "_")
    if domain not in SUPPORTED_MEDICAL_DOMAINS:
        raise ValueError(
            "medical_domain must be one of: "
            + ", ".join(sorted(SUPPORTED_MEDICAL_DOMAINS))
        )
    return domain


def _normalized_token_text(token: MedicalFieldToken) -> str:
    return " ".join(
        (
            token.canonical_name,
            token.raw_field_name,
            token.medical_domain,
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


def _base_weight_factors(domain: str, field_category: str) -> tuple[float, float]:
    return BASE_WEIGHT_FACTORS.get((domain, field_category), (1.0, 1.0))


def _scarcity_weight(text: str) -> float:
    if _has_keyword(text, RARE_INDICATOR_KEYWORDS):
        return 1.5
    return 1.0
