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
from allocation.simulation import ContractRatioAllocator


def participant(participant_id: str) -> ParticipantContributionInput:
    return ParticipantContributionInput(
        participant_id=participant_id,
        participant_display_name=f"Display {participant_id}",
    )


def test_contract_ratio_allocator_uses_configurable_ratios() -> None:
    result = ContractRatioAllocator().allocate(
        (participant("a"), participant("b")),
        total_amount=Decimal("100"),
        ratios={"a": Decimal("0.25"), "b": Decimal("0.75")},
        scheme_id="contract",
        scheme_name="Contract ratio",
        assumptions=("ratios configured by contract",),
    )

    by_id = {allocation.participant_id: allocation for allocation in result.allocations}
    assert result.status == "applicable"
    assert by_id["a"].normalized_share == Decimal("0.25")
    assert by_id["b"].normalized_share == Decimal("0.75")
    assert by_id["a"].allocated_amount == Decimal("25.00")
    assert by_id["b"].allocated_amount == Decimal("75.00")
    assert result.total_allocated == Decimal("100.00")


def test_contract_ratio_allocator_validates_ratio_sum() -> None:
    with pytest.raises(ValueError, match="ratios must sum to 1"):
        ContractRatioAllocator().allocate(
            (participant("a"), participant("b")),
            total_amount=Decimal("100"),
            ratios={"a": Decimal("0.25"), "b": Decimal("0.70")},
        )


def test_contract_ratio_allocator_rejects_negative_ratio() -> None:
    with pytest.raises(ValueError, match="ratios must be non-negative"):
        ContractRatioAllocator().allocate(
            (participant("a"), participant("b")),
            total_amount=Decimal("100"),
            ratios={"a": Decimal("-0.25"), "b": Decimal("1.25")},
        )


def test_contract_ratio_allocator_is_not_fixed_to_one_demo_ratio() -> None:
    result = ContractRatioAllocator().allocate(
        (participant("a"), participant("b")),
        total_amount=Decimal("100"),
        ratios={"a": Decimal("0.20"), "b": Decimal("0.80")},
    )

    by_id = {allocation.participant_id: allocation for allocation in result.allocations}
    assert by_id["a"].allocated_amount == Decimal("20.00")
    assert by_id["b"].allocated_amount == Decimal("80.00")
