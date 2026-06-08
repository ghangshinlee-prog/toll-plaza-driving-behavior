"""
Script 01 — Visual (cognitive) workload by road segment.

Eye-tracking events (fixations & saccades) are summarized into per-driver workload
metrics for each road segment, then compared across segments (toll plaza vs main
expressway vs merging lane) and traffic conditions.

Metrics
-------
- Average pupil diameter  (fixations)  — larger = higher arousal / workload
- ICA (Index of Cognitive Activity)    — |Δ pupil diameter| within a driver
- Fixation duration                    — longer = deeper processing / fewer scans
- Saccade average & peak velocity      — gaze movement intensity
- Saccade amplitude                    — spatial spread of scanning

To respect the repeated-measures design, raw events are first averaged to one
value per (participant × segment), so each driver contributes equally; group
statistics are computed across those per-driver means.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

import config as C


def load_events():
    df = pd.read_csv(C.EYE_PATH, sep="\t")
    df["Segment"] = df["TOI"].map(C.TOI_TO_SEGMENT)
    df = df.dropna(subset=["Segment"])
    fix = df[df["Event_type"] == "Fixation"].copy()
    sac = df[df["Event_type"] == "Saccade"].copy()
    # ICA: absolute change in pupil diameter between consecutive fixations per driver
    fix["ICA"] = (fix.groupby("Participant")["Average_pupil_diameter"]
                  .transform(lambda x: x.diff().abs()))
    print(f"[1] {df['Participant'].nunique()} participants | "
          f"{len(fix):,} fixations, {len(sac):,} saccades")
    return fix, sac


def per_driver(df, value, extra=("Scenario",)):
    """Mean of `value` per participant × segment (+ optional grouping)."""
    keys = ["Participant", "Segment", *extra]
    return (df.dropna(subset=[value])
            .groupby(keys, observed=True)[value].mean().reset_index())


def summarize(metric_tables):
    """Build a tidy summary table: mean ± 95% CI across drivers, per segment."""
    rows = []
    for label, (df, value) in metric_tables.items():
        pd_ = per_driver(df, value, extra=())
        for seg in C.SEGMENT_ORDER:
            vals = pd_.loc[pd_["Segment"] == seg, value].dropna()
            if len(vals):
                ci = 1.96 * vals.std(ddof=1) / np.sqrt(len(vals))
                rows.append({"metric": label, "segment": seg, "n_drivers": len(vals),
                             "mean": round(vals.mean(), 4), "ci95": round(ci, 4)})
    out = pd.DataFrame(rows)
    out.to_csv(C.RESULT_DIR / "workload_by_segment.csv", index=False)
    print("[2] workload_by_segment.csv written")
    print(out.to_string(index=False))
    return out


def tests(metric_tables):
    """Toll plaza vs main expressway: paired-style t-test + KS on per-driver means."""
    rows = []
    for label, (df, value) in metric_tables.items():
        pdm = per_driver(df, value, extra=())
        a = pdm.loc[pdm["Segment"] == "Toll plaza", value].dropna()
        b = pdm.loc[pdm["Segment"] == "Main expressway", value].dropna()
        t, pt = stats.ttest_ind(a, b, equal_var=False)
        ks, pks = stats.ks_2samp(a, b)
        rows.append({"metric": label, "tollplaza_mean": round(a.mean(), 4),
                     "expressway_mean": round(b.mean(), 4),
                     "t_stat": round(t, 3), "t_p": round(pt, 4),
                     "ks_stat": round(ks, 3), "ks_p": round(pks, 4),
                     "sig": "yes" if pt < C.SIG else "no"})
    out = pd.DataFrame(rows)
    out.to_csv(C.RESULT_DIR / "workload_tests_tollplaza_vs_expressway.csv", index=False)
    print("[3] statistical tests (toll plaza vs main expressway):")
    print(out.to_string(index=False))
    return out


# --- figures ----------------------------------------------------------------
def fig_bars(summary):
    C.style_pub(plt)
    metrics = ["Pupil diameter (mm)", "ICA", "Fixation duration (ms)"]
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    for ax, m in zip(axes, metrics):
        sub = summary[summary["metric"] == m].set_index("segment").reindex(C.SEGMENT_ORDER)
        ax.bar(range(len(sub)), sub["mean"], yerr=sub["ci95"], capsize=5,
               color=[C.SEGMENT_COLORS[s] for s in sub.index], edgecolor="#333")
        ax.set_xticks(range(len(sub)))
        ax.set_xticklabels(sub.index, rotation=15, ha="right")
        ax.set_title(m)
    fig.suptitle("Visual workload by road segment (mean ± 95% CI across drivers)",
                 fontsize=16, fontweight="bold")
    fig.tight_layout()
    fig.savefig(C.FIG_DIR / "01_workload_by_segment.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("    saved 01_workload_by_segment.png")


def fig_violin(fix):
    C.style_pub(plt)
    fig, ax = plt.subplots(figsize=(8, 6))
    data = [fix.loc[fix["Segment"] == s, "Average_pupil_diameter"].dropna()
            for s in C.SEGMENT_ORDER]
    parts = ax.violinplot(data, showmeans=True, showextrema=False)
    for pc, s in zip(parts["bodies"], C.SEGMENT_ORDER):
        pc.set_facecolor(C.SEGMENT_COLORS[s]); pc.set_alpha(0.75)
    ax.set_xticks(range(1, len(C.SEGMENT_ORDER) + 1))
    ax.set_xticklabels(C.SEGMENT_ORDER, rotation=15, ha="right")
    ax.set_ylabel("Average pupil diameter (mm)")
    ax.set_title("Pupil-diameter distribution by segment")
    fig.savefig(C.FIG_DIR / "02_pupil_violin.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("    saved 02_pupil_violin.png")


def fig_cdf(fix):
    C.style_pub(plt)
    fig, ax = plt.subplots(figsize=(8, 6))
    for s in C.SEGMENT_ORDER:
        v = np.sort(fix.loc[fix["Segment"] == s, "Duration"].dropna().values)
        if len(v):
            ax.plot(v, np.linspace(0, 1, len(v)), color=C.SEGMENT_COLORS[s],
                    lw=2.2, label=s)
    ax.set_xlim(0, np.nanpercentile(fix["Duration"], 97))
    ax.set_xlabel("Fixation duration (ms)")
    ax.set_ylabel("Cumulative probability")
    ax.set_title("Fixation-duration CDF by segment")
    ax.legend()
    fig.savefig(C.FIG_DIR / "03_fixation_duration_cdf.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("    saved 03_fixation_duration_cdf.png")


def main():
    fix, sac = load_events()
    metric_tables = {
        "Pupil diameter (mm)": (fix, "Average_pupil_diameter"),
        "ICA": (fix, "ICA"),
        "Fixation duration (ms)": (fix, "Duration"),
        "Saccade avg velocity": (sac, "Average_velocity"),
        "Saccade peak velocity": (sac, "Peak_velocity"),
        "Saccade amplitude": (sac, "Saccade_amplitude"),
    }
    summary = summarize(metric_tables)
    tests(metric_tables)
    print("[4] rendering figures ...")
    fig_bars(summary)
    fig_violin(fix)
    fig_cdf(fix)
    print("[done] visual-workload analysis complete.")


if __name__ == "__main__":
    main()
