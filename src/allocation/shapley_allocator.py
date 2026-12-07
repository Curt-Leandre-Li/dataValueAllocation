from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from itertools import combinations
from math import factorial
from typing import Any

from .allocation_result import AllocationResult, ParticipantAllocationResult
from .base import AllocationInput, BaseAllocator
from .contribution_inputs import ContributionInputBatch
from .participant_resolver import AllocationParticipant, ParticipantResolutionResult
from .utility_function import CoalitionUtilityFunction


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
    """Exact Shapley-based allocation backend."""

    def allocate(self, allocation_input: ShapleyAllocationInput) -> AllocationResult:
        participants = allocation_input.participant_resolution.participants
        if not participants:
            return AllocationResult()
        self._participant_ids(participants)

        if allocation_input.utility_function is None:
            raise ValueError("utility_function is required.")

        raw_contributions = self.compute_raw_contributions(allocation_input)
        normalized_shares = self.normalize_contributions(
            raw_contributions,
            total_amount=allocation_input.total_amount,
        )
        raw_total = sum(raw_contributions.values())
        zero_or_negative_total = raw_total <= 0

        participant_results = tuple(
            ParticipantAllocationResult(
                participant_id=participant.participant_id,
                participant_display_name=participant.participant_display_name,
                raw_contribution=raw_contributions[participant.participant_id],
                normalized_share=normalized_shares[participant.participant_id],
                allocated_amount=self._allocated_amount(
                    normalized_shares[participant.participant_id],
                    allocation_input.total_amount,
                    zero_or_negative_total=zero_or_negative_total,
                ),
            )
            for participant in participants
        )
        total_allocated_amount = self._total_allocated_amount(
            participant_results,
            allocation_input.total_amount,
        )
        diagnostics: dict[str, Any] = {}
        if zero_or_negative_total:
            diagnostics["normalization"] = "zero_or_negative_raw_total"

        return AllocationResult(
            participant_results=participant_results,
            total_allocated_amount=total_allocated_amount,
            diagnostics=diagnostics,
        )

    def compute_raw_contributions(
        self,
        allocation_input: ShapleyAllocationInput,
    ) -> Mapping[str, float]:
        utility_function = allocation_input.utility_function
        if utility_function is None:
            raise ValueError("utility_function is required.")

        participants = allocation_input.participant_resolution.participants
        participant_ids = self._participant_ids(participants)
        participant_count = len(participant_ids)
        if participant_count == 0:
            return {}

        if utility_function.is_additive:
            # For an additive game every marginal gain of i equals v({i}) - v(empty),
            # so the exact Shapley value needs n + 1 evaluations instead of n * 2^n.
            empty_value = utility_function.evaluate(set())
            return {
                participant_id: utility_function.evaluate({participant_id}) - empty_value
                for participant_id in participant_ids
            }

        denominator = factorial(participant_count)
        raw_contributions: dict[str, float] = {}
        for participant_id in participant_ids:
            other_ids = tuple(
                other_id for other_id in participant_ids if other_id != participant_id
            )
            contribution = 0.0
            for coalition_size in range(participant_count):
                coefficient = (
                    factorial(coalition_size)
                    * factorial(participant_count - coalition_size - 1)
                    / denominator
                )
                for coalition in combinations(other_ids, coalition_size):
                    coalition_ids = set(coalition)
                    contribution += coefficient * (
                        utility_function.evaluate(coalition_ids | {participant_id})
                        - utility_function.evaluate(coalition_ids)
                    )
            raw_contributions[participant_id] = contribution
        return raw_contributions

    def normalize_contributions(
        self,
        raw_contributions: Mapping[str, float],
        total_amount: float | None = None,
    ) -> Mapping[str, float]:
        raw_total = sum(raw_contributions.values())
        if raw_total <= 0:
            return {participant_id: 0.0 for participant_id in raw_contributions}
        return {
            participant_id: raw_contribution / raw_total
            for participant_id, raw_contribution in raw_contributions.items()
        }

    def _allocated_amount(
        self,
        normalized_share: float,
        total_amount: float | None,
        *,
        zero_or_negative_total: bool,
    ) -> float | None:
        if total_amount is None:
            return None
        if zero_or_negative_total:
            return 0.0
        return normalized_share * total_amount

    def _total_allocated_amount(
        self,
        participant_results: tuple[ParticipantAllocationResult, ...],
        total_amount: float | None,
    ) -> float | None:
        if total_amount is None:
            return None
        return sum(result.allocated_amount or 0.0 for result in participant_results)

    def _participant_ids(
        self,
        participants: tuple[AllocationParticipant, ...],
    ) -> tuple[str, ...]:
        participant_ids = tuple(participant.participant_id for participant in participants)
        if any(not participant_id.strip() for participant_id in participant_ids):
            raise ValueError("participant_id is required for Shapley allocation.")
        if len(set(participant_ids)) != len(participant_ids):
            raise ValueError("participant_id values must be unique.")
        return participant_ids
