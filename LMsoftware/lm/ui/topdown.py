"""Top-down shot-shape view: the flight seen from directly above.

Shows how far right/left the ball curves against the target line, in yards.
Great for reading draw/fade shape at a glance.
"""
from __future__ import annotations

import numpy as np
from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QColor, QPainter, QPen, QFont
from PySide6.QtWidgets import QWidget

from ..models import ShotResult
from ..units import yards
from . import theme


class TopDownView(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(220, 260)
        self._result: ShotResult | None = None

    def set_result(self, result: ShotResult) -> None:
        self._result = result
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(theme.PANEL))
        w, h = self.width(), self.height()
        cx = w / 2
        margin_top, margin_bottom = 18, 24

        # target line up the centre
        p.setPen(QPen(QColor(theme.MUTED), 1, Qt.DashLine))
        p.drawLine(QPointF(cx, h - margin_bottom), QPointF(cx, margin_top))

        if self._result is None or not self._result.trajectory:
            p.end()
            return

        traj = np.asarray(self._result.trajectory)
        downrange = traj[:, 0]
        lateral = traj[:, 2]  # +right (metres)

        max_down = max(downrange.max(), 1.0)
        max_side = max(np.abs(lateral).max(), 5.0 * (1.0 / 1.09361))
        half_w = (w / 2) - 16

        def sx(side_m):
            return cx + (side_m / max_side) * half_w
        def sy(down_m):
            span = h - margin_top - margin_bottom
            return (h - margin_bottom) - (down_m / max_down) * span

        # flight path
        pen = QPen(QColor(theme.ACCENT), 2.5)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        pts = [QPointF(sx(s), sy(d)) for d, s in zip(downrange, lateral)]
        for a, b in zip(pts, pts[1:]):
            p.drawLine(a, b)

        # landing dot
        p.setBrush(QColor(theme.TEXT))
        p.setPen(Qt.NoPen)
        p.drawEllipse(pts[-1], 4, 4)

        # readout
        p.setFont(QFont("Segoe UI", 9))
        p.setPen(QColor(theme.MUTED))
        side_yd = yards(self._result.offline_m)
        shape = "straight"
        if side_yd > 3:
            shape = "fade / right"
        elif side_yd < -3:
            shape = "draw / left"
        p.drawText(QPointF(12, h - 6), f"Side {side_yd:+.1f} yd  ({shape})")
        p.end()
