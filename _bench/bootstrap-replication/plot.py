#!/usr/bin/env python3
"""Draw the blog post's figure from results.csv.

Usage: python3 plot.py [results.csv] [out.png]
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

src = sys.argv[1] if len(sys.argv) > 1 else "results.csv"
out = sys.argv[2] if len(sys.argv) > 2 else "bootstrap-revisited.png"
df = pd.read_csv(src)

INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
SERIES = [("boot_pct", "Median bootstrap", "#257de0"),
          ("mww_pct",  "Mann-Whitney-Wilcoxon", "#f47230"),
          ("mood_pct", "Mood's median test", "#00b894")]
PANELS = [
    ("A identical",  "No difference at all",
     "One population, sampled twice", 8, [0, 2, 4, 6, 8], True),
    ("D layer",      "Same median, different shape",
     "Layer counts, both medians 2", 60, [0, 20, 40, 60], True),
    ("P POWER",      "A real difference in medians",
     "Cell counts, medians 5 and 8", 100, [0, 25, 50, 75, 100], False),
]
XT = [10, 15, 20, 30, 50, 100]

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 12.5,
                     "text.color": INK, "axes.labelcolor": MUTED})
fig, axes = plt.subplots(1, 3, figsize=(7.35, 4.5), dpi=200)
fig.subplots_adjust(left=0.06, right=0.945, top=0.68, bottom=0.265, wspace=0.5)

for ax, (key, title, sub, ymax, yt, null) in zip(axes, PANELS):
    d = df[df.scenario.str.startswith(key)].sort_values("n")
    ax.set_xscale("log")
    ax.set_xlim(9, 110)
    ax.set_ylim(0, ymax)
    ax.set_xticks(XT)
    ax.set_xticklabels(["" if x == 15 else str(x) for x in XT])
    ax.minorticks_off()
    ax.set_yticks(yt)
    ax.set_yticklabels([f"{v}%" for v in yt])
    ax.tick_params(length=0, colors=MUTED, labelsize=10.5, pad=4)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#c9c9c9")
    if null:
        ax.axhline(5, color=MUTED, lw=0.9, ls=(0, (4, 3)), zorder=1)
    ends = []
    for col, _, colour in SERIES:
        ax.plot(d.n, d[col], color=colour, lw=1.6, marker="o", ms=3.4,
                mec="white", mew=0.6, solid_capstyle="round", zorder=3, clip_on=False)
        ends.append([float(d[col].iloc[-1]), colour])
    # value at 100 a group, beside each line end; keep labels a line-height apart
    gap = ymax * 0.085
    order = sorted(range(3), key=lambda i: ends[i][0])
    ys = [ends[i][0] for i in order]
    for i in range(1, 3):
        if ys[i] - ys[i - 1] < gap:
            ys[i] = ys[i - 1] + gap
    for y, i in zip(ys, order):
        v = ends[i][0]
        ax.annotate(f"{v:.1f}%" if v < 10 else f"{v:.0f}%", (100, y),
                    xytext=(5, 0), textcoords="offset points",
                    va="center", ha="left", fontsize=10.5, color=INK, annotation_clip=False)
    ax.text(0, 1.19, title, transform=ax.transAxes, fontsize=11, color=INK, va="bottom")
    ax.text(0, 1.07, sub, transform=ax.transAxes, fontsize=9.2, color=MUTED, va="bottom")

axes[1].set_xlabel("Samples in each group", fontsize=10.5, labelpad=6)
fig.text(0.02, 0.965, "How often each test finds a significant difference (p < 0.05)",
         fontsize=14, color=INK, va="top")
fig.legend(handles=[Line2D([], [], color=c, lw=1.6, marker="o", ms=3.4, mec="white", mew=0.6, label=l)
                    for _, l, c in SERIES],
           loc="upper left", bbox_to_anchor=(0.012, 0.915), ncol=3, frameon=False,
           fontsize=10.5, handlelength=1.6, columnspacing=1.6, labelcolor=INK)
nsim = int(df.nsim.iloc[0])
fig.text(0.02, 0.03,
         f"Dashed line: the 5% a test should give when there is nothing to find. {nsim:,} simulated experiments per point,\n"
         "drawn from the published counts of Cheval et al. (2020) and Diao et al. (2018).",
         fontsize=8.8, color=MUTED, va="bottom", linespacing=1.35)
fig.savefig(out, facecolor="white")
print("wrote", out)
