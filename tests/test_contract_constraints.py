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
from allocation.simulation import (
    AllocationScheme,
    AllocationSimulationRequest,
    ContractConstraintSet,
    ContractRatioAllocator,
    FixedServiceFee,
    ManualAdjustment,
    ParticipantCap,
    ParticipantFloor,
    WeightedContributionAllocator,
    run_allocation_simulation,
)


def participant(participant_id: str, contribution: float = 1.0) -> ParticipantContributionInput:
    return ParticipantContributionInput(
        participant_id=participant_id,
        participant_display_name=f"Display {participant_id}",
        model_utility_score=contribution,
    )


def test_fixed_service_fee_is_recorded_and_deducted_before_distribution() -> None:
    result = WeightedContributionAllocator().allocate(
        (participant("a", 2.0), participant("b", 6.0)),
        total_amount=Decimal("100"),
        contract_constraints=ContractConstraintSet(
            fixed_service_fees=(
                FixedServiceFee(
                    recipient_id="service-provider",
                    amount=Decimal("10"),
                    reason="Contracted platform service fee.",
                ),
            ),
        ),
    )

    by_id = {allocation.participant_id: allocation for allocation in result.allocations}

    assert result.status == "applicable"
    assert result.service_fee_allocations[0].recipient_id == "service-provider"
    assert result.service_fee_allocations[0].amount == Decimal("10")
    assert by_id["a"].allocated_amount == Decimal("22.50")
    assert by_id["b"].allocated_amount == Decimal("67.50")
    assert result.total_allocated == Decimal("100.00")
    assert (
        sum(allocation.allocated_amount for allocation in result.allocations)
        + sum(fee.amount for fee in result.service_fee_allocations)
    ) == Decimal("100.00")


def test_fixed_service_fee_larger_than_pool_returns_invalid_configuration() -> None:
    result = WeightedContributionAllocator().allocate(
        (participant("a", 2.0), participant("b", 6.0)),
        total_amount=Decimal("100"),
        contract_constraints=ContractConstraintSet(
            fixed_service_fees=(
                FixedServiceFee(
                    recipient_id="service-provider",
                    amount=Decimal("120"),
                    reason="Oversized service fee.",
                ),
            ),
        ),
    )

    assert result.status == "not_applicable"
    assert result.allocations == ()
    assert result.service_fee_allocations == ()
    assert result.total_allocated == Decimal("0")
    assert "invalid_configuration" in result.not_applicable_reason
    assert "fixed service fee" in result.not_applicable_reason


def test_floor_and_cap_constraints_are_applied_without_breaking_conservation() -> None:
    result = WeightedContributionAllocator().allocate(
        (participant("a", 1.0), participant("b", 3.0)),
        total_amount=Decimal("100"),
        contract_constraints=ContractConstraintSet(
            floors=(
                ParticipantFloor(
                    participant_id="a",
                    minimum_amount=Decimal("40"),
                    reason="Negotiated minimum.",
                ),
            ),
            caps=(
                ParticipantCap(
                    participant_id="b",
                    maximum_amount=Decimal("50"),
                    reason="Negotiated maximum.",
                ),
            ),
        ),
    )

    by_id = {allocation.participant_id: allocation for allocation in result.allocations}

    assert result.status == "applicable"
    assert by_id["a"].allocated_amount == Decimal("50.00")
    assert by_id["b"].allocated_amount == Decimal("50.00")
    assert result.total_allocated == Decimal("100.00")


def test_impossible_floor_configuration_returns_structured_failure() -> None:
    result = ContractRatioAllocator().allocate(
        (participant("a"), participant("b")),
        total_amount=Decimal("100"),
        ratios={"a": Decimal("0.50"), "b": Decimal("0.50")},
        contract_constraints=ContractConstraintSet(
            floors=(
                ParticipantFloor(
                    participant_id="a",
                    minimum_amount=Decimal("70"),
                    reason="Minimum for A.",
                ),
                ParticipantFloor(
                    participant_id="b",
                    minimum_amount=Decimal("40"),
                    reason="Minimum for B.",
                ),
            )
        ),
    )

    assert result.status == "not_applicable"
    assert "invalid_configuration" in result.not_applicable_reason
    assert "floor" in result.not_applicable_reason


def test_impossible_cap_configuration_returns_structured_failure() -> None:
    result = ContractRatioAllocator().allocate(
        (participant("a"), participant("b")),
        total_amount=Decimal("100"),
        ratios={"a": Decimal("0.50"), "b": Decimal("0.50")},
        contract_constraints=ContractConstraintSet(
            caps=(
                ParticipantCap(
                    participant_id="a",
                    maximum_amount=Decimal("40"),
                    reason="Cap for A.",
                ),
                ParticipantCap(
                    participant_id="b",
                    maximum_amount=Decimal("40"),
                    reason="Cap for B.",
                ),
            )
        ),
    )

    assert result.status == "not_applicable"
    assert "invalid_configuration" in result.not_applicable_reason
    assert "cap" in result.not_applicable_reason


def test_manual_adjustment_requires_reason_and_approver() -> None:
    with pytest.raises(ValueError, match="reason is required"):
        ManualAdjustment(
            participant_id="a",
            amount_delta=Decimal("10"),
            reason="",
            approver="committee",
        )

    with pytest.raises(ValueError, match="approver is required"):
        ManualAdjustment(
            participant_id="a",
            amount_delta=Decimal("10"),
            reason="Committee calibration.",
            approver="",
        )


def test_valid_manual_adjustments_record_magnitude_and_preserve_pool() -> None:
    result = ContractRatioAllocator().allocate(
        (participant("a"), participant("b")),
        total_amount=Decimal("100"),
        ratios={"a": Decimal("0.50"), "b": Decimal("0.50")},
        contract_constraints=ContractConstraintSet(
            manual_adjustments=(
                ManualAdjustment(
                    participant_id="a",
                    amount_delta=Decimal("10"),
                    reason="Committee-approved calibration.",
                    approver="allocation committee",
                ),
                ManualAdjustment(
                    participant_id="b",
                    amount_delta=Decimal("-10"),
                    reason="Committee-approved calibration.",
                    approver="allocation committee",
                ),
            )
        ),
    )

    by_id = {allocation.participant_id: allocation for allocation in result.allocations}

    assert result.status == "applicable"
    assert by_id["a"].allocated_amount == Decimal("60.00")
    assert by_id["b"].allocated_amount == Decimal("40.00")
    assert by_id["a"].diagnostics["manual_adjustment_delta"] == Decimal("10")
    assert by_id["a"].diagnostics["manual_adjustment_reason"] == (
        "Committee-approved calibration."
    )
    assert by_id["a"].diagnostics["manual_adjustment_approver"] == (
        "allocation committee"
    )
    assert result.total_allocated == Decimal("100.00")


def test_non_conserving_manual_adjustment_is_rejected() -> None:
    result = ContractRatioAllocator().allocate(
        (participant("a"), participant("b")),
        total_amount=Decimal("100"),
        ratios={"a": Decimal("0.50"), "b": Decimal("0.50")},
        contract_constraints=ContractConstraintSet(
            manual_adjustments=(
                ManualAdjustment(
                    participant_id="a",
                    amount_delta=Decimal("10"),
                    reason="One-sided increase.",
                    approver="allocation committee",
                ),
            )
        ),
    )

    assert result.status == "not_applicable"
    assert "invalid_manual_adjustment" in result.not_applicable_reason


def test_scheme_level_contract_constraints_are_applied_in_multi_simulation() -> None:
    result = run_allocation_simulation(
        AllocationSimulationRequest(
            participant_inputs=(participant("a"), participant("b")),
            total_amount=Decimal("100"),
            schemes=(
                AllocationScheme(
                    scheme_id="contract",
                    scheme_name="Contract ratio",
                    allocator_type="contract_ratio",
                    ratios={"a": Decimal("0.50"), "b": Decimal("0.50")},
                    contract_constraints=ContractConstraintSet(
                        fixed_service_fees=(
                            FixedServiceFee(
                                recipient_id="service-provider",
                                amount=Decimal("20"),
                                reason="Contracted service fee.",
                            ),
                        )
                    ),
                ),
            ),
        )
    )

    scheme = result.scheme_results[0]
    by_id = {allocation.participant_id: allocation for allocation in scheme.allocations}

    assert scheme.status == "applicable"
    assert scheme.service_fee_allocations[0].amount == Decimal("20")
    assert by_id["a"].allocated_amount == Decimal("40.00")
    assert by_id["b"].allocated_amount == Decimal("40.00")
    assert scheme.total_allocated == Decimal("100.00")
