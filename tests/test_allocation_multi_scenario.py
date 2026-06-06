from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation.contribution_inputs import ParticipantContributionInput
from allocation.simulation import (
    AllocationScheme,
    AllocationSimulationRequest,
    run_allocation_simulation,
)


def participant(participant_id: str, contribution: float) -> ParticipantContributionInput:
    return ParticipantContributionInput(
        participant_id=participant_id,
        participant_display_name=f"Display {participant_id}",
        model_utility_score=contribution,
        metadata={"trace_only": "not scoring"},
    )


def test_multi_scheme_simulation_returns_side_by_side_results() -> None:
    result = run_allocation_simulation(
        AllocationSimulationRequest(
            participant_inputs=(participant("a", 2.0), participant("b", 6.0)),
            total_amount=Decimal("80"),
            schemes=(
                AllocationScheme(
                    scheme_id="weighted",
                    scheme_name="Weighted contribution",
                    allocator_type="weighted_contribution",
                    assumptions=("uses public model_utility_score",),
                ),
                AllocationScheme(
                    scheme_id="contract",
                    scheme_name="Contract ratio",
                    allocator_type="contract_ratio",
                    ratios={"a": Decimal("0.50"), "b": Decimal("0.50")},
                    assumptions=("uses configured contract ratios",),
                ),
                AllocationScheme(
                    scheme_id="shapley",
                    scheme_name="Shapley",
                    allocator_type="shapley",
                    assumptions=("requires explicit marginal contributions",),
                ),
            ),
        )
    )

    by_scheme = {scheme.scheme_id: scheme for scheme in result.scheme_results}
    assert tuple(by_scheme) == ("weighted", "contract", "shapley")
    assert by_scheme["weighted"].status == "applicable"
    assert by_scheme["contract"].status == "applicable"
    assert by_scheme["shapley"].status == "not_applicable"
    assert by_scheme["weighted"].total_allocated == Decimal("80.00")
    assert by_scheme["contract"].total_allocated == Decimal("80.00")
    assert by_scheme["shapley"].not_applicable_reason


def test_multi_scheme_applicable_results_conserve_distributable_pool() -> None:
    result = run_allocation_simulation(
        AllocationSimulationRequest(
            participant_inputs=(participant("a", 1.0), participant("b", 3.0)),
            total_amount=Decimal("120"),
            schemes=(
                AllocationScheme(
                    scheme_id="weighted",
                    scheme_name="Weighted contribution",
                    allocator_type="weighted_contribution",
                ),
                AllocationScheme(
                    scheme_id="contract",
                    scheme_name="Contract ratio",
                    allocator_type="contract_ratio",
                    ratios={"a": Decimal("0.10"), "b": Decimal("0.90")},
                ),
            ),
        )
    )

    for scheme_result in result.scheme_results:
        assert scheme_result.status == "applicable"
        assert scheme_result.total_allocated == Decimal("120.00")
        assert sum(
            allocation.allocated_amount for allocation in scheme_result.allocations
        ) == Decimal("120.00")
