from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .base import AllocationInput


class ContributionSourceType(str, Enum):
    """PRD provenance type for prepared contribution inputs."""

    MEASURED_DATA = "measured_data"
    EXPERT_ESTIMATE = "expert_estimate"
    CONTRACT_AGREEMENT = "contract_agreement"
    SIMULATION = "simulation"


VALID_CONTRIBUTION_SOURCE_TYPES = tuple(
    source_type.value for source_type in ContributionSourceType
)


def normalize_contribution_source_type(
    contribution_source_type: str | ContributionSourceType,
) -> str:
    """Normalize the public provenance type without changing scoring."""

    if isinstance(contribution_source_type, ContributionSourceType):
        contribution_source_type = contribution_source_type.value
    if not isinstance(contribution_source_type, str):
        raise ValueError(
            "contribution_source_type must be one of: measured_data, "
            "expert_estimate, contract_agreement, simulation."
        )
    normalized = contribution_source_type.strip()
    if normalized not in VALID_CONTRIBUTION_SOURCE_TYPES:
        raise ValueError(
            "contribution_source_type must be one of: "
            "measured_data, expert_estimate, contract_agreement, simulation."
        )
    return normalized


def _optional_text(value: str | None, field_name: str) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")
    return value.strip()


@dataclass(slots=True)
class ParticipantContributionInput:
    """Prepared participant-level contribution signals for allocation only."""

    participant_id: str = ""
    participant_display_name: str = ""
    sample_count: int = 0
    feature_count: int = 0
    model_utility_score: float | None = None
    contribution_source_type: str | ContributionSourceType = (
        ContributionSourceType.EXPERT_ESTIMATE.value
    )
    contribution_source_label: str = ""
    source_assumption: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.contribution_source_type = normalize_contribution_source_type(
            self.contribution_source_type
        )
        self.contribution_source_label = _optional_text(
            self.contribution_source_label,
            "contribution_source_label",
        )
        self.source_assumption = _optional_text(
            self.source_assumption,
            "source_assumption",
        )


@dataclass(slots=True)
class ContributionInputBatch(AllocationInput):
    """
    Standardized allocation input built by upstream preparation layers.

    This contract must not carry raw uploaded files, parsed spreadsheet rows,
    frontend state, or hidden scoring dimensions such as quality weights.
    """

    participant_inputs: tuple[ParticipantContributionInput, ...] = ()
    total_amount: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    constraints: dict[str, Any] = field(default_factory=dict)
