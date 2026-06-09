from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation import ContributionInputBatch
from daus import (
    ContributionSignal,
    ContributionSubject,
    UtilityComputationInput,
    calculate_daus,
)
from daus_adapters import (
    ShuyuanDausEvidence,
    daus_result_to_contribution_input_batch,
    shuyuan_evidence_to_daus_input,
)


def test_daus_result_to_allocation_adapter_preserves_existing_shape() -> None:
    result = calculate_daus(
        (
            UtilityComputationInput(
                subject=ContributionSubject(subject_id="a", label="Participant A"),
                measured_contribution_units=Decimal("20"),
                context_factor=Decimal("1"),
                adjustment_signals=full_strength_signals("measured_data"),
                contribution_source_type="measured_data",
                confidence_level=Decimal("0.8"),
                evidence="measured DAUS fixture evidence",
            ),
            UtilityComputationInput(
                subject=ContributionSubject(subject_id="b", label="Participant B"),
                measured_contribution_units=Decimal("20"),
                context_factor=Decimal("1"),
                adjustment_signals=full_strength_signals("expert_estimate"),
                contribution_source_type="expert_estimate",
                confidence_level=Decimal("0.7"),
                evidence="expert DAUS fixture evidence",
            ),
        )
    )

    batch = daus_result_to_contribution_input_batch(result, total_amount=90.0)

    assert isinstance(batch, ContributionInputBatch)
    assert batch.total_amount == 90.0
    assert [item.participant_id for item in batch.participant_inputs] == ["a", "b"]
    assert [item.contribution_source_type for item in batch.participant_inputs] == [
        "measured_data",
        "expert_estimate",
    ]
    assert batch.metadata == {
        "daus_status": "applicable",
        "daus_calculation_mode": "adjusted_utility",
    }


def test_shuyuan_adapter_maps_project_evidence_to_core_input() -> None:
    evidence = ShuyuanDausEvidence(
        participant_id="source-a",
        role="Source A",
        measured_shuyuan=Decimal("10"),
        quality_score=Decimal("90"),
        scenario_factor=Decimal("1.1"),
        coverage_score=Decimal("80"),
        scarcity_score=Decimal("70"),
        sample_score=Decimal("60"),
        contribution_source_type="simulation",
        confidence_level=Decimal("0.5"),
        evidence="project adapter fixture",
        assumptions=("project evidence mapped by adapter",),
    )

    daus_input = shuyuan_evidence_to_daus_input(evidence)

    assert daus_input.subject.subject_id == "source-a"
    assert daus_input.measured_contribution_units == Decimal("10")
    assert daus_input.contribution_source_type == "simulation"


def full_strength_signals(source_type: str) -> tuple[ContributionSignal, ...]:
    return tuple(
        ContributionSignal(
            signal_name=name,
            score=Decimal("100"),
            source_type=source_type,
            confidence_level=Decimal("0.8"),
            evidence=f"{name} adapter fixture",
        )
        for name in ("quality", "coverage", "scarcity", "sample")
    )
