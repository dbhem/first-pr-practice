"""Read shots from a CSV file.

Garmin Golf can export a range/practice session to CSV.  Column names vary
between exports and firmware versions, so the reader matches headers loosely
(case-insensitive, punctuation-agnostic) against a set of known aliases.  Only
the five primary ball-flight fields are required; club-delivery columns are
filled in when present.

See ``samples/sample_shots.csv`` for the expected shape.
"""
from __future__ import annotations

import csv
import math
from typing import Iterator

from ..models import ShotData
from ..units import ms

# canonical field -> list of accepted header spellings (normalised)
ALIASES: dict[str, list[str]] = {
    "ball_speed": ["ballspeed", "ballspeedmph", "ballspeedms", "ballspd"],
    "launch_angle": ["launchangle", "vla", "verticallaunchangle", "launchv"],
    "launch_direction": ["launchdirection", "hla", "horizontallaunchangle",
                          "launchh", "azimuth", "launchdir"],
    "total_spin": ["totalspin", "spinrate", "spin", "totalspinrpm"],
    "spin_axis": ["spinaxis", "axis", "spinaxisdeg"],
    "back_spin": ["backspin", "backspinrpm"],
    "side_spin": ["sidespin", "sidespinrpm"],
    "club_speed": ["clubspeed", "clubheadspeed", "chs", "clubspd"],
    "attack_angle": ["attackangle", "angleofattack", "aoa", "attack"],
    "club_path": ["clubpath", "path"],
    "face_angle": ["faceangle", "facetotarget", "face"],
    "club": ["club", "clubname", "clubtype"],
}


def _norm(header: str) -> str:
    return "".join(ch for ch in header.lower() if ch.isalnum())


def _build_map(headers: list[str]) -> dict[str, str]:
    """Map canonical field -> actual header string in this file."""
    normalised = {_norm(h): h for h in headers}
    field_map: dict[str, str] = {}
    for field, spellings in ALIASES.items():
        for spelling in spellings:
            if spelling in normalised:
                field_map[field] = normalised[spelling]
                break
    return field_map


def _num(row: dict, header: str | None) -> float | None:
    if not header:
        return None
    raw = (row.get(header) or "").strip()
    if raw == "":
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def _ball_speed_ms(value: float, header: str) -> float:
    # assume mph unless the header explicitly says m/s
    return value if header.endswith("ms") else ms(value)


class CsvSource:
    """Replays shots from a CSV export."""

    name = "CSV"

    def __init__(self, path: str):
        self.path = path

    def read_all(self) -> list[ShotData]:
        with open(self.path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            headers = reader.fieldnames or []
            fmap = _build_map(headers)
            shots: list[ShotData] = []
            for row in reader:
                shot = self._row_to_shot(row, fmap)
                if shot is not None:
                    shots.append(shot)
            return shots

    def _row_to_shot(self, row: dict, fmap: dict[str, str]) -> ShotData | None:
        ball = _num(row, fmap.get("ball_speed"))
        la = _num(row, fmap.get("launch_angle"))
        ld = _num(row, fmap.get("launch_direction")) or 0.0
        spin = _num(row, fmap.get("total_spin"))
        axis = _num(row, fmap.get("spin_axis"))

        # derive total spin / axis from back+side spin if needed
        back = _num(row, fmap.get("back_spin"))
        side = _num(row, fmap.get("side_spin"))
        if spin is None and back is not None:
            side = side or 0.0
            spin = math.hypot(back, side)
            axis = math.degrees(math.atan2(side, back)) if spin else 0.0
        if axis is None:
            axis = 0.0

        if ball is None or la is None or spin is None:
            return None  # missing a required field -> skip row

        ball_header = fmap.get("ball_speed", "")
        return ShotData(
            ball_speed_ms=_ball_speed_ms(ball, ball_header),
            launch_angle_deg=la,
            launch_direction_deg=ld,
            total_spin_rpm=spin,
            spin_axis_deg=axis,
            club_speed_ms=(lambda v: ms(v) if v is not None else None)(
                _num(row, fmap.get("club_speed"))),
            attack_angle_deg=_num(row, fmap.get("attack_angle")),
            club_path_deg=_num(row, fmap.get("club_path")),
            face_angle_deg=_num(row, fmap.get("face_angle")),
            club=(row.get(fmap.get("club", ""), "") or "").strip(),
            source=self.name,
        )

    def shots(self) -> Iterator[ShotData]:
        yield from self.read_all()
