# Data Availability

The raw experimental data are **not committed** to this repository because they
are human-subjects records from a driving-simulator + eye-tracking study. The
pipeline reads from a local directory set via the `DATA_DIR` environment variable.

| File (under `$DATA_DIR`) | Content |
|---|---|
| `eyetracking_segments_raw.tsv` | Fixation/saccade events with pupil diameter, gaze location, saccade velocity/amplitude, tagged by road segment (TOI: ACC=merging, NM=main expressway, TPE/TPP=toll plaza), participant, age group, gender, scenario |
| `driving_telemetry.csv` | Per-sample vehicle telemetry: speed, throttle, brake, lane offset, steering, distance along road, driver, scenario |

## Experiment design
- **Simulator** driving along a route containing an expressway, a merging/
  acceleration lane, and a toll plaza.
- **Eye-tracker** records gaze and pupillometry, time-synchronized to the drive.
- **Conditions:** Scenario A (low traffic) vs Scenario C (high traffic).
- **Participants:** 66 with eye-tracking; 40 with full telemetry; age 30/40/50, M/F.

## Included here
- The full **analysis pipeline** (`analysis/`)
- **Derived, aggregated result tables** (`results/`) — no individual-level raw records
- **Generated figures** (`figures/`)

Access to the raw data may be requested from the study authors, subject to the
original human-subjects approval and data-use terms.
