"""Compara la predicción del notebook con lo que pasó en la carrera y dibuja las figuras del README.

Uso: python tools/compare_with_race.py
Lee results/*.csv (predicciones sacadas de las salidas del notebook y el resultado real)
y escribe figures/*_en.png y figures/*_es.png.

El resultado real (results/actual_race.csv) tiene la clasificación (quali, de Jolpica), la grilla de
largada después de las penalizaciones (grid, según Sky Sports) y la llegada oficial de formula1.com;
los que no terminaron quedan en el orden oficial. El modelo predice la clasificación, así que la
grilla predicha se compara con `quali`, no con `grid`.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
RES, FIG = ROOT / "results", ROOT / "figures"

PRED_C, REAL_C, RANGE_C, NEUTRAL = "#1f5fa8", "#e4572e", "#c9d8ec", "#8a8f98"

TXT = {
    "en": dict(range="80% range predicted by the model", pred="predicted finish", real="actual finish",
               xl="finishing position", title="Las Vegas GP 2026: prediction vs. race",
               dnf="did not finish", dns="did not start",
               sq_title="Start quality before Las Vegas", sq_x="better start than this % of drivers starting from the same slot"),
    "es": dict(range="rango del 80% del modelo", pred="llegada predicha", real="llegada real",
               xl="posición de llegada", title="GP de Las Vegas 2026: predicción vs. carrera",
               dnf="abandonó", dns="no largó",
               sq_title="Calidad de largada antes de Las Vegas", sq_x="larga mejor que este % de los que salen desde su misma casilla"),
}


def load():
    pred = pd.read_csv(RES / "predicted_finish.csv")
    grid = pd.read_csv(RES / "predicted_grid.csv")[["driver", "pred_grid"]]
    real = pd.read_csv(RES / "actual_race.csv")
    d = pred.drop(columns="pred_grid").merge(grid, on="driver").merge(real, on="driver")
    assert len(d) == 22
    return d


def metrics(d):
    m = {
        "quali_mae": (d["pred_grid"] - d["quali"]).abs().mean(),
        "quali_rho": spearmanr(d["pred_grid"], d["quali"])[0],
        "quali_top3_hit": len(set(d.nsmallest(3, "pred_grid")["driver"]) & set(d.nsmallest(3, "quali")["driver"])),
        "finish_mae": (d["pred_finish"] - d["finish"]).abs().mean(),
        "finish_rho": spearmanr(d["pred_finish"], d["finish"])[0],
        "as_started_mae": (d["grid"] - d["finish"]).abs().mean(),
        "as_started_rho": spearmanr(d["grid"], d["finish"])[0],
        "in_range80": ((d["finish"] >= d["range80_lo"]) & (d["finish"] <= d["range80_hi"])).mean(),
        "top10_overlap": len(set(d.nsmallest(10, "pred_finish")["driver"]) & set(d.nsmallest(10, "finish")["driver"])),
    }
    return m


def fig_prediction_vs_race(d, lang):
    t = TXT[lang]
    d = d.sort_values("pred_finish").reset_index(drop=True)
    y = np.arange(len(d))[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 8), dpi=110)
    ax.barh(y, d["range80_hi"] - d["range80_lo"] + 0.8, left=d["range80_lo"] - 0.4, height=0.55,
            color=RANGE_C, label=t["range"], zorder=1)
    for yi, p, r in zip(y, d["pred_finish"], d["finish"]):
        ax.plot([p, r], [yi, yi], color=NEUTRAL, lw=1.2, zorder=2)
    ax.scatter(d["pred_finish"], y, s=60, facecolor="white", edgecolor=PRED_C, lw=2, label=t["pred"], zorder=3)
    ax.scatter(d["finish"], y, s=60, marker="D", color=REAL_C, label=t["real"], zorder=4)
    labels = []
    for _, r in d.iterrows():
        extra = {"DNS": f"  ({t['dns']})", "DNF": f"  ({t['dnf']})"}.get(r["status"].split()[0], "")
        labels.append(f"{r['driver']}{extra}")
    ax.set_yticks(y, labels)
    ax.set_xticks(range(1, 23))
    ax.set_xlim(0.3, 22.7)
    ax.set_xlabel(t["xl"])
    ax.set_title(t["title"], loc="left", fontweight="bold")
    ax.grid(axis="x", alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=3, frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / f"prediction_vs_race_{lang}.png")
    plt.close(fig)


def fig_start_quality(lang):
    t = TXT[lang]
    s = pd.read_csv(RES / "predicted_lap1.csv").sort_values("start_quality")
    fig, ax = plt.subplots(figsize=(7, 6.5), dpi=110)
    ax.barh(s["driver"], 100 * s["start_quality"], color=PRED_C, height=0.7)
    ax.axvline(50, color="black", lw=1, ls="--")
    for i, q in enumerate(s["start_quality"]):
        ax.text(100 * q + 0.5, i, f"{100 * q:.0f}%", va="center", fontsize=8)
    ax.set_xlim(25, 70)
    ax.set_xlabel(t["sq_x"], fontsize=9)
    ax.set_title(t["sq_title"], loc="left", fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG / f"start_quality_{lang}.png")
    plt.close(fig)


if __name__ == "__main__":
    d = load()
    for k, v in metrics(d).items():
        print(f"{k:16s} {v:.3f}" if isinstance(v, float) else f"{k:16s} {v}")
    outside = d[(d["finish"] < d["range80_lo"]) | (d["finish"] > d["range80_hi"])]["driver"].tolist()
    print("outside the 80% range:", ", ".join(outside))
    for lang in TXT:
        fig_prediction_vs_race(d, lang)
        fig_start_quality(lang)
