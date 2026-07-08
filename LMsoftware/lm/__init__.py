"""LMsoftware - a TrackMan-style shot visualiser for the Garmin R10.

Public surface: the data models, the physics engine, and the shot sources.  The
GUI lives under :mod:`lm.ui` and is imported lazily so the core can be used and
tested without a display or Qt installed.
"""
from .models import ShotData, ShotResult
from .physics import simulate, Environment

__all__ = ["ShotData", "ShotResult", "simulate", "Environment"]
__version__ = "0.1.0"
