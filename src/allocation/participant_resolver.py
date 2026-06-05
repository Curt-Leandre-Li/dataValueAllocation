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
