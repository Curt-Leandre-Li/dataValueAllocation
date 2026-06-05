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


def test_contribution_input_dataclasses_support_minimal_instantiation() -> None:
    participant_input = ParticipantContributionInput()
    batch = ContributionInputBatch()
    participant_field_names = {field.name for field in fields(ParticipantContributionInput)}

    assert participant_input.participant_id == ""
    assert participant_input.metadata == {}
    assert "quality_score" not in participant_field_names
    assert not hasattr(participant_input, "quality_score")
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
    pipeline = AllocationPipeline(
        participant_resolver=resolver,
        utility_function_builder=utility_builder,
        allocator=allocator,
    )
    prepared_input = ShapleyAllocationInput()

    assert isinstance(prepared_input, AllocationInput)
    assert isinstance(AllocationResult(), AllocationOutput)
    assert isinstance(allocator, BaseAllocator)
    assert pipeline is not None


def test_shapley_allocator_methods_are_declared_but_not_implemented() -> None:
    allocator = ShapleyAllocator()

    try:
        allocator.allocate(ShapleyAllocationInput())
    except NotImplementedError:
        pass
    else:
        raise AssertionError("allocate() should remain unimplemented in the skeleton.")
