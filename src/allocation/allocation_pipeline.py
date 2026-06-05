from __future__ import annotations

from dataclasses import dataclass

from allocation.allocation_result import AllocationResult
from allocation.base import BaseAllocator
from allocation.contribution_inputs import ContributionInputBatch
from allocation.participant_resolver import (
    BaseParticipantResolver,
    ParticipantResolutionRequest,
    ParticipantResolutionResult,
)
from allocation.shapley_allocator import ShapleyAllocationInput
from allocation.utility_function import CoalitionUtilityFunction, UtilityFunctionBuilder


@dataclass(slots=True)
class AllocationPipeline:
    participant_resolver: BaseParticipantResolver
    utility_function_builder: UtilityFunctionBuilder
    allocator: BaseAllocator

    def validate_allocation_inputs(self, allocation_input: ContributionInputBatch) -> None:
        if allocation_input is None:
            raise ValueError("allocation_input is required.")

    def resolve_participants(
        self,
        allocation_input: ContributionInputBatch,
    ) -> ParticipantResolutionResult:
        request = ParticipantResolutionRequest(
            contribution_inputs=allocation_input.participant_inputs,
            metadata=dict(allocation_input.metadata),
        )
        return self.participant_resolver.resolve(request)

    def build_utility_function(
        self,
        allocation_input: ContributionInputBatch,
        participant_resolution: ParticipantResolutionResult,
    ) -> CoalitionUtilityFunction:
        return self.utility_function_builder.build(
            allocation_input=allocation_input,
            participants=participant_resolution.participants,
        )

    def run(self, allocation_input: ContributionInputBatch) -> AllocationResult:
        self.validate_allocation_inputs(allocation_input)
        participant_resolution = self.resolve_participants(allocation_input)
        utility_function = self.build_utility_function(
            allocation_input=allocation_input,
            participant_resolution=participant_resolution,
        )
        result = self.allocator.allocate(
            ShapleyAllocationInput(
                contribution_inputs=allocation_input,
                participant_resolution=participant_resolution,
                utility_function=utility_function,
                total_amount=allocation_input.total_amount,
                metadata=dict(allocation_input.metadata),
            )
        )
        if not isinstance(result, AllocationResult):
            raise TypeError("allocator must return AllocationResult.")
        return result
