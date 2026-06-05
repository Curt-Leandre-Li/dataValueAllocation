from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from allocation.base import AllocationInput


@dataclass(slots=True)
class ParticipantContributionInput:
    """Prepared participant-level contribution signals for allocation only."""

    participant_id: str = ""
    participant_display_name: str = ""
    sample_count: int = 0
    feature_count: int = 0
    model_utility_score: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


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
