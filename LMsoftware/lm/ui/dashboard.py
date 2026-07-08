"""The row of metric tiles along the bottom, TrackMan-style."""
from __future__ import annotations

from PySide6.QtWidgets import QGridLayout, QWidget

from ..models import ShotData, ShotResult
from .. import units
from .theme import Tile

# (key, title, unit, accent)
TILES = [
    ("ball_speed", "Ball Speed", "mph", True),
    ("club_speed", "Club Speed", "mph", False),
    ("smash", "Smash", "", False),
    ("launch_v", "Launch", "deg", False),
    ("launch_h", "Launch Dir", "deg", False),
    ("spin", "Spin", "rpm", False),
    ("spin_axis", "Spin Axis", "deg", False),
    ("apex", "Apex", "ft", False),
    ("carry", "Carry", "yds", True),
    ("total", "Total", "yds", False),
    ("side", "Side", "yds", False),
    ("descent", "Descent", "deg", False),
]


class Dashboard(QWidget):
    def __init__(self):
        super().__init__()
        grid = QGridLayout(self)
        grid.setContentsMargins(6, 6, 6, 6)
        grid.setSpacing(8)
        self._tiles: dict[str, Tile] = {}
        cols = 6
        for i, (key, title, unit, accent) in enumerate(TILES):
            tile = Tile(title, unit, accent)
            self._tiles[key] = tile
            grid.addWidget(tile, i // cols, i % cols)

    def update_metrics(self, shot: ShotData, result: ShotResult) -> None:
        t = self._tiles

        def side_str(deg: float) -> str:
            side = "R" if deg > 0 else ("L" if deg < 0 else "")
            return f"{abs(deg):.1f}{side}"

        t["ball_speed"].set_value(f"{units.mph(shot.ball_speed_ms):.1f}")
        t["club_speed"].set_value(
            f"{units.mph(shot.club_speed_ms):.1f}" if shot.club_speed_ms else "--")
        t["smash"].set_value(f"{shot.smash_factor:.2f}" if shot.smash_factor else "--")
        t["launch_v"].set_value(f"{shot.launch_angle_deg:.1f}")
        t["launch_h"].set_value(side_str(shot.launch_direction_deg))
        t["spin"].set_value(f"{shot.total_spin_rpm:.0f}")
        t["spin_axis"].set_value(side_str(shot.spin_axis_deg))
        t["apex"].set_value(f"{units.feet(result.apex_m):.0f}")
        t["carry"].set_value(f"{units.yards(result.carry_m):.1f}")
        t["total"].set_value(f"{units.yards(result.total_m):.1f}")
        t["side"].set_value(side_str_yards(units.yards(result.offline_m)))
        t["descent"].set_value(f"{result.landing_angle_deg:.1f}")


def side_str_yards(yd: float) -> str:
    side = "R" if yd > 0 else ("L" if yd < 0 else "")
    return f"{abs(yd):.1f}{side}"
