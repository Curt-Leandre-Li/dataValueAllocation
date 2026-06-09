from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation.contribution_inputs import (
    ContributionSourceType,
    ParticipantContributionInput,
)
from allocation.simulation import WeightedContributionAllocator


def participant(
    participant_id: str,
    contribution: float,
    *,
    contribution_source_type: str,
) -> ParticipantContributionInput:
    return ParticipantContributionInput(
        participant_id=participant_id,
        participant_display_name=f"Display {participant_id}",
        model_utility_score=contribution,
        contribution_source_type=contribution_source_type,
        contribution_source_label="C3c provenance",
        source_assumption="Prepared allocation input source is declared.",
        metadata={"contribution_source_type": "contract_agreement"},
    )


def test_valid_contribution_source_types_are_accepted() -> None:
    for source_type in (
        ContributionSourceType.MEASURED_DATA.value,
        ContributionSourceType.EXPERT_ESTIMATE.value,
        ContributionSourceType.CONTRACT_AGREEMENT.value,
        ContributionSourceType.SIMULATION.value,
    ):
        prepared = participant(
            "participant-1",
            10.0,
            contribution_source_type=source_type,
        )

        assert prepared.contribution_source_type == source_type


def test_invalid_contribution_source_type_is_rejected() -> None:
    with pytest.raises(ValueError, match="contribution_source_type must be one of"):
        participant(
            "participant-1",
            10.0,
            contribution_source_type="metadata_score",
        )


def test_contribution_source_type_is_retained_on_public_scheme_allocations() -> None:
    result = WeightedContributionAllocator().allocate(
        (
            participant(
                "participant-1",
                2.0,
                contribution_source_type=ContributionSourceType.MEASURED_DATA.value,
            ),
            participant(
                "participant-2",
                6.0,
                contribution_source_type=ContributionSourceType.EXPERT_ESTIMATE.value,
            ),
        ),
        total_amount=Decimal("80"),
    )

    by_id = {allocation.participant_id: allocation for allocation in result.allocations}

    assert by_id["participant-1"].contribution_source_type == "measured_data"
    assert by_id["participant-2"].contribution_source_type == "expert_estimate"
    assert by_id["participant-1"].contribution_source_label == "C3c provenance"
    assert (
        by_id["participant-1"].source_assumption
        == "Prepared allocation input source is declared."
    )


def test_contribution_source_type_does_not_change_allocation_amounts() -> None:
    allocator = WeightedContributionAllocator()
    measured = allocator.allocate(
        (
            participant(
                "participant-1",
                2.0,
                contribution_source_type=ContributionSourceType.MEASURED_DATA.value,
            ),
            participant(
                "participant-2",
                6.0,
                contribution_source_type=ContributionSourceType.MEASURED_DATA.value,
            ),
        ),
        total_amount=Decimal("80"),
    )
    contract = allocator.allocate(
        (
            participant(
                "participant-1",
                2.0,
                contribution_source_type=ContributionSourceType.SIMULATION.value,
            ),
            participant(
                "participant-2",
                6.0,
                contribution_source_type=ContributionSourceType.SIMULATION.value,
            ),
        ),
        total_amount=Decimal("80"),
    )

    measured_amounts = tuple(
        allocation.allocated_amount for allocation in measured.allocations
    )
    contract_amounts = tuple(
        allocation.allocated_amount for allocation in contract.allocations
    )

    assert measured_amounts == contract_amounts


def test_metadata_source_type_is_not_a_hidden_scoring_channel() -> None:
    result = WeightedContributionAllocator().allocate(
        (
            ParticipantContributionInput(
                participant_id="participant-1",
                model_utility_score=2.0,
                contribution_source_type=ContributionSourceType.MEASURED_DATA.value,
                metadata={"contribution_source_type": "contract_agreement"},
            ),
            ParticipantContributionInput(
                participant_id="participant-2",
                model_utility_score=6.0,
                contribution_source_type=ContributionSourceType.MEASURED_DATA.value,
                metadata={"source_type_multiplier": 999},
            ),
        ),
        total_amount=Decimal("80"),
    )

    by_id = {allocation.participant_id: allocation for allocation in result.allocations}
    assert by_id["participant-1"].allocated_amount == Decimal("20.00")
    assert by_id["participant-2"].allocated_amount == Decimal("60.00")
