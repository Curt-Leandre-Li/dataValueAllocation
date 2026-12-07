from __future__ import annotations

import sys
from collections.abc import Collection
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation.allocation_result import AllocationResult
from allocation.contribution_inputs import ContributionInputBatch
from allocation.participant_resolver import (
    AllocationParticipant,
    ParticipantResolutionResult,
)
from allocation.shapley_allocator import ShapleyAllocationInput, ShapleyAllocator
from allocation.utility_function import CoalitionUtilityFunction


class MappingUtilityFunction(CoalitionUtilityFunction):
    def __init__(self, values_by_coalition: dict[frozenset[str], float]) -> None:
        self.values_by_coalition = values_by_coalition

    def evaluate(self, participant_ids: Collection[str]) -> float:
        return self.values_by_coalition.get(frozenset(participant_ids), 0.0)


def participant(participant_id: str, display_name: str = "") -> AllocationParticipant:
    return AllocationParticipant(
        participant_id=participant_id,
        participant_display_name=display_name,
    )


def allocation_input(
    participants: tuple[AllocationParticipant, ...],
    utility_values: dict[frozenset[str], float] | None = None,
    total_amount: float | None = None,
) -> ShapleyAllocationInput:
    return ShapleyAllocationInput(
        contribution_inputs=ContributionInputBatch(total_amount=total_amount),
        participant_resolution=ParticipantResolutionResult(participants=participants),
        utility_function=MappingUtilityFunction(utility_values or {}),
        total_amount=total_amount,
    )


def test_single_participant_gets_full_marginal_contribution_and_amount() -> None:
    allocator = ShapleyAllocator()

    result = allocator.allocate(
        allocation_input(
            participants=(participant("hospital-a", "Hospital A"),),
            utility_values={
                frozenset(): 0.0,
                frozenset({"hospital-a"}): 7.0,
            },
            total_amount=70.0,
        )
    )

    participant_result = result.participant_results[0]
    assert participant_result.participant_id == "hospital-a"
    assert participant_result.participant_display_name == "Hospital A"
    assert participant_result.raw_contribution == pytest.approx(7.0)
    assert participant_result.normalized_share == pytest.approx(1.0)
    assert participant_result.allocated_amount == pytest.approx(70.0)
    assert result.total_allocated_amount == pytest.approx(70.0)


def test_two_additive_participants_are_allocated_by_individual_utility() -> None:
    allocator = ShapleyAllocator()

    result = allocator.allocate(
        allocation_input(
            participants=(participant("a"), participant("b")),
            utility_values={
                frozenset(): 0.0,
                frozenset({"a"}): 2.0,
                frozenset({"b"}): 6.0,
                frozenset({"a", "b"}): 8.0,
            },
            total_amount=80.0,
        )
    )

    by_id = {result.participant_id: result for result in result.participant_results}
    assert by_id["a"].raw_contribution == pytest.approx(2.0)
    assert by_id["b"].raw_contribution == pytest.approx(6.0)
    assert by_id["a"].normalized_share == pytest.approx(0.25)
    assert by_id["b"].normalized_share == pytest.approx(0.75)
    assert by_id["a"].allocated_amount == pytest.approx(20.0)
    assert by_id["b"].allocated_amount == pytest.approx(60.0)


def test_two_participant_synergy_is_split_by_shapley_rule() -> None:
    allocator = ShapleyAllocator()

    result = allocator.allocate(
        allocation_input(
            participants=(participant("a"), participant("b")),
            utility_values={
                frozenset(): 0.0,
                frozenset({"a"}): 1.0,
                frozenset({"b"}): 3.0,
                frozenset({"a", "b"}): 10.0,
            },
        )
    )

    by_id = {result.participant_id: result for result in result.participant_results}
    assert by_id["a"].raw_contribution == pytest.approx(4.0)
    assert by_id["b"].raw_contribution == pytest.approx(6.0)
    assert by_id["a"].normalized_share == pytest.approx(0.4)
    assert by_id["b"].normalized_share == pytest.approx(0.6)
    assert by_id["a"].allocated_amount is None
    assert by_id["b"].allocated_amount is None
    assert result.total_allocated_amount is None


def test_empty_participant_resolution_returns_empty_allocation_result() -> None:
    allocator = ShapleyAllocator()

    result = allocator.allocate(ShapleyAllocationInput())

    assert result == AllocationResult()


def test_missing_utility_function_raises_value_error() -> None:
    allocator = ShapleyAllocator()

    with pytest.raises(ValueError, match="utility_function is required"):
        allocator.allocate(
            ShapleyAllocationInput(
                participant_resolution=ParticipantResolutionResult(
                    participants=(participant("a"),)
                )
            )
        )


def test_duplicate_participant_ids_raise_value_error() -> None:
    allocator = ShapleyAllocator()

    with pytest.raises(ValueError, match="participant_id values must be unique"):
        allocator.allocate(
            allocation_input(
                participants=(participant("a"), participant("a")),
                utility_values={
                    frozenset(): 0.0,
                    frozenset({"a"}): 1.0,
                },
            )
        )


def test_empty_participant_id_raises_value_error() -> None:
    allocator = ShapleyAllocator()

    with pytest.raises(ValueError, match="participant_id is required"):
        allocator.allocate(
            allocation_input(
                participants=(participant(""),),
                utility_values={frozenset(): 0.0, frozenset({""}): 1.0},
            )
        )


def test_zero_raw_contribution_total_does_not_fallback_to_equal_split() -> None:
    allocator = ShapleyAllocator()

    result = allocator.allocate(
        allocation_input(
            participants=(participant("a"), participant("b")),
            utility_values={
                frozenset(): 0.0,
                frozenset({"a"}): 0.0,
                frozenset({"b"}): 0.0,
                frozenset({"a", "b"}): 0.0,
            },
            total_amount=100.0,
        )
    )

    assert [participant.normalized_share for participant in result.participant_results] == [
        0.0,
        0.0,
    ]
    assert [participant.allocated_amount for participant in result.participant_results] == [
        0.0,
        0.0,
    ]
    assert result.total_allocated_amount == 0.0
    assert result.diagnostics["normalization"] == "zero_or_negative_raw_total"


def test_output_order_matches_participant_resolution_order() -> None:
    allocator = ShapleyAllocator()

    result = allocator.allocate(
        allocation_input(
            participants=(participant("b"), participant("a")),
            utility_values={
                frozenset(): 0.0,
                frozenset({"a"}): 2.0,
                frozenset({"b"}): 3.0,
                frozenset({"a", "b"}): 5.0,
            },
        )
    )

    assert [participant.participant_id for participant in result.participant_results] == [
        "b",
        "a",
    ]


class CountingUtilityFunction(CoalitionUtilityFunction):
    def __init__(self, utility_by_participant: dict[str, float], is_additive: bool) -> None:
        self.utility_by_participant = utility_by_participant
        self._is_additive = is_additive
        self.evaluations = 0

    @property
    def is_additive(self) -> bool:
        return self._is_additive

    def evaluate(self, participant_ids: Collection[str]) -> float:
        self.evaluations += 1
        return sum(self.utility_by_participant[participant_id] for participant_id in participant_ids)


def _counting_input(utility_function: CountingUtilityFunction) -> ShapleyAllocationInput:
    participants = tuple(participant(participant_id) for participant_id in utility_function.utility_by_participant)
    return ShapleyAllocationInput(
        contribution_inputs=ContributionInputBatch(),
        participant_resolution=ParticipantResolutionResult(participants=participants),
        utility_function=utility_function,
    )


def test_declared_additive_utility_skips_coalition_enumeration() -> None:
    utilities = {"a": 1.5, "b": 4.0, "c": 0.0, "d": 2.5, "e": 7.0, "f": 3.0}
    additive = CountingUtilityFunction(utilities, is_additive=True)
    enumerated = CountingUtilityFunction(utilities, is_additive=False)

    fast = ShapleyAllocator().compute_raw_contributions(_counting_input(additive))
    exact = ShapleyAllocator().compute_raw_contributions(_counting_input(enumerated))

    participant_count = len(utilities)
    assert additive.evaluations == participant_count + 1
    assert enumerated.evaluations == participant_count * 2 ** participant_count
    assert fast.keys() == exact.keys()
    for participant_id in utilities:
        assert fast[participant_id] == pytest.approx(exact[participant_id])
        assert fast[participant_id] == pytest.approx(utilities[participant_id])


def test_utility_functions_are_not_additive_unless_declared() -> None:
    assert MappingUtilityFunction({}).is_additive is False


def test_model_utility_builder_declares_additivity() -> None:
    from allocation.utility_function import AdditiveModelUtilityFunction

    assert AdditiveModelUtilityFunction({"a": 1.0}).is_additive is True
