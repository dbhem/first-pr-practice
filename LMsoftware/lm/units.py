"""Unit conversion helpers.

Internally the physics engine works entirely in SI units (metres, seconds,
metres/second, radians/second).  Launch monitors and golfers, however, think in
mph, yards, degrees and rpm, so all conversion happens at the edges through the
helpers below.
"""
from __future__ import annotations

MPH_PER_MS = 2.2369362920544
MS_PER_MPH = 1.0 / MPH_PER_MS

YARDS_PER_M = 1.0936132983377
M_PER_YARD = 1.0 / YARDS_PER_M

FEET_PER_M = 3.280839895
M_PER_FOOT = 1.0 / FEET_PER_M

RPM_PER_RADS = 60.0 / (2.0 * 3.141592653589793)
RADS_PER_RPM = 1.0 / RPM_PER_RADS


def mph(ms: float) -> float:
    """metres/second -> miles/hour."""
    return ms * MPH_PER_MS


def ms(mph_value: float) -> float:
    """miles/hour -> metres/second."""
    return mph_value * MS_PER_MPH


def yards(metres: float) -> float:
    return metres * YARDS_PER_M


def metres_from_yards(yd: float) -> float:
    return yd * M_PER_YARD


def feet(metres: float) -> float:
    return metres * FEET_PER_M


def rpm(rads: float) -> float:
    return rads * RPM_PER_RADS


def rads(rpm_value: float) -> float:
    return rpm_value * RADS_PER_RPM
