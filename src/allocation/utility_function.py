from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Collection, Sequence
from dataclasses import dataclass, field

from .contribution_inputs import ContributionInputBatch
from .participant_resolver import AllocationParticipant


class CoalitionUtilityFunction(ABC):
    """Interface for the coalition utility function v(S)."""

    @property
    def is_additive(self) -> bool:
        """Declare v(S) = v(empty) + sum of singleton gains, so Shapley values need no enumeration."""
        return False

    @abstractmethod
    def evaluate(self, participant_ids: Collection[str]) -> float:
        """
        Return the utility value for a coalition of participant identifiers.

        TODO: The final v(S) formula will combine model utility, marginal
        contribution, and optional participant-level constraints.
        """


class UtilityFunctionBuilder(ABC):
    """Build a coalition utility function from prepared allocation inputs."""

    @abstractmethod
    def build(
        self,
        allocation_input: ContributionInputBatch,
        participants: Sequence[AllocationParticipant],
    ) -> CoalitionUtilityFunction:
        """
        Build the utility function used by the allocation engine.

        TODO: The builder will later compose model utility, marginal
        contribution, and participant-level constraints if needed.
        """


@dataclass(frozen=True, slots=True)
class AdditiveModelUtilityFunction(CoalitionUtilityFunction):
    """Coalition utility backed only by prepared participant utility scores."""

    utility_by_participant: dict[str, float] = field(default_factory=dict)

    @property
    def is_additive(self) -> bool:
        return True

    def evaluate(self, participant_ids: Collection[str]) -> float:
        return sum(
            self.utility_by_participant.get(participant_id, 0.0)
            for participant_id in participant_ids
        )


class ModelUtilityFunctionBuilder(UtilityFunctionBuilder):
    """Build an additive utility function from model_utility_score inputs."""

    def build(
        self,
        allocation_input: ContributionInputBatch,
        participants: Sequence[AllocationParticipant],
    ) -> CoalitionUtilityFunction:
        utility_by_input = _utility_by_input(allocation_input)
        return AdditiveModelUtilityFunction(
            {
                participant.participant_id: utility_by_input.get(
                    participant.participant_id,
                    0.0,
                )
                for participant in participants
            }
        )


def _utility_by_input(allocation_input: ContributionInputBatch) -> dict[str, float]:
    utility_by_participant: dict[str, float] = {}

    for participant_input in allocation_input.participant_inputs:
        participant_id = participant_input.participant_id
        if not participant_id.strip():
            raise ValueError("participant_id is required.")
        if participant_id in utility_by_participant:
            raise ValueError("participant_id values must be unique.")

        model_utility_score = participant_input.model_utility_score
        if model_utility_score is None:
            utility_by_participant[participant_id] = 0.0
        elif model_utility_score < 0:
            raise ValueError("model_utility_score must be non-negative.")
        else:
            utility_by_participant[participant_id] = model_utility_score

    return utility_by_participant
