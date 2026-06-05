from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from allocation.allocation_result import AllocationResult
from allocation.base import AllocationInput, BaseAllocator
from allocation.contribution_inputs import ContributionInputBatch
from allocation.participant_resolver import ParticipantResolutionResult
from allocation.utility_function import CoalitionUtilityFunction


@dataclass(slots=True)
class ShapleyAllocationInput(AllocationInput):
    contribution_inputs: ContributionInputBatch = field(
        default_factory=ContributionInputBatch
    )
    participant_resolution: ParticipantResolutionResult = field(
        default_factory=ParticipantResolutionResult
    )
    utility_function: CoalitionUtilityFunction | None = None
    total_amount: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class ShapleyAllocator(BaseAllocator):
    """Shapley-based allocation contract skeleton."""

    def allocate(self, allocation_input: ShapleyAllocationInput) -> AllocationResult:
        raise NotImplementedError("Shapley allocation logic has not been implemented.")

    def compute_raw_contributions(
        self,
        allocation_input: ShapleyAllocationInput,
    ) -> Mapping[str, float]:
        raise NotImplementedError(
            "Raw Shapley contribution calculation has not been implemented."
        )

    def normalize_contributions(
        self,
        raw_contributions: Mapping[str, float],
        total_amount: float | None = None,
    ) -> Mapping[str, float]:
        raise NotImplementedError(
            "Contribution normalization has not been implemented."
        )
