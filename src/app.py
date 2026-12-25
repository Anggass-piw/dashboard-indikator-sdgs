"""Dashboard SDGs interaktif (Flask + Plotly)."""
import sys
from pathlib import Path
import plotly.graph_objects as go
from flask import Flask, jsonify, request

sys.path.insert(0, str(Path(__file__).parent))
import index_scoring as sc

ROOT = Path(__file__).resolve().parents[1]
app = Flask(__name__)
_DF = None


def data():
    global _DF
    if _DF is None:
        _DF = sc.load_sdgs()
    return _DF


def _figs(year=None):
    t = sc.score_table(data(), year)
    idx, pg = t["index"], t["per_goal"]
    f1 = go.Figure(go.Bar(x=idx["sdg_index"], y=idx["province"], orientation="h", marker=dict(color=idx["sdg_index"], colorscale="Blues", cmin=0, cmax=100),
                          text=idx["sdg_index"], textposition="outside"))
    f1.update_layout(title=f"SDG Index per Provinsi ({t['tahun']})", xaxis_range=[0, 105], height=460, margin=dict(l=10, r=30, t=50, b=40))
    pivot = pg.pivot(index="province", columns="goal_number", values="skor").loc[idx["province"]]
    f2 = go.Figure(go.Heatmap(z=pivot.to_numpy(), x=[f"Goal {c}" for c in pivot.columns], y=pivot.index, colorscale="RdYlGn", zmin=40, zmax=100,
                              colorbar=dict(title="Skor")))
    f2.update_layout(title="Skor per Goal (1-17) per Provinsi", height=520, margin=dict(l=10, r=10, t=50, b=40))
    tr = sc.trend(data()).pivot(index="year", columns="province", values="sdg_index")
    f3 = go.Figure()
    for prov in tr.columns:
        f3.add_trace(go.Scatter(x=tr.index, y=tr[prov], mode="lines+markers", name=prov))
    f3.update_layout(title="Tren SDG Index 2019-2023", xaxis_title="Tahun", yaxis_title="SDG Index", height=460, margin=dict(l=10, r=10, t=50, b=40))
    return t, f1, f2, f3


@app.get("/api/index")
def api_index():
    t = sc.score_table(data(), request.args.get("tahun", type=int))
    return jsonify({"tahun": t["tahun"], "ranking": t["index"].to_dict("records"),
                    "goal_terendah": sc.lowest_goals(data(), t["tahun"])[["goal_number", "goal_name", "skor"]].to_dict("records")})


@app.get("/")
def index():
    return render_html(request.args.get("tahun", type=int))


def render_html(year=None):
    t, f1, f2, f3 = _figs(year)
    html = f"""<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Dashboard Indikator SDGs</title>
<style>body{{font-family:system-ui,Arial,sans-serif;margin:24px;background:#fafafa}}h1{{font-size:22px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} .full{{grid-column:1/3}} @media(max-width:1000px){{.grid{{grid-template-columns:1fr}}.full{{grid-column:1}}}}</style></head>
<body><h1>Dashboard Indikator SDGs Indonesia - {t['tahun']}</h1><p>SDG Index rata-rata: <b>{t['index']['sdg_index'].mean():.2f}</b> | provinsi teratas: <b>{t['index'].iloc[0]['province']}</b> ({t['index'].iloc[0]['sdg_index']})</p>
<div class="grid"><div>{f1.to_html(full_html=False, include_plotlyjs="cdn")}</div><div>{f2.to_html(full_html=False, include_plotlyjs=False)}</div>
<div class="full">{f3.to_html(full_html=False, include_plotlyjs=False)}</div></div></body></html>"""
    return html


if __name__ == "__main__":
    from goal_charts import save_charts
    df = data(); t = sc.score_table(df)
    html = render_html()
    (ROOT / "assets/dashboard.html").write_text(html)
    png = save_charts()
    print("SDG Index rata-rata:", round(float(t["index"]["sdg_index"].mean()), 2), "| provinsi teratas:", t["index"].iloc[0]["province"], t["index"].iloc[0]["sdg_index"])
    print("goal terendah:", sc.lowest_goals(df)[["goal_name", "skor"]].to_dict("records"))
    print("dashboard:", ROOT / "assets/dashboard.html", "| grafik:", png)
