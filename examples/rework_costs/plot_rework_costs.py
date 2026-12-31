"""Draws the chart for the results of rework_costs.py.

Usage: python plot_rework_costs.py results.csv chart.png
"""
import csv
import statistics
import sys
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

data = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    # The chart shows the base defect rate only
    if r["aging"] == "all" and float(r["rate_scale"]) == 1:
        key = r["team"], int(r["batch"]), float(r["factor"])
        data[key].append(int(r["effort"]))
sizes = [1, 10, 20, 60]
colors = {0: "#8a8a8a", 0.05: "#75aeee", 0.1: "#0d3f7d"}
fig, axes = plt.subplots(1, 2, figsize=(10, 4.9), sharey=True)
for ax, team, title in zip(axes, ("fixed", "flexible"), (
        "Festes Team (2 Spec, 4 Dev, 4 Test, 2 Rollout)",
        "Flexibles Team (12 Personen, jeder kann alles)")):
    for f, c in colors.items():
        y = [statistics.mean(data[team, s, f]) for s in sizes]
        ax.plot(range(4), y, color=c, lw=2, marker="o", ms=7, mec="white",
                mew=1.5, ls="--" if f == 0 else "-", clip_on=False,
                label=("Faktor 0 (Kontrolle)" if f == 0 else
                       f"Faktor {f:g}".replace(".", ",")))
        ax.annotate(f"{y[-1]:.0f}", (3, y[-1]), xytext=(9, 0), va="center",
                    textcoords="offset points", color="#191919", fontsize=10)
    ax.set_title(title, loc="left", fontsize=10.5, color="#191919")
    ax.set_xticks(range(4), ["1\n(Fluss)", "10\n(Sprint)", "20\n(Release)",
                             "60\n(ganzes Projekt)"])
    ax.set_xlabel("Storys pro Batch", color="#666666")
    ax.set_ylim(0, 900)
    ax.set_xlim(-0.2, 3.3)
    ax.grid(axis="y", color="#e7e7e7", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors="#666666", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].set_ylabel("Gesamtaufwand in Personentagen", color="#666666")
fig.suptitle("Je größer der Batch, desto teurer der Rework", x=0.012, y=0.985,
             ha="left", fontsize=14, fontweight="bold", color="#191919")
fig.text(0.012, 0.895, "Gleiche Arbeit (360 Personentage) und gleiche Fehler, "
         "Mittelwerte. Faktor = Mehraufwand je Phase und Tag "
         "Fehleralter.", color="#666666", fontsize=10)
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.005, 0.885),
           ncol=4, frameon=False, labelcolor="#666666")
fig.tight_layout(rect=(0, 0, 1, 0.84))
fig.savefig(sys.argv[2], dpi=200, facecolor="white")
