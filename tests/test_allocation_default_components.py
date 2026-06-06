from __future__ import annotations

import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation.allocation_pipeline import AllocationPipeline
from allocation.contribution_inputs import (
    ContributionInputBatch,
    ParticipantContributionInput,
)
from allocation.participant_resolver import (
    AllocationParticipant,
    ParticipantInputResolver,
    ParticipantResolutionRequest,
)
from allocation.shapley_allocator import ShapleyAllocator
from allocation.utility_function import (
    AdditiveModelUtilityFunction,
    ModelUtilityFunctionBuilder,
)
from shuyuan_metering.adapter import weighted_shuyuan_to_contribution_input_batch
from shuyuan_metering.rules import weight_medical_shuyuans
from shuyuan_metering.schemas import MedicalFieldShuyuan


def contribution_input(
    participant_id: str,
    model_utility_score: float | None,
    metadata: dict[str, object] | None = None,
) -> ParticipantContributionInput:
    return ParticipantContributionInput(
        participant_id=participant_id,
        participant_display_name=f"Display {participant_id}",
        sample_count=10,
        feature_count=2,
        model_utility_score=model_utility_score,
        metadata=metadata or {},
    )


def medical_shuyuan(
    shuyuan_id: str,
    canonical_name: str,
    medical_domain: str,
    participant_id: str,
) -> MedicalFieldShuyuan:
    return MedicalFieldShuyuan(
        shuyuan_id=shuyuan_id,
        canonical_name=canonical_name,
        raw_field_name=canonical_name.replace("_", " "),
        medical_domain=medical_domain,
        participant_id=participant_id,
        sample_count=10,
    )


def test_participant_input_resolver_preserves_prepared_participants() -> None:
    resolver = ParticipantInputResolver()

    result = resolver.resolve(
        ParticipantResolutionRequest(
            contribution_inputs=(
                contribution_input("participant-2", 2.0),
                contribution_input("participant-1", 1.0),
            ),
            metadata={"ignored": "not copied"},
        )
    )

    assert [participant.participant_id for participant in result.participants] == [
        "participant-2",
        "participant-1",
    ]
    assert result.participants[0].participant_display_name == "Display participant-2"
    assert result.participants[0].metadata == {}


def test_participant_input_resolver_rejects_duplicate_ids() -> None:
    resolver = ParticipantInputResolver()

    with pytest.raises(ValueError, match="participant_id values must be unique"):
        resolver.resolve(
            ParticipantResolutionRequest(
                contribution_inputs=(
                    contribution_input("participant-1", 1.0),
                    contribution_input("participant-1", 2.0),
                )
            )
        )


def test_model_utility_function_builder_uses_only_model_utility_score() -> None:
    builder = ModelUtilityFunctionBuilder()
    participants = (
        AllocationParticipant(participant_id="participant-1"),
        AllocationParticipant(participant_id="participant-2"),
    )

    utility_function = builder.build(
        allocation_input=ContributionInputBatch(
            participant_inputs=(
                contribution_input(
                    "participant-1",
                    3.0,
                    metadata={"hidden_score": 999},
                ),
                contribution_input("participant-2", None),
            ),
            metadata={"hidden_score": 999},
        ),
        participants=participants,
    )

    assert isinstance(utility_function, AdditiveModelUtilityFunction)
    assert utility_function.evaluate({"participant-1"}) == 3.0
    assert utility_function.evaluate({"participant-2"}) == 0.0
    assert utility_function.evaluate({"participant-1", "participant-2"}) == 3.0


def test_model_utility_function_builder_rejects_negative_utility_score() -> None:
    builder = ModelUtilityFunctionBuilder()

    with pytest.raises(ValueError, match="model_utility_score must be non-negative"):
        builder.build(
            allocation_input=ContributionInputBatch(
                participant_inputs=(contribution_input("participant-1", -1.0),)
            ),
            participants=(AllocationParticipant(participant_id="participant-1"),),
        )


def test_shuyuan_metering_feeds_real_allocation_pipeline_components() -> None:
    weighted_shuyuan = weight_medical_shuyuans(
        (
            medical_shuyuan(
                "shuyuan-1",
                "tumor_gene_mutation_status",
                "oncology",
                "participant-1",
            ),
            medical_shuyuan(
                "shuyuan-2",
                "routine_blood_count",
                "general_clinical",
                "participant-2",
            ),
        )
    )
    allocation_input = weighted_shuyuan_to_contribution_input_batch(
        weighted_shuyuan,
        participant_display_names={
            "participant-1": "Participant One",
            "participant-2": "Participant Two",
        },
    )

    pipeline = AllocationPipeline(
        participant_resolver=ParticipantInputResolver(),
        utility_function_builder=ModelUtilityFunctionBuilder(),
        allocator=ShapleyAllocator(),
    )

    result = pipeline.run(allocation_input)
    by_id = {result.participant_id: result for result in result.participant_results}
    total_weight = sum(
        weighted_item.shuyuan_weight for weighted_item in weighted_shuyuan
    )

    assert by_id["participant-1"].raw_contribution == pytest.approx(
        weighted_shuyuan[0].shuyuan_weight
    )
    assert by_id["participant-2"].raw_contribution == pytest.approx(
        weighted_shuyuan[1].shuyuan_weight
    )
    assert by_id["participant-1"].normalized_share == pytest.approx(
        weighted_shuyuan[0].shuyuan_weight / total_weight
    )
    assert by_id["participant-2"].normalized_share == pytest.approx(
        weighted_shuyuan[1].shuyuan_weight / total_weight
    )
