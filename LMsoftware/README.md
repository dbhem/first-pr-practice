# LMsoftware

A TrackMan‑style shot visualiser for the **Garmin Approach R10** (and any other
launch monitor that can speak the GSPro OpenConnect protocol).

The stock Garmin/Harmon software shows numbers *or* a picture but never both in
a way that's useful. LMsoftware takes the R10's measured launch conditions,
runs them through a calibrated golf‑ball flight simulation, and shows you:

* a **3‑D ball flight** with the full trajectory, animated ball, apex and carry;
* a **top‑down shot shape** so you can read draw/fade at a glance;
* a **club‑delivery diagram** — club path, face angle and face‑to‑path;
* a row of **metric tiles** (ball speed, club speed, smash, launch, spin, spin
  axis, apex, carry, total, side, descent) along the bottom.

![flight model preview](samples/flight_preview.png)

---

## Quick start

```bash
# 1. install Python 3.10+ (Microsoft Store or python.org), then:
pip install -r requirements.txt

# 2. sanity-check the core with no GUI needed:
python run.py --check

# 3. launch the app:
python run.py
```

On first launch the **Source** is *Simulator* — press **Hit Shot** and you'll
see a full shot fly. Switch the club in the dropdown to see different flights.
This lets you use the whole app before wiring up the R10.

If you only want to check the physics works on a new machine, `python run.py
--check` needs *only* numpy — the Qt/OpenGL GUI stack is optional.

---

## Getting real R10 shots in

The R10 has no documented public data API, so LMsoftware receives shots using
the **GSPro OpenConnect** protocol — the small JSON‑over‑TCP format the launch
monitor community has standardised on. LMsoftware acts as the "simulator" end:
it listens on TCP port **921** and turns each incoming message into a shot.

1. In LMsoftware set **Source → R10 (live)**. It starts listening on port 921
   and the status bar shows *"Listening for R10 on OpenConnect port 921"*.
2. Point an OpenConnect‑capable connector at LMsoftware's IP and port 921.
   The R10 pairs to the Garmin Golf app on your **iPhone**; a connector then
   relays those shots to any OpenConnect target. Configure the connector's
   destination as your Surface's local IP address, port `921`.
3. Hit a shot. It appears in LMsoftware within a fraction of a second.

Because the input is the open OpenConnect format, anything that speaks it
(other launch monitors, GSPro connectors, test scripts) will drive the app too.

> **Reality check on the phone hop:** connecting the R10 → iPhone (Garmin Golf)
> → Surface requires a relay that re‑broadcasts as OpenConnect. If your
> connector emits a different format, add a small source class under
> `lm/sources/` — the interface is one method, `shots()`. The CSV path below is
> a zero‑setup alternative in the meantime.

### CSV replay (no live connection needed)

Garmin Golf can export a session to CSV. Set **Source → CSV file**, load the
export, and press **Next Shot** to step through it. Column names are matched
loosely (case/spacing‑insensitive); see `samples/sample_shots.csv` for the
expected shape. Only ball speed, launch angle and spin are required.

---

## How the flight model works

Given the measured **ball speed, launch angle, launch direction, total spin and
spin‑axis tilt**, the engine integrates the trajectory with RK4 under three
forces:

* **gravity**,
* **drag** `F = ½·ρ·A·Cd·|v|·v`,
* **Magnus lift** `F = ½·ρ·A·Cl·|v|²·(ω×v)̂`.

`Cd` and `Cl` are functions of the dimensionless spin ratio `S = ωR/v`. The
coefficient constants were **calibrated by search** (`tools/sweep.py`) so the
Driver / 6‑iron / 7‑iron / PW carries land within ~1.7 yd RMSE of published
TrackMan averages. Air density responds to altitude and temperature, so the
model shows the extra carry you'd get in Denver. The overall approach follows
the openflight project (github.com/jewbetcha/openflight); the coefficients and
the full‑trajectory RK4 integration are implemented here from scratch.

Coordinate and sign conventions (right‑handed golfer):

| quantity          | positive means |
|-------------------|----------------|
| launch direction  | right of target |
| spin axis         | tilted right → ball curves right (fade/slice) |
| club path         | in‑to‑out (rightward) |
| face angle        | open (right) |
| attack angle      | up |

---

## Project layout

```
LMsoftware/
├── run.py                  entry point (--check / --demo / GUI)
├── requirements.txt
├── lm/
│   ├── models.py           ShotData (measured) + ShotResult (derived)
│   ├── physics.py          calibrated RK4 flight simulation
│   ├── units.py            SI ⇄ mph/yd/rpm helpers
│   ├── sources/
│   │   ├── simulator.py    realistic random shots per club
│   │   ├── csv_source.py   Garmin CSV export reader
│   │   └── openconnect.py  live OpenConnect TCP listener (R10)
│   └── ui/
│       ├── app.py          main window / wiring
│       ├── trajectory3d.py 3‑D OpenGL ball flight
│       ├── topdown.py      top‑down shot shape
│       ├── clubface.py     club‑delivery diagram
│       ├── dashboard.py    metric tiles
│       └── theme.py        dark styling + tile widget
├── tests/test_physics.py   physics + source unit tests
├── tools/                  calibration scripts
└── samples/                sample CSV + preview image
```

## Tests

```bash
python -m unittest tests.test_physics -v
```

## Roadmap

* Session history / shot dispersion pattern (grouping ellipse).
* Save & compare sessions.
* Direct decoding of a specific R10 connector if one exposes raw data.
* Wind and lie adjustments in the GUI.

## Status

Early but working: the physics engine, all three data sources and the full
GUI are implemented, and the core is unit‑tested. The GUI needs a machine with
a display + OpenGL (your Surface is fine) to run.
