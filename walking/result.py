"""Data returned by the walking module after one complete beat."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Crossing:
    """One door crossing inside a single beat.

    ``carried_distance`` is the part of the beat length left after reaching
    the exit. It starts being walked from the destination room's landing.
    It is zero when the beat ends exactly on the exit.
    """

    source_room: str
    exit_position: int
    destination_room: str
    landing_position: int
    distance_to_exit: int
    carried_distance: int


@dataclass(frozen=True, slots=True)
class WalkResult:
    """The person's settled room and coordinate after the whole beat."""

    room: str
    position: int
    requested_step: int
    crossings: tuple[Crossing, ...] = ()

    @property
    def crossing_count(self) -> int:
        return len(self.crossings)
