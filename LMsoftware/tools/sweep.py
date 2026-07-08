import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lm.models import ShotData
from lm import physics, units

cases = [("Driver",167,12.6,2686,275),("6 Iron",127,14.0,6231,183),
         ("7 Iron",120,16.3,7097,172),("PW",102,24.2,9304,136)]

def run(slope, cap, cd0, cds):
    physics._lift_coefficient = lambda S, cap=cap, sl=slope: min(cap, sl*S)
    physics._drag_coefficient = lambda S, cd0=cd0, cds=cds: cd0 + cds*min(S,0.5)
    err=0.0; rows=[]
    for club,b,la,sp,tgt in cases:
        s=ShotData(ball_speed_ms=units.ms(b),launch_angle_deg=la,launch_direction_deg=0.0,
                   total_spin_rpm=sp,spin_axis_deg=0.0)
        r=physics.simulate(s, dt=0.006); c=units.yards(r.carry_m)
        err+=(c-tgt)**2; rows.append((club,c,tgt,units.feet(r.apex_m),r.flight_time_s))
    return err, rows

best=None
for slope in [1.4,1.45,1.5]:
    for cap in [0.24,0.25,0.26]:
        for cd0 in [0.20,0.21]:
            for cds in [0.26,0.29]:
                e,rows=run(slope,cap,cd0,cds)
                if best is None or e<best[0]:
                    best=(e,slope,cap,cd0,cds,rows)

e,slope,cap,cd0,cds,rows = best
print("best rmse=%.2f  slope=%.2f cap=%.2f cd0=%.2f cds=%.2f" % ((e/4)**0.5, slope, cap, cd0, cds))
for club,c,tgt,apex,t in rows:
    print("  %-8s %6.1f (tgt %d)  apex %5.1fft  t %.2fs" % (club,c,tgt,apex,t))
