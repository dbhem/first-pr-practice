"""Physics and source sanity tests.

Run with:  python -m pytest    (or)    python -m unittest
Only numpy is required — no GUI dependencies.
"""
import math
import unittest

from lm.models import ShotData
from lm import physics, units
from lm.sources import SimulatorSource, CsvSource, message_to_shot


def carry_yd(shot, **kw):
    return units.yards(physics.simulate(shot, **kw).carry_m)


class TestPhysics(unittest.TestCase):
    def _shot(self, ball_mph, la, spin, axis=0.0, ld=0.0):
        return ShotData(ball_speed_ms=units.ms(ball_mph), launch_angle_deg=la,
                        launch_direction_deg=ld, total_spin_rpm=spin,
                        spin_axis_deg=axis)

    def test_driver_carry_matches_trackman(self):
        self.assertAlmostEqual(carry_yd(self._shot(167, 12.6, 2686)), 275,
                               delta=12)

    def test_seven_iron_carry_matches_trackman(self):
        self.assertAlmostEqual(carry_yd(self._shot(120, 16.3, 7097)), 172,
                               delta=12)

    def test_wedge_carry_matches_trackman(self):
        self.assertAlmostEqual(carry_yd(self._shot(102, 24.2, 9304)), 136,
                               delta=12)

    def test_positive_spin_axis_curves_right(self):
        r = physics.simulate(self._shot(150, 12, 3000, axis=15))
        self.assertGreater(r.offline_m, 0)

    def test_negative_spin_axis_curves_left(self):
        r = physics.simulate(self._shot(150, 12, 3000, axis=-15))
        self.assertLess(r.offline_m, 0)

    def test_zero_spin_axis_flies_straight(self):
        r = physics.simulate(self._shot(150, 12, 3000, axis=0))
        self.assertAlmostEqual(r.offline_m, 0.0, delta=0.5)

    def test_more_spin_flies_higher(self):
        low = physics.simulate(self._shot(150, 12, 2000)).apex_m
        high = physics.simulate(self._shot(150, 12, 4000)).apex_m
        self.assertGreater(high, low)

    def test_thinner_air_carries_further(self):
        shot = self._shot(167, 12.6, 2686)
        sea = physics.simulate(shot, physics.Environment.from_altitude(0))
        denver = physics.simulate(shot, physics.Environment.from_altitude(1600))
        self.assertGreater(denver.carry_m, sea.carry_m)

    def test_launch_direction_offsets_landing(self):
        r = physics.simulate(self._shot(150, 12, 3000, ld=5))
        self.assertGreater(r.offline_m, 0)

    def test_trajectory_starts_at_origin_and_lands_at_ground(self):
        r = physics.simulate(self._shot(150, 12, 3000))
        self.assertAlmostEqual(r.trajectory[0][1], 0.0, delta=1e-6)
        self.assertAlmostEqual(r.trajectory[-1][1], 0.0, delta=0.2)


class TestModels(unittest.TestCase):
    def test_backspin_sidespin_decomposition(self):
        shot = ShotData(ball_speed_ms=60, launch_angle_deg=12,
                        launch_direction_deg=0, total_spin_rpm=5000,
                        spin_axis_deg=30)
        self.assertAlmostEqual(shot.backspin_rpm, 5000 * math.cos(math.radians(30)), delta=1)
        self.assertAlmostEqual(shot.sidespin_rpm, 5000 * math.sin(math.radians(30)), delta=1)

    def test_smash_factor(self):
        shot = ShotData(ball_speed_ms=67, launch_angle_deg=12,
                        launch_direction_deg=0, total_spin_rpm=2600,
                        spin_axis_deg=0, club_speed_ms=45)
        self.assertAlmostEqual(shot.smash_factor, 67 / 45, delta=1e-6)


class TestSources(unittest.TestCase):
    def test_simulator_is_repeatable_with_seed(self):
        a = SimulatorSource("Driver", seed=5).next_shot()
        b = SimulatorSource("Driver", seed=5).next_shot()
        self.assertEqual(a.ball_speed_ms, b.ball_speed_ms)

    def test_openconnect_backspin_sidespin_fallback(self):
        msg = {"BallData": {"Speed": 150, "VLA": 13, "HLA": 0,
                            "BackSpin": 3000, "SideSpin": 500}}
        shot = message_to_shot(msg)
        self.assertIsNotNone(shot)
        self.assertAlmostEqual(shot.total_spin_rpm, math.hypot(3000, 500), delta=1)
        self.assertGreater(shot.spin_axis_deg, 0)  # +side spin -> right tilt

    def test_openconnect_rejects_incomplete(self):
        self.assertIsNone(message_to_shot({"BallData": {"Speed": 150}}))


if __name__ == "__main__":
    unittest.main()
