"""
Shared configuration for the toll-plaza driving + visual-behavior study.

A driving-simulator experiment with synchronized eye-tracking, comparing driver
behavior and visual (cognitive) workload across road segments — a merging /
acceleration lane, the main expressway, and the toll plaza — under two traffic
volume conditions (Scenario A vs C).

Paths resolve from DATA_DIR (default ./data). Raw data is not committed — see DATA.md.

Run order:
    python analysis/01_visual_workload.py
    python analysis/02_gaze_distribution.py
    python analysis/03_driving_behavior.py
"""
from pathlib import Path
import os

DATA_DIR = Path(os.environ.get("DATA_DIR", "data"))
REPO_DIR = Path(__file__).resolve().parent.parent
FIG_DIR = REPO_DIR / "figures"
RESULT_DIR = REPO_DIR / "results"
FIG_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

EYE_PATH = DATA_DIR / "eyetracking_segments_raw.tsv"   # fixation/saccade events w/ TOI
DRIVE_PATH = DATA_DIR / "driving_telemetry.csv"        # vehicle telemetry

# Road-segment definitions. The eye-tracker tags each event with a TOI code;
# the toll plaza is split into "enter" (TPE) and "pass/exit" (TPP) and combined.
TOI_TO_SEGMENT = {
    "ACC": "Merging lane",
    "NM": "Main expressway",
    "TPE": "Toll plaza",
    "TPP": "Toll plaza",
}
SEGMENT_ORDER = ["Main expressway", "Merging lane", "Toll plaza"]

# Publication palette (light background) — accent colors distinguish segments.
SEGMENT_COLORS = {
    "Main expressway": "#4cc9f0",   # sky blue (baseline / low demand)
    "Merging lane": "#ff9f1c",      # orange
    "Toll plaza": "#f72585",        # hot pink (highest demand)
}
SCENARIO_LABELS = {"A": "Low volume (A)", "C": "High volume (C)"}
SCENARIO_COLORS = {"A": "#4cc9f0", "C": "#f72585"}

SIG = 0.05


def style_pub(plt):
    """Clean light-background publication style."""
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "axes.edgecolor": "#333333",
        "axes.grid": True,
        "grid.color": "#e6e6e6",
        "grid.linewidth": 0.8,
        "axes.axisbelow": True,
        "font.size": 12,
        "axes.titlesize": 15,
        "axes.titleweight": "bold",
        "figure.dpi": 110,
    })
