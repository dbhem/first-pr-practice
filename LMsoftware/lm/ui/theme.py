"""Dark, TrackMan-inspired styling plus the reusable metric tile widget."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy, QVBoxLayout

# palette
BG = "#0b1220"
PANEL = "#141d33"
PANEL_HI = "#1b2748"
LINE = "#26324f"
TEXT = "#e8eef7"
MUTED = "#8a97b1"
ACCENT = "#ff7a1a"      # ball flight / primary accent
BLUE = "#39a0ff"        # draw / left
RED = "#ff5a5a"         # fade / right
GREEN = "#2fbf5f"       # fairway / good
FAIRWAY = "#16351f"

STYLESHEET = f"""
QWidget {{
    background-color: {BG};
    color: {TEXT};
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    font-size: 13px;
}}
QFrame#Tile {{
    background-color: {PANEL};
    border: 1px solid {LINE};
    border-radius: 10px;
}}
QFrame#Tile[accent="true"] {{
    background-color: {PANEL_HI};
    border: 1px solid {ACCENT};
}}
QLabel#TileTitle {{ color: {MUTED}; font-size: 11px; letter-spacing: 1px; }}
QLabel#TileValue {{ color: {TEXT}; font-size: 26px; font-weight: 700; }}
QLabel#TileUnit  {{ color: {MUTED}; font-size: 11px; }}
QToolBar, QMenuBar {{ background-color: {PANEL}; border: none; }}
QComboBox, QPushButton {{
    background-color: {PANEL_HI};
    border: 1px solid {LINE};
    border-radius: 6px;
    padding: 6px 12px;
    color: {TEXT};
}}
QPushButton#Primary {{
    background-color: {ACCENT};
    color: #10121a;
    font-weight: 700;
    border: none;
}}
QPushButton#Primary:hover {{ background-color: #ff9540; }}
QPushButton:hover {{ background-color: {LINE}; }}
QTabBar::tab {{
    background: {PANEL};
    color: {MUTED};
    padding: 8px 18px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}}
QTabBar::tab:selected {{ background: {PANEL_HI}; color: {TEXT}; }}
QTabWidget::pane {{ border: 1px solid {LINE}; border-radius: 8px; }}
"""


class Tile(QFrame):
    """A single metric box: small title, big value, small unit."""

    def __init__(self, title: str, unit: str = "", accent: bool = False):
        super().__init__()
        self.setObjectName("Tile")
        self.setProperty("accent", "true" if accent else "false")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(2)

        self._title = QLabel(title.upper())
        self._title.setObjectName("TileTitle")
        self._value = QLabel("--")
        self._value.setObjectName("TileValue")
        self._unit = QLabel(unit)
        self._unit.setObjectName("TileUnit")

        layout.addWidget(self._title)
        layout.addWidget(self._value)
        layout.addWidget(self._unit)

    def set_value(self, value: str) -> None:
        self._value.setText(value)

    def set_unit(self, unit: str) -> None:
        self._unit.setText(unit)


def title_font(size: int = 16, bold: bool = True) -> QFont:
    f = QFont("Segoe UI", size)
    f.setBold(bold)
    return f
