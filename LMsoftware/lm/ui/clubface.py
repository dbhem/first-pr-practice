"""Club-delivery diagram: an overhead view of path, face and attack angle.

Mirrors TrackMan's "club" picture — the target line running away from the
player, the club path as an arrow rotated by its angle, and the face angle as a
short line across the impact point.  Positive angles are to the right.
"""
from __future__ import annotations

import math

from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QColor, QPainter, QPen, QFont, QPolygonF
from PySide6.QtWidgets import QWidget

from ..models import ShotData
from . import theme


class ClubDeliveryView(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(260, 260)
        self._shot: ShotData | None = None

    def set_shot(self, shot: ShotData) -> None:
        self._shot = shot
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w / 2, h * 0.62          # impact point, low-centre
        p.fillRect(self.rect(), QColor(theme.PANEL))

        length = min(w, h) * 0.42

        # target line (straight ahead / up the screen)
        pen = QPen(QColor(theme.MUTED), 1, Qt.DashLine)
        p.setPen(pen)
        p.drawLine(QPointF(cx, cy), QPointF(cx, cy - length))
        p.setFont(QFont("Segoe UI", 8))
        p.setPen(QColor(theme.MUTED))
        p.drawText(QPointF(cx + 6, cy - length + 4), "TARGET")

        if self._shot is None:
            p.end()
            return

        path = self._shot.club_path_deg or 0.0
        face = self._shot.face_angle_deg or 0.0

        # club path arrow (rotated from vertical by the path angle, +right)
        self._draw_arrow(p, cx, cy, length, path, QColor(theme.ACCENT), 3)
        # face angle: a short line across impact, rotated by face angle
        self._draw_face(p, cx, cy, length * 0.5, face)

        # impact dot
        p.setBrush(QColor(theme.TEXT))
        p.setPen(Qt.NoPen)
        p.drawEllipse(QPointF(cx, cy), 4, 4)

        self._draw_readout(p, w, h, path, face)
        p.end()

    def _draw_arrow(self, p, cx, cy, length, angle_deg, color, width) -> None:
        a = math.radians(angle_deg)
        ex = cx + length * math.sin(a)
        ey = cy - length * math.cos(a)
        pen = QPen(color, width)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.drawLine(QPointF(cx, cy), QPointF(ex, ey))
        # arrow head
        head = 10
        left = a + math.radians(150)
        right = a - math.radians(150)
        pts = QPolygonF([
            QPointF(ex, ey),
            QPointF(ex + head * math.sin(left), ey - head * math.cos(left)),
            QPointF(ex + head * math.sin(right), ey - head * math.cos(right)),
        ])
        p.setBrush(color)
        p.setPen(Qt.NoPen)
        p.drawPolygon(pts)

    def _draw_face(self, p, cx, cy, half, face_deg) -> None:
        # face line is perpendicular to the face normal; rotate by face angle
        a = math.radians(face_deg)
        # normal points up-ish; face line is across it
        nx, ny = math.sin(a), -math.cos(a)
        px, py = -ny, nx  # perpendicular
        color = QColor(theme.RED if face_deg > 0 else theme.BLUE)
        pen = QPen(color, 4)
        pen.setCapStyle(Qt.FlatCap)
        p.setPen(pen)
        p.drawLine(QPointF(cx - px * half, cy - py * half),
                   QPointF(cx + px * half, cy + py * half))

    def _draw_readout(self, p, w, h, path, face) -> None:
        f2p = face - path
        p.setFont(QFont("Segoe UI", 9))
        lines = [
            (theme.ACCENT, f"Club Path   {path:+.1f}°"),
            (theme.RED if face > 0 else theme.BLUE, f"Face Angle  {face:+.1f}°"),
            (theme.TEXT, f"Face to Path {f2p:+.1f}°"),
        ]
        y = h - 54
        for color, text in lines:
            p.setPen(QColor(color))
            p.drawText(QPointF(14, y), text)
            y += 18
