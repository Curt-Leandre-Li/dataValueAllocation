from __future__ import annotations

import ast
from collections.abc import Collection
from dataclasses import fields
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation.allocation_pipeline import AllocationPipeline
from allocation.allocation_result import AllocationResult, ParticipantAllocationResult
from allocation.contribution_inputs import (
    ContributionInputBatch,
    ParticipantContributionInput,
)
from allocation.participant_resolver import (
    AllocationParticipant,
    BaseParticipantResolver,
    ParticipantResolutionRequest,
    ParticipantResolutionResult,
)
from allocation.shapley_allocator import ShapleyAllocationInput, ShapleyAllocator
from allocation.utility_function import CoalitionUtilityFunction, UtilityFunctionBuilder
from token_weighting.adapter import weighted_tokens_to_contribution_input_batch
from token_weighting.rules import weight_medical_tokens
from token_weighting.schemas import MedicalFieldToken


class SumUtilityFunction(CoalitionUtilityFunction):
    def __init__(self, utility_by_participant: dict[str, float]) -> None:
        self.utility_by_participant = utility_by_participant

    def evaluate(self, participant_ids: Collection[str]) -> float:
        return sum(
            self.utility_by_participant[participant_id]
            for participant_id in participant_ids
        )


class PassThroughParticipantResolver(BaseParticipantResolver):
    def resolve(
        self,
        request: ParticipantResolutionRequest,
    ) -> ParticipantResolutionResult:
        return ParticipantResolutionResult(
            participants=tuple(
                AllocationParticipant(
                    participant_id=participant_input.participant_id,
                    participant_display_name=participant_input.participant_display_name,
                )
                for participant_input in request.contribution_inputs
            )
        )


class ModelUtilityFunctionBuilder(UtilityFunctionBuilder):
    def build(
        self,
        allocation_input: ContributionInputBatch,
        participants: tuple[AllocationParticipant, ...],
    ) -> CoalitionUtilityFunction:
        return SumUtilityFunction(
            {
                participant_input.participant_id: (
                    participant_input.model_utility_score or 0.0
                )
                for participant_input in allocation_input.participant_inputs
            }
        )


class UtilityEchoAllocator(ShapleyAllocator):
    def allocate(self, allocation_input: ShapleyAllocationInput) -> AllocationResult:
        participant_results = tuple(
            ParticipantAllocationResult(
                participant_id=participant.participant_id,
                participant_display_name=participant.participant_display_name,
                raw_contribution=allocation_input.utility_function.evaluate(
                    {participant.participant_id}
                ),
            )
            for participant in allocation_input.participant_resolution.participants
        )
        return AllocationResult(participant_results=participant_results)


def make_token(
    token_id: str,
    canonical_name: str,
    medical_domain: str,
    participant_id: str,
) -> MedicalFieldToken:
    return MedicalFieldToken(
        token_id=token_id,
        canonical_name=canonical_name,
        raw_field_name=canonical_name.replace("_", " "),
        medical_domain=medical_domain,
        participant_id=participant_id,
        sample_count=8,
    )


def test_generated_contribution_inputs_are_pipeline_compatible() -> None:
    weighted_tokens = weight_medical_tokens(
        (
            make_token(
                "token-1",
                "tumor_gene_mutation_status",
                "oncology",
                "participant-1",
            ),
            make_token(
                "token-2",
                "routine_blood_count",
                "general_clinical",
                "participant-2",
            ),
        )
    )
    allocation_input = weighted_tokens_to_contribution_input_batch(
        weighted_tokens,
        participant_display_names={
            "participant-1": "Participant One",
            "participant-2": "Participant Two",
        },
        metadata={"source": "token_weighting"},
        constraints={"minimum_feature_count": 1},
    )

    pipeline = AllocationPipeline(
        participant_resolver=PassThroughParticipantResolver(),
        utility_function_builder=ModelUtilityFunctionBuilder(),
        allocator=UtilityEchoAllocator(),
    )
    result = pipeline.run(allocation_input)

    assert isinstance(allocation_input, ContributionInputBatch)
    assert all(
        isinstance(participant_input, ParticipantContributionInput)
        for participant_input in allocation_input.participant_inputs
    )
    assert result.participant_results[0].participant_id == "participant-1"
    assert result.participant_results[0].raw_contribution == weighted_tokens[0].token_weight
    assert result.participant_results[1].participant_id == "participant-2"
    assert result.participant_results[1].raw_contribution == weighted_tokens[1].token_weight


def test_adapter_does_not_add_quality_weight_fields() -> None:
    participant_fields = {field.name for field in fields(ParticipantContributionInput)}
    batch_fields = {field.name for field in fields(ContributionInputBatch)}

    assert "quality_score" not in participant_fields
    assert "quality_weight" not in participant_fields
    assert "qualityweight" not in participant_fields
    assert "quality_score" not in batch_fields
    assert "quality_weight" not in batch_fields
    assert "qualityweight" not in batch_fields


def test_token_weighting_source_does_not_import_forbidden_modules() -> None:
    forbidden_roots = {
        "auth",
        "bert",
        "database",
        "deployment",
        "frontend",
        "llm",
        "mar",
        "openai",
        "pricing",
        "requests",
        "sklearn",
        "tensorflow",
        "torch",
        "transformers",
        "valuation",
    }

    for path in sorted((SRC_DIR / "token_weighting").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_roots = {alias.name.split(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_roots = {node.module.split(".")[0]}
            else:
                continue

            assert imported_roots.isdisjoint(forbidden_roots), path
