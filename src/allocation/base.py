from __future__ import annotations

from abc import ABC, abstractmethod


class AllocationInput(ABC):
    """Marker interface for allocator inputs."""


class AllocationOutput(ABC):
    """Marker interface for allocator outputs."""


class BaseAllocator(ABC):
    """Abstract contract for allocation backends."""

    @abstractmethod
    def allocate(self, allocation_input: AllocationInput) -> AllocationOutput:
        """Allocate value for the provided prepared allocation input."""
