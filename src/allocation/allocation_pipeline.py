from __future__ import annotations

from dataclasses import dataclass

from allocation.allocation_result import AllocationResult
from allocation.base import BaseAllocator
from allocation.contribution_inputs import (
    ContributionInputBatch,
    ParticipantContributionInput,
)
from allocation.participant_resolver import (
    BaseParticipantResolver,
    ParticipantResolutionRequest,
    ParticipantResolutionResult,
)
from allocation.shapley_allocator import ShapleyAllocationInput
from allocation.utility_function import CoalitionUtilityFunction, UtilityFunctionBuilder


def _without_metadata(allocation_input: ContributionInputBatch) -> ContributionInputBatch:
    if not allocation_input.metadata and not any(
        participant_input.metadata
        for participant_input in allocation_input.participant_inputs
    ):
        return allocation_input
    return ContributionInputBatch(
        participant_inputs=tuple(
            ParticipantContributionInput(
                participant_id=participant_input.participant_id,
                participant_display_name=participant_input.participant_display_name,
                sample_count=participant_input.sample_count,
                feature_count=participant_input.feature_count,
                model_utility_score=participant_input.model_utility_score,
            )
            for participant_input in allocation_input.participant_inputs
        ),
        total_amount=allocation_input.total_amount,
        constraints=dict(allocation_input.constraints),
    )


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
        allocation_input = _without_metadata(allocation_input)
        return self.utility_function_builder.build(
            allocation_input=allocation_input,
            participants=participant_resolution.participants,
        )

    def run(self, allocation_input: ContributionInputBatch) -> AllocationResult:
        self.validate_allocation_inputs(allocation_input)
        participant_resolution = self.resolve_participants(allocation_input)
        allocation_input = _without_metadata(allocation_input)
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
            )
        )
        if not isinstance(result, AllocationResult):
            raise TypeError("allocator must return AllocationResult.")
        return result
