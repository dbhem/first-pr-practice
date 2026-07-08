"""Golf ball flight simulation.

Given the *measured* launch conditions from a launch monitor (ball speed,
launch angle, launch direction, total spin and spin-axis tilt) this integrates
the full 3-D trajectory using a standard aerodynamic model:

    m dv/dt = F_gravity + F_drag + F_magnus

with

    F_drag   = -0.5 * rho * A * Cd * |v| * v            (opposes motion)
    F_magnus =  0.5 * rho * A * Cl * |v|^2 * (w x v)^    (lift from spin)

The drag and lift coefficients depend on the dimensionless *spin ratio*
S = |w| * R / |v|.  The coefficient fits and the small tuning constants were
calibrated (see ``tests/test_physics.py`` and ``tools/calibrate.py``) so that
Driver / 7-iron / wedge carries land on published TrackMan averages.

We reference the openflight project (github.com/jewbetcha/openflight) for the
overall "carry from ball speed, launch angle and spin" approach, but implement
an explicit RK4 trajectory rather than a lookup so the whole flight path — not
just the carry number — is available to draw.

Coordinate frame (see ``models`` for the full convention):
    x downrange, y up, z to the player's right.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .models import ShotData, ShotResult

# --- physical constants -------------------------------------------------------
GRAVITY = 9.80665                 # m/s^2
BALL_MASS = 0.04593               # kg  (1.62 oz, R&A/USGA max)
BALL_RADIUS = 0.021335            # m   (42.67 mm diameter)
BALL_AREA = math.pi * BALL_RADIUS ** 2
RHO_SEA_LEVEL = 1.225             # kg/m^3 at 15 C, sea level

SPIN_DECAY_TAU = 25.0             # s, e-folding time of spin magnitude


@dataclass
class Environment:
    """Air / course conditions that scale the aerodynamic forces."""

    air_density: float = RHO_SEA_LEVEL
    wind: tuple[float, float, float] = (0.0, 0.0, 0.0)  # m/s in (x, y, z)

    @classmethod
    def from_altitude(cls, altitude_m: float = 0.0, temperature_c: float = 15.0,
                      wind: tuple[float, float, float] = (0.0, 0.0, 0.0)) -> "Environment":
        """Approximate air density from altitude and temperature (ISA-ish)."""
        # barometric formula for pressure, then ideal gas for density
        t_kelvin = temperature_c + 273.15
        pressure = 101325.0 * (1.0 - 2.25577e-5 * altitude_m) ** 5.25588
        density = pressure / (287.05 * t_kelvin)
        return cls(air_density=density, wind=wind)


def _drag_coefficient(spin_ratio: float) -> float:
    """Drag coefficient as a function of spin ratio S = wR/v.

    Constants calibrated against TrackMan carry averages (Driver / 6i / 7i /
    PW) to ~1.7 yd RMSE; see ``tools/sweep.py``.
    """
    return 0.21 + 0.26 * min(spin_ratio, 0.5)


def _lift_coefficient(spin_ratio: float) -> float:
    """Lift (Magnus) coefficient as a function of spin ratio S = wR/v.

    Saturating fit: near-linear for the low spin ratios seen in golf, rolling
    off so it never runs away at very high spin / low speed near apex.
    """
    return min(0.25, 1.50 * spin_ratio)


def _spin_vector(shot: ShotData) -> np.ndarray:
    """Build the spin angular-velocity vector (rad/s) in world axes.

    The spin axis is the pure-backspin axis (horizontal, perpendicular to the
    launch velocity) tilted about the velocity vector by the spin-axis angle.
    """
    la = math.radians(shot.launch_angle_deg)
    ld = math.radians(shot.launch_direction_deg)

    # launch velocity direction (unit)
    v_hat = np.array([
        math.cos(la) * math.cos(ld),   # x downrange
        math.sin(la),                  # y up
        math.cos(la) * math.sin(ld),   # z right
    ])
    v_hat /= np.linalg.norm(v_hat)

    world_up = np.array([0.0, 1.0, 0.0])
    # horizontal axis perpendicular to velocity -> pure backspin axis
    side = np.cross(v_hat, world_up)
    side /= np.linalg.norm(side)

    # tilt the backspin axis about the velocity vector by the spin-axis angle
    theta = math.radians(shot.spin_axis_deg)
    axis = side * math.cos(theta) + np.cross(v_hat, side) * math.sin(theta)

    omega_mag = shot.total_spin_rpm * 2.0 * math.pi / 60.0   # rad/s
    return axis * omega_mag


def simulate(shot: ShotData, env: Environment | None = None,
             dt: float = 0.002, max_time: float = 15.0) -> ShotResult:
    """Integrate the flight of one shot and return a :class:`ShotResult`."""
    env = env or Environment()
    rho = env.air_density
    wind = np.asarray(env.wind, dtype=float)

    la = math.radians(shot.launch_angle_deg)
    ld = math.radians(shot.launch_direction_deg)
    speed = shot.ball_speed_ms

    v = np.array([
        speed * math.cos(la) * math.cos(ld),
        speed * math.sin(la),
        speed * math.cos(la) * math.sin(ld),
    ])
    pos = np.array([0.0, 0.0, 0.0])
    omega0 = _spin_vector(shot)

    k_aero = 0.5 * rho * BALL_AREA / BALL_MASS   # force/(coeff*speed^2)/mass

    def accel(p: np.ndarray, vel: np.ndarray, t: float) -> np.ndarray:
        vair = vel - wind
        speed_air = np.linalg.norm(vair)
        if speed_air < 1e-6:
            return np.array([0.0, -GRAVITY, 0.0])
        omega = omega0 * math.exp(-t / SPIN_DECAY_TAU)
        spin_ratio = np.linalg.norm(omega) * BALL_RADIUS / speed_air
        cd = _drag_coefficient(spin_ratio)
        cl = _lift_coefficient(spin_ratio)

        drag = -k_aero * cd * speed_air * vair
        cross = np.cross(omega, vair)
        cross_norm = np.linalg.norm(cross)
        if cross_norm > 1e-9:
            magnus = k_aero * cl * (speed_air ** 2) * (cross / cross_norm)
        else:
            magnus = np.zeros(3)
        gravity = np.array([0.0, -GRAVITY, 0.0])
        return gravity + drag + magnus

    traj: list[tuple[float, float, float]] = [tuple(pos)]
    times: list[float] = [0.0]
    apex = 0.0
    t = 0.0
    prev_pos = pos.copy()
    prev_v = v.copy()

    while t < max_time:
        # classic RK4 step
        k1v = accel(pos, v, t)
        k1x = v
        k2v = accel(pos + 0.5 * dt * k1x, v + 0.5 * dt * k1v, t + 0.5 * dt)
        k2x = v + 0.5 * dt * k1v
        k3v = accel(pos + 0.5 * dt * k2x, v + 0.5 * dt * k2v, t + 0.5 * dt)
        k3x = v + 0.5 * dt * k2v
        k4v = accel(pos + dt * k3x, v + dt * k3v, t + dt)
        k4x = v + dt * k3v

        prev_pos = pos.copy()
        prev_v = v.copy()
        pos = pos + (dt / 6.0) * (k1x + 2 * k2x + 2 * k3x + k4x)
        v = v + (dt / 6.0) * (k1v + 2 * k2v + 2 * k3v + k4v)
        t += dt

        apex = max(apex, pos[1])
        traj.append(tuple(pos))
        times.append(t)

        if pos[1] <= 0.0 and prev_pos[1] > 0.0:
            # interpolate the exact ground-contact point
            frac = prev_pos[1] / (prev_pos[1] - pos[1])
            land = prev_pos + frac * (pos - prev_pos)
            land_v = prev_v + frac * (v - prev_v)
            traj[-1] = tuple(land)
            times[-1] = t - dt + frac * dt
            v = land_v
            pos = land
            break

    horiz_speed = math.hypot(v[0], v[2])
    landing_angle = math.degrees(math.atan2(-v[1], horiz_speed)) if horiz_speed else 90.0

    result = ShotResult(
        trajectory=traj,
        times=times,
        carry_m=float(pos[0]),
        apex_m=float(apex),
        flight_time_s=float(times[-1]),
        landing_angle_deg=float(landing_angle),
        offline_m=float(pos[2]),
        ball_speed_ms=speed,
    )
    result.total_m = result.carry_m + _estimate_roll(result)
    return result


def _estimate_roll(result: ShotResult) -> float:
    """Rough fairway roll estimate from landing angle (secondary metric)."""
    # steeper landings roll less; ~clamp between 0 and ~30% of carry
    la = max(0.0, min(result.landing_angle_deg, 60.0))
    roll_fraction = max(0.0, 0.28 * (1.0 - la / 55.0))
    return result.carry_m * roll_fraction
