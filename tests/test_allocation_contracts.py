from __future__ import annotations

from dataclasses import fields
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation.allocation_pipeline import AllocationPipeline
from allocation.allocation_result import AllocationResult, ParticipantAllocationResult
from allocation.base import AllocationInput, AllocationOutput, BaseAllocator
from allocation.contribution_inputs import (
    ContributionInputBatch,
    ParticipantContributionInput,
)
from allocation.participant_resolver import (
    AllocationParticipant,
    BaseParticipantResolver,
    ParticipantResolutionRequest,
    ParticipantResolutionResult,
)
from allocation.shapley_allocator import ShapleyAllocationInput, ShapleyAllocator
from allocation.utility_function import CoalitionUtilityFunction, UtilityFunctionBuilder


class StaticUtilityFunction(CoalitionUtilityFunction):
    def __init__(self, value: float) -> None:
        self.value = value

    def evaluate(self, participant_ids: set[str]) -> float:
        return self.value


class PassThroughParticipantResolver(BaseParticipantResolver):
    def resolve(
        self,
        request: ParticipantResolutionRequest,
    ) -> ParticipantResolutionResult:
        return ParticipantResolutionResult(
            participants=tuple(
                AllocationParticipant(
                    participant_id=participant_input.participant_id,
                    participant_display_name=participant_input.participant_display_name,
                )
                for participant_input in request.contribution_inputs
            )
        )


class StaticUtilityFunctionBuilder(UtilityFunctionBuilder):
    def build(
        self,
        allocation_input: ContributionInputBatch,
        participants: tuple[AllocationParticipant, ...],
    ) -> CoalitionUtilityFunction:
        return StaticUtilityFunction(1.0)


class StaticShapleyAllocator(ShapleyAllocator):
    def allocate(self, allocation_input: ShapleyAllocationInput) -> AllocationResult:
        return AllocationResult(
            participant_results=(
                ParticipantAllocationResult(
                    participant_id=allocation_input.participant_resolution.participants[
                        0
                    ].participant_id,
                    raw_contribution=1.0,
                    normalized_share=1.0,
                    allocated_amount=allocation_input.total_amount,
                ),
            ),
            total_allocated_amount=allocation_input.total_amount,
        )


class MetadataSensitiveParticipantResolver(BaseParticipantResolver):
    def resolve(
        self,
        request: ParticipantResolutionRequest,
    ) -> ParticipantResolutionResult:
        return ParticipantResolutionResult(
            participants=(AllocationParticipant(participant_id="participant-1"),)
        )


class MetadataSensitiveUtilityFunctionBuilder(UtilityFunctionBuilder):
    def build(
        self,
        allocation_input: ContributionInputBatch,
        participants: tuple[AllocationParticipant, ...],
    ) -> CoalitionUtilityFunction:
        participant_metadata_leaked = any(
            participant_input.metadata
            for participant_input in allocation_input.participant_inputs
        )
        return StaticUtilityFunction(
            99.0 if allocation_input.metadata or participant_metadata_leaked else 1.0
        )


class MetadataSensitiveShapleyAllocator(ShapleyAllocator):
    def allocate(self, allocation_input: ShapleyAllocationInput) -> AllocationResult:
        metadata_leaked = bool(allocation_input.metadata) or bool(
            allocation_input.contribution_inputs.metadata
        ) or any(
            participant_input.metadata
            for participant_input in allocation_input.contribution_inputs.participant_inputs
        )
        utility_leaked = allocation_input.utility_function.evaluate({"participant-1"}) != 1.0
        participant_leaked = (
            allocation_input.participant_resolution.participants[0].participant_id
            == "metadata-leak"
        )
        allocated_amount = (
            999.0 if metadata_leaked or utility_leaked or participant_leaked else 10.0
        )
        return AllocationResult(total_allocated_amount=allocated_amount)


def build_static_pipeline() -> AllocationPipeline:
    return AllocationPipeline.for_legacy_prepared_utility(
        participant_resolver=PassThroughParticipantResolver(),
        utility_function_builder=StaticUtilityFunctionBuilder(),
        allocator=StaticShapleyAllocator(),
    )


def test_contribution_input_dataclasses_support_minimal_instantiation() -> None:
    participant_input = ParticipantContributionInput()
    batch = ContributionInputBatch()
    participant_field_names = {field.name for field in fields(ParticipantContributionInput)}
    batch_field_names = {field.name for field in fields(ContributionInputBatch)}

    assert participant_input.participant_id == ""
    assert participant_input.metadata == {}
    assert "quality_score" not in participant_field_names
    assert "quality_weight" not in participant_field_names
    assert not hasattr(participant_input, "quality_score")
    assert not hasattr(participant_input, "quality_weight")
    assert "quality_score" not in batch_field_names
    assert "quality_weight" not in batch_field_names
    assert batch.participant_inputs == ()
    assert batch.metadata == {}
    assert batch.constraints == {}


def test_participant_resolution_dataclasses_support_minimal_instantiation() -> None:
    participant = AllocationParticipant()
    request = ParticipantResolutionRequest()
    result = ParticipantResolutionResult()

    assert participant.participant_display_name == ""
    assert request.contribution_inputs == ()
    assert result.participants == ()
    assert result.diagnostics == {}


def test_allocation_result_dataclasses_support_minimal_instantiation() -> None:
    participant_result = ParticipantAllocationResult()
    allocation_result = AllocationResult()

    assert participant_result.allocated_amount is None
    assert participant_result.diagnostics == {}
    assert allocation_result.participant_results == ()
    assert allocation_result.diagnostics == {}


def test_pipeline_accepts_contribution_input_batch_and_returns_allocation_result() -> None:
    pipeline = build_static_pipeline()
    allocation_input = ContributionInputBatch(
        participant_inputs=(
            ParticipantContributionInput(participant_id="participant-1"),
        ),
        total_amount=10.0,
    )

    result = pipeline.run(allocation_input)

    assert isinstance(result, AllocationResult)
    assert result.total_allocated_amount == 10.0
    assert result.participant_results[0].participant_id == "participant-1"


def test_metadata_does_not_affect_allocation_output() -> None:
    pipeline = AllocationPipeline.for_legacy_prepared_utility(
        participant_resolver=MetadataSensitiveParticipantResolver(),
        utility_function_builder=MetadataSensitiveUtilityFunctionBuilder(),
        allocator=MetadataSensitiveShapleyAllocator(),
    )
    base_input = ContributionInputBatch(
        participant_inputs=(
            ParticipantContributionInput(
                participant_id="participant-1",
                metadata={"metadata_score": 999},
            ),
        ),
        total_amount=10.0,
    )
    metadata_input = ContributionInputBatch(
        participant_inputs=base_input.participant_inputs,
        total_amount=10.0,
        metadata={"metadata_score": 999, "ranking_weight": 999},
    )

    assert pipeline.run(base_input) == pipeline.run(metadata_input)


def test_pipeline_and_allocator_skeletons_support_minimal_instantiation() -> None:
    class StubParticipantResolver(BaseParticipantResolver):
        def resolve(
            self,
            request: ParticipantResolutionRequest,
        ) -> ParticipantResolutionResult:
            return ParticipantResolutionResult()

    class StubUtilityFunction(CoalitionUtilityFunction):
        def evaluate(self, participant_ids: set[str]) -> float:
            raise NotImplementedError

    class StubUtilityFunctionBuilder(UtilityFunctionBuilder):
        def build(
            self,
            allocation_input: ContributionInputBatch,
            participants: tuple[AllocationParticipant, ...],
        ) -> CoalitionUtilityFunction:
            return StubUtilityFunction()

    resolver = StubParticipantResolver()
    utility_builder = StubUtilityFunctionBuilder()
    allocator = ShapleyAllocator()
    pipeline = AllocationPipeline.for_prd_simulation(
        participant_resolver=resolver,
        utility_function_builder=utility_builder,
        allocator=allocator,
    )
    prepared_input = ShapleyAllocationInput()

    assert isinstance(prepared_input, AllocationInput)
    assert isinstance(AllocationResult(), AllocationOutput)
    assert isinstance(allocator, BaseAllocator)
    assert pipeline is not None


def test_shapley_allocator_is_concrete_allocation_backend() -> None:
    allocator = ShapleyAllocator()

    result = allocator.allocate(
        ShapleyAllocationInput(utility_function=StaticUtilityFunction(0.0))
    )

    assert isinstance(result, AllocationResult)
    assert result.participant_results == ()
