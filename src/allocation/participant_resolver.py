from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from allocation.contribution_inputs import ParticipantContributionInput


@dataclass(slots=True)
class AllocationParticipant:
    participant_id: str = ""
    participant_display_name: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ParticipantResolutionRequest:
    contribution_inputs: tuple[ParticipantContributionInput, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ParticipantResolutionResult:
    participants: tuple[AllocationParticipant, ...] = ()
    diagnostics: dict[str, Any] = field(default_factory=dict)


class BaseParticipantResolver(ABC):
    """Abstract participant resolution contract for allocation."""

    @abstractmethod
    def resolve(
        self,
        request: ParticipantResolutionRequest,
    ) -> ParticipantResolutionResult:
        """Resolve the participants to be used during allocation."""


class ParticipantInputResolver(BaseParticipantResolver):
    """Resolve allocation participants directly from prepared contribution inputs."""

    def resolve(
        self,
        request: ParticipantResolutionRequest,
    ) -> ParticipantResolutionResult:
        participants = tuple(
            AllocationParticipant(
                participant_id=participant_input.participant_id,
                participant_display_name=participant_input.participant_display_name,
            )
            for participant_input in request.contribution_inputs
        )
        _validate_participant_ids(tuple(participant.participant_id for participant in participants))
        return ParticipantResolutionResult(participants=participants)


def _validate_participant_ids(participant_ids: tuple[str, ...]) -> None:
    if any(not participant_id.strip() for participant_id in participant_ids):
        raise ValueError("participant_id is required.")
    if len(set(participant_ids)) != len(participant_ids):
        raise ValueError("participant_id values must be unique.")
