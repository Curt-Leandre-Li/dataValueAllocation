from __future__ import annotations

from dataclasses import dataclass

from .allocation_result import AllocationResult
from .base import BaseAllocator
from .contribution_inputs import (
    ContributionInputBatch,
    ParticipantContributionInput,
)
from .participant_resolver import (
    BaseParticipantResolver,
    ParticipantResolutionRequest,
    ParticipantResolutionResult,
)
from .shapley_allocator import ShapleyAllocationInput, ShapleyAllocator
from .utility_function import CoalitionUtilityFunction, UtilityFunctionBuilder

PRD_SHAPLEY_INPUT_SOURCE_KEY = "shapley_input_source"
PRD_SHAPLEY_FIELD_LEVEL_INPUT_SOURCE = "field_level_model_contribution_estimate"
PRD_SHAPLEY_NOT_APPLICABLE_REASON = (
    "field-level model contribution estimate inputs are required for "
    "PRD-facing Shapley simulation."
)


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
                contribution_source_type=participant_input.contribution_source_type,
                contribution_source_label=participant_input.contribution_source_label,
                source_assumption=participant_input.source_assumption,
            )
            for participant_input in allocation_input.participant_inputs
        ),
        total_amount=allocation_input.total_amount,
        constraints=dict(allocation_input.constraints),
    )


def _is_shapley_allocator(allocator: object) -> bool:
    return isinstance(allocator, ShapleyAllocator)


def _has_prd_shapley_input_source(allocation_input: ContributionInputBatch) -> bool:
    return (
        allocation_input.constraints.get(PRD_SHAPLEY_INPUT_SOURCE_KEY)
        == PRD_SHAPLEY_FIELD_LEVEL_INPUT_SOURCE
    )


def _not_applicable_prd_shapley_result() -> AllocationResult:
    return AllocationResult(
        participant_results=(),
        total_allocated_amount=0.0,
        diagnostics={
            "status": "not_applicable",
            "not_applicable_reason": PRD_SHAPLEY_NOT_APPLICABLE_REASON,
            "pipeline_semantics": "prd_shapley_simulation",
            "input_status": "input_insufficient",
        },
    )


def _with_pipeline_diagnostics(
    result: AllocationResult,
    diagnostics: dict[str, object],
) -> AllocationResult:
    return AllocationResult(
        participant_results=result.participant_results,
        total_allocated_amount=result.total_allocated_amount,
        diagnostics={**result.diagnostics, **diagnostics},
    )


@dataclass(slots=True)
class AllocationPipeline:
    participant_resolver: BaseParticipantResolver
    utility_function_builder: UtilityFunctionBuilder
    allocator: BaseAllocator
    prd_shapley_semantics: bool = False

    @classmethod
    def for_prd_simulation(
        cls,
        *,
        participant_resolver: BaseParticipantResolver,
        utility_function_builder: UtilityFunctionBuilder,
        allocator: BaseAllocator,
    ) -> "AllocationPipeline":
        return cls(
            participant_resolver=participant_resolver,
            utility_function_builder=utility_function_builder,
            allocator=allocator,
            prd_shapley_semantics=True,
        )

    @classmethod
    def for_legacy_prepared_utility(
        cls,
        *,
        participant_resolver: BaseParticipantResolver,
        utility_function_builder: UtilityFunctionBuilder,
        allocator: BaseAllocator,
    ) -> "AllocationPipeline":
        return cls(
            participant_resolver=participant_resolver,
            utility_function_builder=utility_function_builder,
            allocator=allocator,
            prd_shapley_semantics=False,
        )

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
        if (
            self.prd_shapley_semantics
            and _is_shapley_allocator(self.allocator)
            and not _has_prd_shapley_input_source(allocation_input)
        ):
            return _not_applicable_prd_shapley_result()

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
        if _is_shapley_allocator(self.allocator):
            if self.prd_shapley_semantics:
                return _with_pipeline_diagnostics(
                    result,
                    {
                        "pipeline_semantics": "prd_shapley_simulation",
                        "shapley_input_source": PRD_SHAPLEY_FIELD_LEVEL_INPUT_SOURCE,
                    },
                )
            return _with_pipeline_diagnostics(
                result,
                {
                    "pipeline_semantics": "legacy_prepared_utility_allocation",
                    "shapley_simulation_status": "not_prd_shapley_simulation",
                    "not_applicable_reason": (
                        "AllocationPipeline uses prepared participant-level utility "
                        "for legacy compatibility; use allocation simulation with "
                        "field-level model contribution estimates for PRD-facing "
                        "Shapley."
                    ),
                },
            )
        return result
