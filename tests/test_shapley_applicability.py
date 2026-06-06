from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation.contribution_inputs import ParticipantContributionInput
from allocation.simulation import ShapleySimulationAllocator


def participant(participant_id: str) -> ParticipantContributionInput:
    return ParticipantContributionInput(
        participant_id=participant_id,
        participant_display_name=f"Display {participant_id}",
        metadata={"hidden_score": 999},
    )


def test_shapley_simulation_not_applicable_without_marginal_contributions() -> None:
    result = ShapleySimulationAllocator().allocate(
        (participant("a"), participant("b")),
        total_amount=Decimal("100"),
    )

    assert result.status == "not_applicable"
    assert result.allocations == ()
    assert result.total_allocated == Decimal("0")
    assert "marginal contribution" in result.not_applicable_reason


def test_shapley_simulation_allocates_with_valid_marginal_contributions() -> None:
    result = ShapleySimulationAllocator().allocate(
        (participant("a"), participant("b"), participant("c")),
        total_amount=Decimal("300000"),
        marginal_contributions={
            "a": Decimal("24"),
            "b": Decimal("18"),
            "c": Decimal("13"),
        },
    )

    assert result.status == "applicable"
    assert result.total_allocated == Decimal("300000.0000000000000000000000")
    assert sum(allocation.allocated_amount for allocation in result.allocations) == (
        Decimal("300000.0000000000000000000000")
    )
    assert sum(allocation.normalized_share for allocation in result.allocations) == (
        Decimal("1.000000000000000000000000000")
    )
    by_id = {allocation.participant_id: allocation for allocation in result.allocations}
    assert by_id["a"].raw_contribution == Decimal("24")
    assert by_id["b"].raw_contribution == Decimal("18")
    assert by_id["c"].raw_contribution == Decimal("13")
    assert by_id["a"].normalized_share == Decimal("0.4363636363636363636363636364")


def test_shapley_simulation_metadata_does_not_score() -> None:
    allocator = ShapleySimulationAllocator()
    base = allocator.allocate(
        (participant("a"), participant("b")),
        total_amount=Decimal("100"),
        marginal_contributions={"a": Decimal("1"), "b": Decimal("3")},
    )
    with_metadata = allocator.allocate(
        (
            ParticipantContributionInput(
                participant_id="a",
                participant_display_name="Display a",
                metadata={"marginal_contribution": 999},
            ),
            ParticipantContributionInput(
                participant_id="b",
                participant_display_name="Display b",
                metadata={"hidden_score": 999},
            ),
        ),
        total_amount=Decimal("100"),
        marginal_contributions={"a": Decimal("1"), "b": Decimal("3")},
    )

    assert with_metadata == base
