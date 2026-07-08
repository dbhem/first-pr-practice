"""A simulated shot source.

Generates realistic launch conditions for a chosen club so the whole app — GUI,
physics, dashboard — can be exercised with zero hardware.  Numbers are drawn
around published launch-monitor averages with a little shot-to-shot scatter.
"""
from __future__ import annotations

import random
from typing import Iterator

from ..models import ShotData
from ..units import ms

# club -> (ball_mph, launch_deg, launch_dir_deg, total_spin_rpm, spin_axis_deg,
#          club_mph, attack_deg, path_deg, face_deg)
CLUB_PROFILES: dict[str, tuple] = {
    "Driver":  (167, 12.6, 0.0, 2686, -1.0, 113, 1.0, 0.5, 0.6),
    "3 Wood":  (158, 12.5, 0.0, 3400, -1.0, 107, -1.5, 0.0, 0.4),
    "5 Iron":  (132, 12.5, 0.0, 5400, 0.5, 94, -2.5, -0.5, 0.3),
    "6 Iron":  (127, 14.0, 0.0, 6231, 0.6, 92, -3.0, -0.8, 0.2),
    "7 Iron":  (120, 16.3, 0.0, 7097, 0.8, 87, -3.5, -1.0, 0.2),
    "8 Iron":  (115, 18.1, 0.0, 7998, 1.0, 83, -3.8, -1.2, 0.1),
    "9 Iron":  (109, 20.4, 0.0, 8647, 1.2, 78, -4.1, -1.4, 0.1),
    "PW":      (102, 24.2, 0.0, 9304, 1.5, 73, -4.3, -1.6, 0.0),
}

DEFAULT_CLUB = "7 Iron"


class SimulatorSource:
    """Emits random-but-realistic shots on demand."""

    name = "Simulator"

    def __init__(self, club: str = DEFAULT_CLUB, seed: int | None = None,
                 dispersion: float = 1.0):
        self.club = club if club in CLUB_PROFILES else DEFAULT_CLUB
        self.dispersion = dispersion
        self._rng = random.Random(seed)

    def set_club(self, club: str) -> None:
        if club in CLUB_PROFILES:
            self.club = club

    def next_shot(self, club: str | None = None) -> ShotData:
        """Generate a single shot for the given (or current) club."""
        club = club or self.club
        base = CLUB_PROFILES.get(club, CLUB_PROFILES[DEFAULT_CLUB])
        (ball, la, ld, spin, axis, cs, aoa, path, face) = base
        d = self.dispersion
        g = self._rng.gauss
        return ShotData(
            ball_speed_ms=ms(max(20.0, g(ball, 2.0 * d))),
            launch_angle_deg=g(la, 0.8 * d),
            launch_direction_deg=g(ld, 1.2 * d),
            total_spin_rpm=max(500.0, g(spin, spin * 0.05 * d)),
            spin_axis_deg=g(axis, 3.0 * d),
            club_speed_ms=ms(g(cs, 1.5 * d)),
            attack_angle_deg=g(aoa, 1.0 * d),
            club_path_deg=g(path, 1.5 * d),
            face_angle_deg=g(face, 1.5 * d),
            club=club,
            source=self.name,
        )

    def shots(self) -> Iterator[ShotData]:
        while True:
            yield self.next_shot()
