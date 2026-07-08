import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lm.models import ShotData
from lm import physics, units

# TrackMan-ish averages (male): (club, ball_mph, launch_deg, spin_rpm, target_carry_yd)
cases = [
    ("Driver",  167, 12.6, 2686, 275),
    ("6 Iron",  127, 14.0, 6231, 183),
    ("7 Iron",  120, 16.3, 7097, 172),
    ("PW",      102, 24.2, 9304, 136),
]
for club, bmph, la, spin, target in cases:
    shot = ShotData(ball_speed_ms=units.ms(bmph), launch_angle_deg=la,
                    launch_direction_deg=0.0, total_spin_rpm=spin,
                    spin_axis_deg=0.0, club=club)
    r = physics.simulate(shot)
    print(f"{club:8s} carry={units.yards(r.carry_m):6.1f} yd (target {target})  "
          f"apex={units.feet(r.apex_m):5.1f} ft  time={r.flight_time_s:4.2f}s  "
          f"land={r.landing_angle_deg:4.1f}deg  total={units.yards(r.total_m):6.1f}")

# curve-direction check: RH slice = +spin_axis should land RIGHT (+offline)
print("\nCurve sign checks:")
for name, axis in [("slice(+15)", 15.0), ("draw(-15)", -15.0)]:
    shot = ShotData(ball_speed_ms=units.ms(150), launch_angle_deg=12.0,
                    launch_direction_deg=0.0, total_spin_rpm=3000, spin_axis_deg=axis)
    r = physics.simulate(shot)
    print(f"  {name:10s} offline={units.yards(r.offline_m):+6.1f} yd (expect {'+right' if axis>0 else '-left'})")
