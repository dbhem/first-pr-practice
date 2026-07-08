"""3-D ball-flight view built on pyqtgraph's OpenGL widget.

Draws a green range, downrange distance markers, the flight path as a coloured
line, and an animated ball that flies the trajectory.  Internally the physics
frame is (x downrange, y up, z right); OpenGL wants z-up, so points are mapped
to GL as (x, z, y).
"""
from __future__ import annotations

import numpy as np
import pyqtgraph.opengl as gl
from PySide6.QtGui import QColor

from ..models import ShotResult
from ..units import YARDS_PER_M, yards
from . import theme

M_PER_YARD = 1.0 / YARDS_PER_M


def _to_gl(points_m: np.ndarray) -> np.ndarray:
    """Map physics (x,y,z)=(down,up,right) metres to GL (x,y,z)=(down,right,up)."""
    out = np.empty_like(points_m)
    out[:, 0] = points_m[:, 0]
    out[:, 1] = points_m[:, 2]
    out[:, 2] = points_m[:, 1]
    return out


class Trajectory3D(gl.GLViewWidget):
    def __init__(self):
        super().__init__()
        self.setCameraPosition(distance=180, elevation=18, azimuth=-90)
        self.setBackgroundColor(QColor(theme.BG))

        self._traj_m: np.ndarray | None = None
        self._path_item: gl.GLLinePlotItem | None = None
        self._ball_item: gl.GLScatterPlotItem | None = None
        self._shadow_item: gl.GLScatterPlotItem | None = None

        self._build_range()

    # --- static scenery ---
    def _build_range(self) -> None:
        # fairway plane
        plane = gl.GLGridItem()
        plane.setColor((60, 90, 70, 120))
        plane.setSize(300, 120)          # metres: ~330yd long, 130yd wide
        plane.setSpacing(M_PER_YARD * 10, M_PER_YARD * 10)
        plane.translate(150, 0, 0)       # start at the tee, extend downrange
        self.addItem(plane)

        # centre target line
        line = gl.GLLinePlotItem(
            pos=np.array([[0, 0, 0.05], [300, 0, 0.05]]),
            color=(1, 1, 1, 0.35), width=1.5, antialias=True)
        self.addItem(line)

        # distance markers every 50 yards
        for yd in range(50, 301, 50):
            x = yd * M_PER_YARD
            tick = gl.GLLinePlotItem(
                pos=np.array([[x, -8, 0.05], [x, 8, 0.05]]),
                color=(1, 1, 1, 0.25), width=1.0)
            self.addItem(tick)
            try:
                label = gl.GLTextItem(pos=(x, 9, 0.1), text=f"{yd}",
                                      color=(200, 210, 230, 200))
                self.addItem(label)
            except Exception:
                pass  # older pyqtgraph without GLTextItem

    # --- dynamic shot ---
    def show_shot(self, result: ShotResult) -> np.ndarray:
        traj = np.asarray(result.trajectory, dtype=float)
        self._traj_m = traj
        gl_pts = _to_gl(traj)

        colors = self._path_colors(traj)
        if self._path_item is None:
            self._path_item = gl.GLLinePlotItem(pos=gl_pts, color=colors,
                                                width=3.0, antialias=True)
            self.addItem(self._path_item)
        else:
            self._path_item.setData(pos=gl_pts, color=colors)

        if self._ball_item is None:
            self._ball_item = gl.GLScatterPlotItem(
                pos=gl_pts[:1], size=10,
                color=(1.0, 1.0, 1.0, 1.0), pxMode=True)
            self.addItem(self._ball_item)
            self._shadow_item = gl.GLScatterPlotItem(
                pos=np.array([[0, 0, 0.02]]), size=7,
                color=(0, 0, 0, 0.5), pxMode=True)
            self.addItem(self._shadow_item)

        # frame the camera on the shot
        carry = max(result.carry_m, 30.0)
        self.setCameraPosition(pos=None, distance=carry * 0.75)
        self.opts["center"].setX(carry * 0.5)
        self.set_ball_index(0)
        return gl_pts

    def _path_colors(self, traj: np.ndarray) -> np.ndarray:
        """Colour the trail orange, tinting toward the side it curves."""
        n = len(traj)
        base = np.array(QColor(theme.ACCENT).getRgbF())
        colors = np.tile(base, (n, 1))
        colors[:, 3] = np.linspace(0.5, 1.0, n)  # fade in along the flight
        return colors

    def set_ball_index(self, i: int) -> None:
        if self._traj_m is None or self._ball_item is None:
            return
        i = max(0, min(i, len(self._traj_m) - 1))
        p = self._traj_m[i]
        self._ball_item.setData(pos=np.array([[p[0], p[2], p[1]]]))
        if self._shadow_item is not None:
            self._shadow_item.setData(pos=np.array([[p[0], p[2], 0.02]]))

    def frame_count(self) -> int:
        return 0 if self._traj_m is None else len(self._traj_m)
