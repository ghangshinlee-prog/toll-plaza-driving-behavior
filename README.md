# Toll-Plaza Driving Behavior & Visual Workload

A driving-simulator experiment with synchronized **eye-tracking** that measures how a driver's **visual / cognitive workload** and **driving behavior** change across road segments — the **main expressway**, a **merging / acceleration lane**, and the **toll plaza** — under low vs. high traffic.

The practical question for road-safety design: *does negotiating a toll plaza measurably raise driver workload and destabilize driving, compared with the open expressway?* It does — and the data shows exactly where.

**Stack:** Python · pandas · SciPy (t-tests, KS tests) · NumPy · matplotlib · 2-D kernel density (gaze) · eye-tracking + telemetry processing

---

## What the data shows

| Finding | Evidence |
|---|---|
| **Toll plaza raises visual workload** — largest pupil diameter | 4.08 mm vs 3.77 mm on the expressway (*t* = 4.14, p < 0.001) |
| **More active visual scanning near the plaza** | Higher saccade velocity (160 vs 152 °/s) and amplitude; shorter fixations |
| **Gaze spreads differently by segment** | Horizontal gaze-concentration KS test, p < 0.001 |
| **Drivers slow and destabilize at the plaza** | Speed dips to ~45 km/h; heavier traffic lowers speed throughout |

Result tables: [`results/`](results/).

### Data

| Source | Size | Content |
|---|---|---|
| Eye-tracking events | 66 drivers · 16k fixations · 32k saccades | pupil diameter, fixation duration/location, saccade velocity & amplitude, tagged by road segment |
| Driving telemetry | 40 drivers · 729k samples | speed, throttle, brake, lane offset, steering vs. distance |

Conditions: **Scenario A** (low traffic) vs **Scenario C** (high traffic); ages 30s/40s/50s, both genders.

---

## Selected figures

| Visual workload by segment | Pupil distribution | Fixation-duration CDF |
|---|---|---|
| ![](figures/01_workload_by_segment.png) | ![](figures/02_pupil_violin.png) | ![](figures/03_fixation_duration_cdf.png) |

| Spatial gaze density by segment | Speed profile along route |
|---|---|
| ![](figures/04_gaze_heatmaps.png) | ![](figures/06_speed_profile.png) |

---

## Pipeline (`analysis/`)

| Script | Does |
|---|---|
| [`config.py`](analysis/config.py) | Segment definitions, palette, paths |
| [`01_visual_workload.py`](analysis/01_visual_workload.py) | Per-driver pupil / ICA / fixation / saccade metrics by segment; t-tests & KS tests |
| [`02_gaze_distribution.py`](analysis/02_gaze_distribution.py) | Fixation-density heatmaps and horizontal gaze-concentration test |
| [`03_driving_behavior.py`](analysis/03_driving_behavior.py) | Speed profile vs distance; speed variability, acceleration, lane-keeping by traffic volume |

```bash
pip install -r requirements.txt
export DATA_DIR=/path/to/data       # see DATA.md
python analysis/01_visual_workload.py
python analysis/02_gaze_distribution.py
python analysis/03_driving_behavior.py
```

## Methods

Repeated-measures aggregation to per-driver means before group statistics · Welch's *t*-test · two-sample Kolmogorov–Smirnov test · Index of Cognitive Activity (ICA = |Δ pupil diameter|) · 2-D kernel-density gaze maps · distance-binned speed profiles.

## Repository layout

```
analysis/    Pipeline (config + 01–03)
results/     Derived tables (workload, tests, gaze concentration, speed profile)
figures/     Publication-style charts (01–07)
```

## Data availability

Raw eye-tracking and telemetry files are **not committed** (human-subjects data). See [DATA.md](DATA.md). The pipeline reads from `$DATA_DIR`.

## License

Code under the [MIT License](LICENSE). Derived results & figures shared for professional / academic review.
