# dashboard-indikator-sdgs

Dashboard indikator SDGs: skor indikator terhadap target 2030, SDG Index komposit per provinsi, tren 2019-2023, grafik statis, dan dashboard interaktif Flask + Plotly.

## Struktur Proyek

```
dashboard-indikator-sdgs/
├── .gitignore
├── requirements.txt
├── assets/
├── data/
│   ├── sdgs_indicators.csv
├── src/
│   ├── app.py
│   ├── goal_charts.py
│   ├── index_scoring.py
```

## Cara Menjalankan

```bash
pip install -r requirements.txt
python src/index_scoring.py
python src/goal_charts.py
python src/app.py  # demo CLI + ekspor dashboard.html
flask --app src.app run --port 5000  # dashboard
```

Dashboard statis di `assets/dashboard.html`, grafik di `assets/sdgs_index_heatmap.png`.

## Catatan Data

Data di folder `data/` adalah data sintetis/contoh yang dihasilkan dengan seed tetap
agar proyek dapat dijalankan langsung. Ganti dengan data asli (BMKG, BPS, OpenStreetMap,
dsb.) dengan skema kolom yang sama.

## Lisensi

MIT
