"""Data models shared across the app.

``ShotData`` holds the *measured* launch conditions that come out of the Garmin
R10 (or any other source).  ``ShotResult`` holds everything the physics engine
*derives* from those conditions: the flight path, carry, apex, and so on.

Coordinate convention used everywhere downstream:

    x -> downrange, toward the target (positive = further away)
    y -> vertical, up (positive = higher)
    z -> lateral, to the player's RIGHT (positive = right of target line)

Angle sign conventions match how a launch monitor reports them for a
right-handed golfer:

    launch_direction  +right / -left
    spin_axis         +right tilt (ball curves right) / -left (draw)
    club_path         +in-to-out (rightward) / -out-to-in
    face_angle        +open (right) / -closed (left)
    attack_angle      +up / -down
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class ShotData:
    """Measured launch conditions for a single shot."""

    # --- primary ball-flight measurements (the ones that drive the sim) ---
    ball_speed_ms: float          # metres / second
    launch_angle_deg: float       # vertical launch, degrees
    launch_direction_deg: float   # horizontal launch, degrees (+right)
    total_spin_rpm: float         # total spin magnitude, rpm
    spin_axis_deg: float          # spin-axis tilt, degrees (+right)

    # --- club delivery (measured or estimated by the R10) ---
    club_speed_ms: float | None = None
    attack_angle_deg: float | None = None
    club_path_deg: float | None = None
    face_angle_deg: float | None = None

    # --- bookkeeping ---
    club: str = ""                # e.g. "Driver", "7 Iron"
    source: str = ""              # where the reading came from

    @property
    def backspin_rpm(self) -> float:
        return self.total_spin_rpm * math.cos(math.radians(self.spin_axis_deg))

    @property
    def sidespin_rpm(self) -> float:
        # +right tilt -> positive sidespin -> ball curves right (RH slice)
        return self.total_spin_rpm * math.sin(math.radians(self.spin_axis_deg))

    @property
    def smash_factor(self) -> float | None:
        if not self.club_speed_ms:
            return None
        return self.ball_speed_ms / self.club_speed_ms

    @property
    def face_to_path_deg(self) -> float | None:
        if self.face_angle_deg is None or self.club_path_deg is None:
            return None
        return self.face_angle_deg - self.club_path_deg


@dataclass
class ShotResult:
    """Everything the physics engine derives from a :class:`ShotData`."""

    # flight path sampled over time, in metres, shape (N, 3): columns x, y, z
    trajectory: "list[tuple[float, float, float]]" = field(default_factory=list)
    times: "list[float]" = field(default_factory=list)   # seconds per sample

    carry_m: float = 0.0          # downrange distance at first ground contact
    total_m: float = 0.0          # carry + estimated roll
    apex_m: float = 0.0           # peak height
    flight_time_s: float = 0.0
    landing_angle_deg: float = 0.0
    offline_m: float = 0.0        # lateral offset at landing (+right)
    ball_speed_ms: float = 0.0    # copied through for convenience

    @property
    def curve_m(self) -> float:
        """Total sideways curvature of the flight (max deviation)."""
        if not self.trajectory:
            return 0.0
        return max((p[2] for p in self.trajectory), key=abs)
