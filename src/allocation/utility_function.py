from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Collection, Sequence

from allocation.contribution_inputs import ContributionInputBatch
from allocation.participant_resolver import AllocationParticipant


class CoalitionUtilityFunction(ABC):
    """Interface for the coalition utility function v(S)."""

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
