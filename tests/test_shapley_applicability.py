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
