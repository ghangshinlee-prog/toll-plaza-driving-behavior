"""
Script 03 — Driving behavior along the route.

Vehicle telemetry (speed, throttle, brake, lane offset, steering) is summarized
along the road and contrasted between traffic conditions (Scenario A vs C). The
speed profile vs. distance reveals the toll plaza as a deceleration trough; we
also quantify speed variability, hard-braking, and lane-keeping.

The telemetry file has no per-segment tags, so the spatial view is a continuous
profile vs. distanceAlongRoad (binned), which is the cleaner representation here.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import config as C

BIN_M = 50  # distance bin width (meters)


def load_driving():
    cols = ["trafficTime", "distanceAlongRoad", "speedInKmPerHour",
            "speedInMetresPerSecond", "appliedThrottle", "appliedBrake",
            "offsetFromLaneCenter", "steeringVelocity", "Name", "Scenario"]
    df = pd.read_csv(C.DRIVE_PATH, usecols=cols)
    df = df[df["Scenario"].isin(["A", "C"])].copy()
    print(f"[1] {len(df):,} telemetry rows | {df['Name'].nunique()} drivers | "
          f"scenarios {sorted(df['Scenario'].unique())}")
    return df


def speed_profile(df):
    df["dist_bin"] = (df["distanceAlongRoad"] // BIN_M) * BIN_M
    prof = (df.groupby(["Scenario", "dist_bin"])["speedInKmPerHour"]
            .agg(["mean", "std", "count"]).reset_index())
    prof.to_csv(C.RESULT_DIR / "speed_profile_by_distance.csv", index=False)
    print("[2] speed_profile_by_distance.csv written")
    return prof


def behavior_summary(df):
    """Per-driver driving-style metrics, then mean ± 95% CI by scenario."""
    df = df.sort_values(["Name", "trafficTime"])
    dt = df.groupby("Name")["trafficTime"].diff()
    dv = df.groupby("Name")["speedInMetresPerSecond"].diff()
    accel = (dv / dt).replace([np.inf, -np.inf], np.nan)
    # Guard against irregular sampling: keep realistic timesteps and accelerations
    accel = accel.where((dt > 0.02) & (dt < 0.5))
    df["accel"] = accel.where(accel.abs() <= 8.0)  # |a| <= ~0.8 g

    per = df.groupby(["Name", "Scenario"]).agg(
        mean_speed=("speedInKmPerHour", "mean"),
        speed_std=("speedInKmPerHour", "std"),
        mean_abs_accel=("accel", lambda x: x.abs().mean()),
        brake_rate=("appliedBrake", lambda x: (x > 0.05).mean()),
        lane_offset_std=("offsetFromLaneCenter", "std"),
    ).reset_index()

    rows = []
    metrics = ["mean_speed", "speed_std", "mean_abs_accel", "brake_rate", "lane_offset_std"]
    for sc in ["A", "C"]:
        sub = per[per["Scenario"] == sc]
        for m in metrics:
            v = sub[m].dropna()
            ci = 1.96 * v.std(ddof=1) / np.sqrt(len(v))
            rows.append({"scenario": C.SCENARIO_LABELS[sc], "metric": m,
                         "mean": round(v.mean(), 4), "ci95": round(ci, 4)})
    out = pd.DataFrame(rows)
    out.to_csv(C.RESULT_DIR / "driving_style_by_scenario.csv", index=False)
    print("[3] driving_style_by_scenario.csv written")
    print(out.to_string(index=False))
    return per, out


# --- figures ----------------------------------------------------------------
def fig_speed_profile(prof):
    C.style_pub(plt)
    fig, ax = plt.subplots(figsize=(13, 6))
    for sc in ["A", "C"]:
        p = prof[prof["Scenario"] == sc].sort_values("dist_bin")
        se = p["std"] / np.sqrt(p["count"])
        ax.plot(p["dist_bin"], p["mean"], color=C.SCENARIO_COLORS[sc], lw=2.2,
                label=C.SCENARIO_LABELS[sc])
        ax.fill_between(p["dist_bin"], p["mean"] - se, p["mean"] + se,
                        color=C.SCENARIO_COLORS[sc], alpha=0.2)
    ax.set_xlabel("Distance along road (m)")
    ax.set_ylabel("Speed (km/h)")
    ax.set_title("Speed profile along the route — low vs high traffic volume")
    ax.legend()
    fig.savefig(C.FIG_DIR / "06_speed_profile.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("    saved 06_speed_profile.png")


def fig_style_bars(summary):
    C.style_pub(plt)
    metrics = {"speed_std": "Speed variability (km/h)",
               "mean_abs_accel": "Mean |acceleration| (m/s²)",
               "lane_offset_std": "Lane-offset variability (m)"}
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    for ax, (key, title) in zip(axes, metrics.items()):
        sub = summary[summary["metric"] == key]
        ax.bar(sub["scenario"], sub["mean"], yerr=sub["ci95"], capsize=5,
               color=[C.SCENARIO_COLORS["A"], C.SCENARIO_COLORS["C"]], edgecolor="#333")
        ax.set_title(title)
        ax.set_xticklabels(sub["scenario"], rotation=10, ha="right")
    fig.suptitle("Driving style by traffic volume (mean ± 95% CI across drivers)",
                 fontsize=16, fontweight="bold")
    fig.tight_layout()
    fig.savefig(C.FIG_DIR / "07_driving_style.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("    saved 07_driving_style.png")


def main():
    df = load_driving()
    prof = speed_profile(df)
    _, summary = behavior_summary(df)
    print("[4] rendering figures ...")
    fig_speed_profile(prof)
    fig_style_bars(summary)
    print("[done] driving-behavior analysis complete.")


if __name__ == "__main__":
    main()
