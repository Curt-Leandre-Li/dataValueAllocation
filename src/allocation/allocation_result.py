from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from allocation.base import AllocationOutput


@dataclass(slots=True)
class ParticipantAllocationResult:
    participant_id: str = ""
    participant_display_name: str = ""
    raw_contribution: float | None = None
    normalized_share: float | None = None
    allocated_amount: float | None = None
    diagnostics: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class AllocationResult(AllocationOutput):
    participant_results: tuple[ParticipantAllocationResult, ...] = ()
    total_allocated_amount: float | None = None
    diagnostics: dict[str, Any] = field(default_factory=dict)
