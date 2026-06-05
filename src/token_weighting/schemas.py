from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping


def _require_text(value: str, field_name: str) -> None:
    if not value.strip():
        raise ValueError(f"{field_name} is required.")


@dataclass(frozen=True, slots=True)
class MedicalFieldToken:
    token_id: str
    canonical_name: str
    raw_field_name: str
    medical_domain: str
    participant_id: str
    sample_count: int
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_text(self.token_id, "token_id")
        _require_text(self.canonical_name, "canonical_name")
        _require_text(self.raw_field_name, "raw_field_name")
        _require_text(self.medical_domain, "medical_domain")
        _require_text(self.participant_id, "participant_id")
        if self.sample_count < 0:
            raise ValueError("sample_count must be non-negative.")


@dataclass(frozen=True, slots=True)
class TokenWeightFactors:
    clinical_value_weight: float
    model_contribution_weight: float
    scarcity_weight: float

    def __post_init__(self) -> None:
        for field_name, value in (
            ("clinical_value_weight", self.clinical_value_weight),
            ("model_contribution_weight", self.model_contribution_weight),
            ("scarcity_weight", self.scarcity_weight),
        ):
            if value <= 0:
                raise ValueError(f"{field_name} must be positive.")

    @property
    def token_weight(self) -> float:
        return (
            self.clinical_value_weight
            * self.model_contribution_weight
            * self.scarcity_weight
        )


@dataclass(frozen=True, slots=True)
class WeightedMedicalToken:
    token: MedicalFieldToken
    weight_factors: TokenWeightFactors

    @property
    def token_weight(self) -> float:
        return self.weight_factors.token_weight


@dataclass(frozen=True, slots=True)
class ParticipantTokenContribution:
    participant_id: str
    participant_display_name: str
    total_token_weight: float
    sample_count: int
    feature_count: int
    model_utility_score: float
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_text(self.participant_id, "participant_id")
        if self.total_token_weight < 0:
            raise ValueError("total_token_weight must be non-negative.")
        if self.sample_count < 0:
            raise ValueError("sample_count must be non-negative.")
        if self.feature_count < 0:
            raise ValueError("feature_count must be non-negative.")
        if self.model_utility_score < 0:
            raise ValueError("model_utility_score must be non-negative.")
