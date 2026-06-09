from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Mapping

try:
    from daus.schemas import (
        normalize_assumptions,
        normalize_source_type,
        optional_score,
        require_non_negative_decimal,
        require_positive_decimal,
        require_score,
        require_text,
        to_decimal,
    )
except ModuleNotFoundError as exc:
    if exc.name != "daus":
        raise
    from src.daus.schemas import (
        normalize_assumptions,
        normalize_source_type,
        optional_score,
        require_non_negative_decimal,
        require_positive_decimal,
        require_score,
        require_text,
        to_decimal,
    )


@dataclass(frozen=True, slots=True)
class ShuyuanDausEvidence:
    """Project adapter input for mapping Shuyuan evidence into DAUS Core."""

    participant_id: str
    role: str
    measured_shuyuan: Decimal
    quality_score: Decimal
    coverage_score: Decimal
    scarcity_score: Decimal
    sample_score: Decimal
    contribution_source_type: str
    confidence_level: Decimal
    evidence: str
    scenario_factor: Decimal = Decimal("1")
    model_contribution_score: Decimal | None = None
    expert_score: Decimal | None = None
    assumptions: tuple[str, ...] | list[str] = field(default_factory=tuple)
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "participant_id",
            require_text(self.participant_id, "participant_id"),
        )
        object.__setattr__(self, "role", require_text(self.role, "role"))
        object.__setattr__(
            self,
            "measured_shuyuan",
            require_non_negative_decimal(self.measured_shuyuan, "measured_shuyuan"),
        )
        object.__setattr__(
            self,
            "quality_score",
            require_score(self.quality_score, "quality_score"),
        )
        object.__setattr__(
            self,
            "coverage_score",
            require_score(self.coverage_score, "coverage_score"),
        )
        object.__setattr__(
            self,
            "scarcity_score",
            require_score(self.scarcity_score, "scarcity_score"),
        )
        object.__setattr__(
            self,
            "sample_score",
            require_score(self.sample_score, "sample_score"),
        )
        object.__setattr__(
            self,
            "scenario_factor",
            require_positive_decimal(self.scenario_factor, "scenario_factor"),
        )
        object.__setattr__(
            self,
            "model_contribution_score",
            optional_score(self.model_contribution_score, "model_contribution_score"),
        )
        object.__setattr__(
            self,
            "expert_score",
            optional_score(self.expert_score, "expert_score"),
        )
        object.__setattr__(
            self,
            "contribution_source_type",
            normalize_source_type(self.contribution_source_type),
        )
        confidence_level = to_decimal(self.confidence_level, "confidence_level")
        if confidence_level < 0 or confidence_level > 1:
            raise ValueError("confidence_level must be within [0, 1].")
        object.__setattr__(self, "confidence_level", confidence_level)
        object.__setattr__(self, "evidence", require_text(self.evidence, "evidence"))
        object.__setattr__(
            self,
            "assumptions",
            normalize_assumptions(self.assumptions),
        )
        object.__setattr__(self, "metadata", dict(self.metadata))
