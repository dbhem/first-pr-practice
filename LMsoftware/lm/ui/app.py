"""Main application window.

Layout, top to bottom:
  * toolbar    - source (Simulator / CSV / R10 live), club, Hit / Load buttons
  * tabs       - "Ball Flight" (3-D view + top-down shape) and "Club Delivery"
  * dashboard  - the metric tiles

New shots arrive from the selected source, are run through the physics engine,
animated in the 3-D view, and their numbers pushed to the tiles.
"""
from __future__ import annotations

import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QHBoxLayout, QLabel, QMainWindow, QPushButton,
    QSplitter, QTabWidget, QVBoxLayout, QWidget,
)

from ..models import ShotData, ShotResult
from ..physics import Environment, simulate
from ..sources import CLUB_PROFILES, CsvSource, OpenConnectSource, SimulatorSource
from . import theme
from .clubface import ClubDeliveryView
from .dashboard import Dashboard
from .topdown import TopDownView
from .trajectory3d import Trajectory3D


class MainWindow(QMainWindow):
    def __init__(self, env: Environment | None = None):
        super().__init__()
        self.setWindowTitle("LMsoftware — R10 Shot Visualiser")
        self.resize(1280, 820)
        self.env = env or Environment()

        self._sim = SimulatorSource("Driver")
        self._live: OpenConnectSource | None = None
        self._csv_shots: list[ShotData] = []
        self._csv_index = 0

        self._build_ui()

        # animation timer for flying the ball down the trajectory
        self._anim = QTimer(self)
        self._anim.timeout.connect(self._advance_ball)
        self._anim_index = 0
        self._anim_frames = 0

        # polling timer for the live source
        self._poll = QTimer(self)
        self._poll.timeout.connect(self._poll_live)

    # --- construction ---
    def _build_ui(self) -> None:
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        root.addLayout(self._build_toolbar())

        tabs = QTabWidget()
        # Ball flight tab: 3D view + top-down shape side by side
        self.view3d = Trajectory3D()
        self.topdown = TopDownView()
        flight = QSplitter(Qt.Horizontal)
        flight.addWidget(self.view3d)
        tdwrap = QWidget()
        tdl = QVBoxLayout(tdwrap)
        tdl.setContentsMargins(0, 0, 0, 0)
        tdl.addWidget(QLabel("Shot Shape (top-down)"))
        tdl.addWidget(self.topdown)
        flight.addWidget(tdwrap)
        flight.setSizes([900, 320])
        tabs.addTab(flight, "Ball Flight")

        # Club tab
        self.clubview = ClubDeliveryView()
        club_wrap = QWidget()
        cl = QHBoxLayout(club_wrap)
        cl.addStretch(1)
        cl.addWidget(self.clubview, 2)
        cl.addStretch(1)
        tabs.addTab(club_wrap, "Club Delivery")

        root.addWidget(tabs, 1)

        self.dashboard = Dashboard()
        root.addWidget(self.dashboard)

        self.setCentralWidget(central)
        self.setStyleSheet(theme.STYLESHEET)

    def _build_toolbar(self) -> QHBoxLayout:
        bar = QHBoxLayout()

        self.source_box = QComboBox()
        self.source_box.addItems(["Simulator", "CSV file", "R10 (live)"])
        self.source_box.currentTextChanged.connect(self._on_source_changed)

        self.club_box = QComboBox()
        self.club_box.addItems(list(CLUB_PROFILES.keys()))
        self.club_box.setCurrentText("Driver")
        self.club_box.currentTextChanged.connect(
            lambda c: self._sim.set_club(c))

        self.hit_btn = QPushButton("Hit Shot")
        self.hit_btn.setObjectName("Primary")
        self.hit_btn.clicked.connect(self._on_hit)

        self.load_btn = QPushButton("Load CSV…")
        self.load_btn.clicked.connect(self._on_load_csv)
        self.load_btn.setVisible(False)

        self.status = QLabel("Simulator ready — press Hit Shot")
        self.status.setStyleSheet(f"color: {theme.MUTED};")

        bar.addWidget(QLabel("Source:"))
        bar.addWidget(self.source_box)
        bar.addWidget(QLabel("Club:"))
        bar.addWidget(self.club_box)
        bar.addWidget(self.hit_btn)
        bar.addWidget(self.load_btn)
        bar.addStretch(1)
        bar.addWidget(self.status)
        return bar

    # --- source handling ---
    def _on_source_changed(self, name: str) -> None:
        self._poll.stop()
        if self._live is not None:
            self._live.close()
            self._live = None

        is_sim = name == "Simulator"
        is_csv = name == "CSV file"
        is_live = name == "R10 (live)"

        self.hit_btn.setVisible(is_sim or is_csv)
        self.hit_btn.setText("Hit Shot" if is_sim else "Next Shot")
        self.club_box.setEnabled(is_sim)
        self.load_btn.setVisible(is_csv)

        if is_live:
            self._live = OpenConnectSource()
            self._live.start()
            self._poll.start(150)
            self.status.setText(
                f"Listening for R10 on OpenConnect port {self._live.port} …")
        elif is_csv:
            self.status.setText("Load a CSV export, then press Next Shot")
        else:
            self.status.setText("Simulator ready — press Hit Shot")

    def _on_hit(self) -> None:
        name = self.source_box.currentText()
        if name == "Simulator":
            self._play(self._sim.next_shot())
        elif name == "CSV file" and self._csv_shots:
            shot = self._csv_shots[self._csv_index % len(self._csv_shots)]
            self._csv_index += 1
            self._play(shot)

    def _on_load_csv(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Open shot CSV", os.getcwd(), "CSV files (*.csv)")
        if not path:
            return
        self._csv_shots = CsvSource(path).read_all()
        self._csv_index = 0
        self.status.setText(
            f"Loaded {len(self._csv_shots)} shots from {os.path.basename(path)}")

    def _poll_live(self) -> None:
        if self._live is None:
            return
        shot = self._live.poll()
        if shot is not None:
            self.status.setText("R10 shot received")
            self._play(shot)

    # --- playing a shot ---
    def _play(self, shot: ShotData) -> None:
        result = simulate(shot, self.env)
        self.view3d.show_shot(result)
        self.topdown.set_result(result)
        self.clubview.set_shot(shot)
        self.dashboard.update_metrics(shot, result)

        self._anim_frames = self.view3d.frame_count()
        self._anim_index = 0
        if self._anim_frames > 1:
            # aim for a ~1.5s flight animation regardless of sample count
            step_ms = max(8, int(1500 / self._anim_frames))
            self._anim.start(step_ms)

    def _advance_ball(self) -> None:
        # move several samples per tick so the flight reads quickly
        self._anim_index += max(1, self._anim_frames // 90)
        if self._anim_index >= self._anim_frames - 1:
            self._anim_index = self._anim_frames - 1
            self._anim.stop()
        self.view3d.set_ball_index(self._anim_index)

    def closeEvent(self, event) -> None:
        if self._live is not None:
            self._live.close()
        super().closeEvent(event)
