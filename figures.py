"""Draws the three figures from results/ (run analysis.py first)."""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import analysis as A

t = pd.read_csv("results/night_results.csv")
os.makedirs("figures", exist_ok=True)
C = {"New Year": "#1f4e99", "July 4": "#c45a00"}
M = {"New Year": "o", "July 4": "s"}

def save(f, name):
    f.tight_layout(); f.savefig(f"figures/{name}", dpi=300); plt.close(f)

_, by = A.nights()
f, axes = plt.subplots(1, 2, figsize=(7.2, 3), sharey=True)
for ax, (kind, ((m, d), (bm, b0), (_, b1))) in zip(axes, A.HOLIDAYS.items()):
    curves = []
    for year in A.YEARS:
        ex = []
        for s in by[(by.holiday == kind) & (by.year == year)].site:
            x = A.sites[s]
            obs = x.reindex(pd.date_range(pd.Timestamp(year, m, d, 18), periods=24, freq="h"))
            base = x[pd.Timestamp(year, bm, b0): pd.Timestamp(year, bm, b1, 23)]
            ex.append(obs.to_numpy() - base.groupby(base.index.hour).median().reindex(obs.index.hour).to_numpy())
        curves.append(np.nanmedian(ex, axis=0))
        ax.plot(curves[-1], color=C[kind], alpha=0.3, lw=0.8)
    ax.plot(np.nanmedian(curves, axis=0), color="black", lw=2)
    ax.set_title(kind); ax.set_xticks(range(0, 25, 6), ["6pm", "12am", "6am", "12pm", "6pm"])
axes[0].set_ylabel("PM2.5 above normal (µg/m³)")
for ax in axes:
    ax.set_xlabel("Time of day")
save(f, "fig1_excess_by_hour.png")

f, axes = plt.subplots(2, 1, figsize=(7.2, 4.5), sharex=True)
for kind, g in t.groupby("holiday"):
    axes[0].plot(g.year, g.hours, M[kind] + "-", color=C[kind], label=kind)
    axes[1].plot(g.year, g.peak, M[kind] + "-", color=C[kind])
axes[0].set_ylabel("Hours back to normal"); axes[1].set_ylabel("Peak above normal (µg/m³)")
axes[1].set_xlabel("Year")
axes[0].legend(frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
save(f, "fig2_hours_by_year.png")

f, ax = plt.subplots(figsize=(5, 3.5))
for kind, g in t.groupby("holiday"):
    ax.plot(g.wind * 0.514444, g.hours, M[kind], color=C[kind], label=kind)
ax.set_xlabel("Mean wind speed, 6 h after peak (m/s)"); ax.set_ylabel("Hours back to normal")
ax.legend(frameon=False)
save(f, "fig3_hours_vs_wind.png")
