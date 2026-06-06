from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation.contribution_inputs import ParticipantContributionInput
from allocation.simulation import WeightedContributionAllocator


def participant(
    participant_id: str,
    contribution: float | None,
    metadata: dict[str, object] | None = None,
) -> ParticipantContributionInput:
    return ParticipantContributionInput(
        participant_id=participant_id,
        participant_display_name=f"Display {participant_id}",
        model_utility_score=contribution,
        sample_count=10,
        feature_count=2,
        metadata=metadata or {},
    )


def test_weighted_contribution_allocator_allocates_by_public_contribution_value() -> None:
    result = WeightedContributionAllocator().allocate(
        (
            participant("a", 2.0),
            participant("b", 6.0),
        ),
        total_amount=Decimal("80"),
        scheme_id="weighted",
        scheme_name="Weighted contribution",
        assumptions=("model_utility_score is the public contribution value",),
    )

    by_id = {allocation.participant_id: allocation for allocation in result.allocations}
    assert result.status == "applicable"
    assert by_id["a"].normalized_share == Decimal("0.25")
    assert by_id["b"].normalized_share == Decimal("0.75")
    assert by_id["a"].allocated_amount == Decimal("20.00")
    assert by_id["b"].allocated_amount == Decimal("60.00")
    assert result.total_allocated == Decimal("80.00")


def test_weighted_contribution_allocator_rejects_negative_contribution_value() -> None:
    with pytest.raises(ValueError, match="contribution value must be non-negative"):
        WeightedContributionAllocator().allocate(
            (participant("a", -1.0),),
            total_amount=Decimal("80"),
        )


def test_weighted_contribution_total_zero_is_not_equal_split() -> None:
    result = WeightedContributionAllocator().allocate(
        (
            participant("a", 0.0),
            participant("b", None),
        ),
        total_amount=Decimal("100"),
    )

    assert result.status == "not_applicable"
    assert result.allocations == ()
    assert result.total_allocated == Decimal("0")
    assert "total contribution" in result.not_applicable_reason


def test_weighted_contribution_allocator_ignores_metadata_as_scoring_input() -> None:
    allocator = WeightedContributionAllocator()
    base = allocator.allocate(
        (
            participant("a", 2.0),
            participant("b", 6.0),
        ),
        total_amount=Decimal("80"),
    )
    with_metadata = allocator.allocate(
        (
            participant("a", 2.0, metadata={"hidden_score": 999}),
            participant("b", 6.0, metadata={"model_utility_score": 999}),
        ),
        total_amount=Decimal("80"),
    )

    assert with_metadata == base
