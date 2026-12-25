"""Skor indikator SDGs per provinsi: normalisasi ke target 2030 dan SDG Index komposit."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KOLOM = ["province", "goal_number", "goal_name", "indicator", "unit", "arah", "value", "target_2030"]


def load_sdgs(path=ROOT / "data/sdgs_indicators.csv"):
    df = pd.read_csv(path)
    for c in KOLOM:
        if c not in df.columns:
            raise ValueError(f"kolom {c} tidak ditemukan")
    return df


def indicator_score(row):
    v, t, arah = float(row["value"]), float(row["target_2030"]), row["arah"]
    if pd.isna(v) or t <= 0:
        return np.nan
    score = (v / t) * 100 if arah == "naik" else (t / max(v, 1e-9)) * 100
    return float(np.clip(score, 0, 100))


def score_table(df=None, year=None):
    df = load_sdgs() if df is None else df
    year = int(df["year"].max()) if year is None else year
    f = df[df["year"] == year].copy()
    f["skor"] = f.apply(indicator_score, axis=1)
    goal = f.groupby(["province", "goal_number", "goal_name"], as_index=False)["skor"].mean()
    goal["skor"] = goal["skor"].round(1)
    index = goal.groupby("province")["skor"].mean().round(2).reset_index().rename(columns={"skor": "sdg_index"})
    index["peringkat"] = index["sdg_index"].rank(ascending=False, method="min").astype(int)
    index = index.sort_values("sdg_index", ascending=False).reset_index(drop=True)
    return {"tahun": year, "indikator": f, "per_goal": goal, "index": index}


def trend(df=None):
    df = load_sdgs() if df is None else df
    rows = []
    for year, g in df.groupby("year"):
        g = g.copy(); g["skor"] = g.apply(indicator_score, axis=1)
        gm = g.groupby(["province", "goal_number"])["skor"].mean().groupby("province").mean()
        for prov, val in gm.items():
            rows.append({"year": int(year), "province": prov, "sdg_index": round(float(val), 2)})
    return pd.DataFrame(rows)


def lowest_goals(df=None, year=None, province=None, top=5):
    df = load_sdgs() if df is None else df
    year = int(df["year"].max()) if year is None else year
    f = df[df["year"] == year].copy(); f["skor"] = f.apply(indicator_score, axis=1)
    if province:
        f = f[f["province"] == province]
    g = f.groupby(["goal_number", "goal_name"], as_index=False)["skor"].mean().sort_values("skor")
    return g.head(top).round(1)


if __name__ == "__main__":
    t = score_table()
    print("tahun:", t["tahun"], "| SDG Index per provinsi:")
    print(t["index"].to_string(index=False))
    print("goal terendah nasional:", lowest_goals()["goal_name"].tolist())
