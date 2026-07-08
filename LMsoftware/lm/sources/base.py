"""Shot source abstraction.

A *source* is anything that produces :class:`~lm.models.ShotData` readings: the
built-in simulator, a CSV file exported from Garmin Golf, or a live network feed
from the R10.  The GUI only ever talks to this interface, so new hardware can be
added without touching the rest of the app.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterator

from ..models import ShotData


class ShotSource(ABC):
    """Produces shots as they become available."""

    name: str = "source"

    @abstractmethod
    def shots(self) -> Iterator[ShotData]:
        """Yield shots.  May block between shots for a live source."""
        raise NotImplementedError

    def close(self) -> None:  # optional cleanup for live sources
        pass

    def __enter__(self) -> "ShotSource":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
