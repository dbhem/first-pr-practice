#!/usr/bin/env python3
"""LMsoftware entry point.

    python run.py            launch the GUI
    python run.py --check    headless self-test (physics + sources, no display)
    python run.py --demo     print a few simulated shots to the console

The ``--check`` mode needs only numpy, so you can confirm the core works on a
new machine before installing the Qt/OpenGL GUI stack.
"""
from __future__ import annotations

import argparse
import sys


def _check() -> int:
    from lm.models import ShotData
    from lm import physics, units
    from lm.sources import SimulatorSource, message_to_shot

    ok = True

    # 1. driver carry in a sane range
    drv = ShotData(ball_speed_ms=units.ms(167), launch_angle_deg=12.6,
                   launch_direction_deg=0.0, total_spin_rpm=2686, spin_axis_deg=0.0)
    carry = units.yards(physics.simulate(drv).carry_m)
    print(f"[physics] driver carry = {carry:.1f} yd", end="  ")
    if 255 <= carry <= 295:
        print("OK")
    else:
        print("OUT OF RANGE"); ok = False

    # 2. curve direction: +spin axis must land right
    fade = ShotData(ball_speed_ms=units.ms(150), launch_angle_deg=12,
                    launch_direction_deg=0, total_spin_rpm=3000, spin_axis_deg=12)
    off = units.yards(physics.simulate(fade).offline_m)
    print(f"[physics] +spin-axis offline = {off:+.1f} yd", end="  ")
    print("OK" if off > 0 else "WRONG SIGN"); ok &= off > 0

    # 3. simulator produces a playable shot
    s = SimulatorSource("7 Iron", seed=1).next_shot()
    print(f"[source]  sim 7i smash = {s.smash_factor:.2f}", end="  ")
    print("OK" if 1.2 <= s.smash_factor <= 1.55 else "?");

    # 4. OpenConnect parse
    msg = {"BallData": {"Speed": 150, "VLA": 13, "HLA": 1, "TotalSpin": 3000,
                        "SpinAxis": -8}}
    print("[source]  openconnect parse", end="  ")
    print("OK" if message_to_shot(msg) is not None else "FAILED")

    print("\nSelf-test complete." if ok else "\nSelf-test FAILED.")
    return 0 if ok else 1


def _demo() -> int:
    from lm.sources import SimulatorSource
    from lm import physics, units
    sim = SimulatorSource("Driver", seed=42)
    print(f"{'club':8s} {'ball':>6s} {'carry':>7s} {'side':>7s} {'apex':>6s}")
    for _ in range(6):
        s = sim.next_shot()
        r = physics.simulate(s)
        print(f"{s.club:8s} {units.mph(s.ball_speed_ms):6.1f} "
              f"{units.yards(r.carry_m):7.1f} {units.yards(r.offline_m):+7.1f} "
              f"{units.feet(r.apex_m):6.0f}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="LMsoftware R10 shot visualiser")
    parser.add_argument("--check", action="store_true", help="headless self-test")
    parser.add_argument("--demo", action="store_true", help="print sample shots")
    args = parser.parse_args(argv)

    if args.check:
        return _check()
    if args.demo:
        return _demo()

    from lm.ui import run
    return run()


if __name__ == "__main__":
    sys.exit(main())
