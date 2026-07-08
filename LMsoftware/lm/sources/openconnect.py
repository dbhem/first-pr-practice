"""Live shot feed over the GSPro OpenConnect protocol.

This is the recommended way to get real Garmin R10 shots into this app.

The R10 itself has no documented public data API, but the launch-monitor
ecosystem has standardised on **GSPro OpenConnect v1** — a tiny JSON-over-TCP
protocol that connectors speak to send shots to simulator software.  By
listening for that protocol we can accept shots from anything that speaks it,
including the R10 through a Garmin -> OpenConnect connector.

We act as the *simulator* end: we open a TCP server (default port 921), accept a
connection from the launch monitor / connector, read newline- or brace-framed
JSON messages, translate each into a :class:`~lm.models.ShotData`, and send back
a ``200`` acknowledgement so the connector stays happy.

OpenConnect ball data uses:
    Speed      ball speed (mph)
    VLA        vertical launch angle (deg)
    HLA        horizontal launch angle (deg, + right)
    TotalSpin  rpm         SpinAxis  deg (+ right tilt)
    BackSpin / SideSpin    rpm (used if TotalSpin absent)
"""
from __future__ import annotations

import json
import math
import queue
import socket
import threading
from typing import Iterator

from ..models import ShotData
from ..units import ms

DEFAULT_PORT = 921


def message_to_shot(msg: dict) -> ShotData | None:
    """Translate one OpenConnect JSON message into a ShotData."""
    ball = msg.get("BallData") or {}
    club = msg.get("ClubData") or {}
    if not ball:
        return None

    total_spin = ball.get("TotalSpin")
    spin_axis = ball.get("SpinAxis")
    if total_spin is None and ball.get("BackSpin") is not None:
        back = float(ball.get("BackSpin", 0.0))
        side = float(ball.get("SideSpin", 0.0))
        total_spin = math.hypot(back, side)
        spin_axis = math.degrees(math.atan2(side, back)) if total_spin else 0.0

    if ball.get("Speed") is None or ball.get("VLA") is None or total_spin is None:
        return None

    club_speed = club.get("Speed")
    return ShotData(
        ball_speed_ms=ms(float(ball["Speed"])),
        launch_angle_deg=float(ball["VLA"]),
        launch_direction_deg=float(ball.get("HLA", 0.0)),
        total_spin_rpm=float(total_spin),
        spin_axis_deg=float(spin_axis or 0.0),
        club_speed_ms=ms(float(club_speed)) if club_speed is not None else None,
        attack_angle_deg=_maybe_float(club.get("AngleOfAttack")),
        club_path_deg=_maybe_float(club.get("Path")),
        face_angle_deg=_maybe_float(club.get("FaceToTarget")),
        club=str(msg.get("Club", "") or ""),
        source="R10 (OpenConnect)",
    )


def _maybe_float(v) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _split_json_objects(buffer: str) -> tuple[list[dict], str]:
    """Extract complete top-level JSON objects, return (objects, remainder)."""
    objects: list[dict] = []
    depth = 0
    start = None
    in_str = False
    esc = False
    last_end = 0
    for i, ch in enumerate(buffer):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start is not None:
                chunk = buffer[start:i + 1]
                try:
                    objects.append(json.loads(chunk))
                except json.JSONDecodeError:
                    pass
                last_end = i + 1
                start = None
    return objects, buffer[last_end:]


class OpenConnectSource:
    """TCP listener that yields shots pushed by an OpenConnect connector."""

    name = "R10 (OpenConnect)"

    def __init__(self, host: str = "0.0.0.0", port: int = DEFAULT_PORT):
        self.host = host
        self.port = port
        self._queue: "queue.Queue[ShotData]" = queue.Queue()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._server: socket.socket | None = None

    # --- lifecycle ---
    def start(self) -> None:
        if self._thread is not None:
            return
        self._server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._server.bind((self.host, self.port))
        self._server.listen(1)
        self._server.settimeout(0.5)
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    def close(self) -> None:
        self._stop.set()
        if self._server is not None:
            try:
                self._server.close()
            except OSError:
                pass
        if self._thread is not None:
            self._thread.join(timeout=1.0)

    # --- server loop ---
    def _serve(self) -> None:
        while not self._stop.is_set():
            try:
                conn, _addr = self._server.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with conn:
                conn.settimeout(0.5)
                self._handle_connection(conn)

    def _handle_connection(self, conn: socket.socket) -> None:
        buffer = ""
        while not self._stop.is_set():
            try:
                data = conn.recv(4096)
            except socket.timeout:
                continue
            except OSError:
                break
            if not data:
                break
            buffer += data.decode("utf-8", errors="ignore")
            objects, buffer = _split_json_objects(buffer)
            for msg in objects:
                shot = message_to_shot(msg)
                if shot is not None:
                    self._queue.put(shot)
                self._ack(conn)

    def _ack(self, conn: socket.socket) -> None:
        ack = json.dumps({"Code": 200, "Message": "Shot received"}) + "\n"
        try:
            conn.sendall(ack.encode("utf-8"))
        except OSError:
            pass

    # --- source interface ---
    def shots(self) -> Iterator[ShotData]:
        if self._thread is None:
            self.start()
        while not self._stop.is_set():
            try:
                yield self._queue.get(timeout=0.25)
            except queue.Empty:
                continue

    def poll(self) -> ShotData | None:
        """Non-blocking: return the next queued shot, or None. For GUI timers."""
        if self._thread is None:
            self.start()
        try:
            return self._queue.get_nowait()
        except queue.Empty:
            return None
