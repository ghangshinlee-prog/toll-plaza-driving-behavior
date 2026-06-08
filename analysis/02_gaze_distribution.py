"""
Script 02 — Spatial gaze distribution by road segment.

Where on the scene do drivers look, and how concentrated is their gaze? Fixation
points (FixationPointX/Y) are mapped per segment as 2-D kernel-density heatmaps,
and the *horizontal* gaze spread is compared (toll plaza vs main expressway) with
a Kolmogorov–Smirnov test. A tighter horizontal spread indicates "tunnelling" of
attention under higher demand.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from scipy.stats import gaussian_kde

import config as C


def load_fixations():
    df = pd.read_csv(C.EYE_PATH, sep="\t")
    df["Segment"] = df["TOI"].map(C.TOI_TO_SEGMENT)
    fix = df[(df["Event_type"] == "Fixation")].dropna(
        subset=["FixationPointX", "FixationPointY", "Segment"]).copy()
    # Drop off-screen outliers (keep central 1%–99% per axis)
    for ax_ in ["FixationPointX", "FixationPointY"]:
        lo, hi = fix[ax_].quantile([0.01, 0.99])
        fix = fix[(fix[ax_] >= lo) & (fix[ax_] <= hi)]
    print(f"[1] {len(fix):,} on-screen fixations")
    return fix


def fig_heatmaps(fix):
    C.style_pub(plt)
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), sharex=True, sharey=True)
    xall, yall = fix["FixationPointX"], fix["FixationPointY"]
    xmin, xmax = xall.min(), xall.max()
    ymin, ymax = yall.min(), yall.max()
    xx, yy = np.mgrid[xmin:xmax:120j, ymin:ymax:120j]
    grid = np.vstack([xx.ravel(), yy.ravel()])
    for ax, seg in zip(axes, C.SEGMENT_ORDER):
        sub = fix[fix["Segment"] == seg]
        kde = gaussian_kde(np.vstack([sub["FixationPointX"], sub["FixationPointY"]]))
        dens = kde(grid).reshape(xx.shape)
        ax.imshow(np.rot90(dens), cmap="magma", extent=[xmin, xmax, ymin, ymax],
                  aspect="auto")
        ax.set_title(seg, color=C.SEGMENT_COLORS[seg])
        ax.set_xlabel("Normalized gaze X (0=left, 1=right)")
        ax.invert_yaxis()
    axes[0].set_ylabel("Normalized gaze Y (0=top, 1=bottom)")
    fig.suptitle("Spatial gaze distribution (fixation-density) by segment",
                 fontsize=16, fontweight="bold")
    fig.tight_layout()
    fig.savefig(C.FIG_DIR / "04_gaze_heatmaps.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("    saved 04_gaze_heatmaps.png")


def fig_horizontal_concentration(fix):
    C.style_pub(plt)
    fig, ax = plt.subplots(figsize=(8, 6))
    for seg in C.SEGMENT_ORDER:
        v = np.sort(fix.loc[fix["Segment"] == seg, "FixationPointX"].values)
        ax.plot(v, np.linspace(0, 1, len(v)), color=C.SEGMENT_COLORS[seg],
                lw=2.2, label=seg)
    ax.set_xlabel("Normalized horizontal gaze position (0–1)")
    ax.set_ylabel("Cumulative probability")
    ax.set_title("Horizontal gaze concentration by segment")
    ax.legend()
    fig.savefig(C.FIG_DIR / "05_horizontal_gaze_cdf.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("    saved 05_horizontal_gaze_cdf.png")


def ks_tests(fix):
    rows = []
    tp = fix.loc[fix["Segment"] == "Toll plaza"]
    me = fix.loc[fix["Segment"] == "Main expressway"]
    for axis in ["FixationPointX", "FixationPointY"]:
        ks, p = stats.ks_2samp(tp[axis], me[axis])
        rows.append({"axis": axis, "tollplaza_std": round(tp[axis].std(), 4),
                     "expressway_std": round(me[axis].std(), 4),
                     "ks_stat": round(ks, 3), "ks_p": round(p, 4),
                     "sig": "yes" if p < C.SIG else "no"})
    out = pd.DataFrame(rows)
    out.to_csv(C.RESULT_DIR / "gaze_concentration_ks.csv", index=False)
    print("[2] horizontal/vertical gaze KS test (toll plaza vs expressway):")
    print(out.to_string(index=False))
    return out


def main():
    fix = load_fixations()
    fig_heatmaps(fix)
    fig_horizontal_concentration(fix)
    ks_tests(fix)
    print("[done] gaze-distribution analysis complete.")


if __name__ == "__main__":
    main()
