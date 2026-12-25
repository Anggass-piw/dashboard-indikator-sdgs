"""Grafik SDG Index: peringkat provinsi, heatmap provinsi x goal, dan struktur goal."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from index_scoring import load_sdgs, score_table

ROOT = Path(__file__).resolve().parents[1]


def save_charts(outdir=ROOT / "assets"):
    outdir = Path(outdir); outdir.mkdir(exist_ok=True)
    t = score_table(); idx = t["index"]; pg = t["per_goal"]
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.5))
    axes[0].barh(idx["province"][::-1], idx["sdg_index"][::-1], color="#1565c0")
    axes[0].set_xlim(0, 100); axes[0].set_title("SDG Index per Provinsi (tahun terbaru)"); axes[0].set_xlabel("SDG Index (0-100)")
    for i, v in enumerate(idx["sdg_index"][::-1]):
        axes[0].text(v + 1, i, f"{v:.1f}", va="center", fontsize=8)
    axes[0].grid(alpha=0.3, axis="x")
    pivot = pg.pivot(index="province", columns="goal_number", values="skor")
    pivot = pivot.loc[idx["province"]]
    im = axes[1].imshow(pivot.to_numpy(), aspect="auto", cmap="RdYlGn", vmin=40, vmax=100)
    axes[1].set_yticks(range(len(pivot.index))); axes[1].set_yticklabels(pivot.index, fontsize=8)
    axes[1].set_xticks(range(len(pivot.columns))); axes[1].set_xticklabels([f"G{c}" for c in pivot.columns], fontsize=8)
    axes[1].set_title("Skor per Goal (1-17) per Provinsi"); plt.colorbar(im, ax=axes[1], label="Skor (0-100)", shrink=0.85)
    fig.suptitle(f"Dashboard Indikator SDGs Indonesia - {t['tahun']}")
    fig.tight_layout(); fig.savefig(outdir / "sdgs_index_heatmap.png", dpi=120); plt.close(fig)
    return outdir / "sdgs_index_heatmap.png"


if __name__ == "__main__":
    p = save_charts()
    t = score_table()
    print("SDG Index rata-rata:", round(float(t["index"]["sdg_index"].mean()), 2), "| provinsi terbaik:", t["index"].iloc[0]["province"], t["index"].iloc[0]["sdg_index"])
    print("grafik:", p)
