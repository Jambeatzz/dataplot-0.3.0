# dataplot  v0.3.0

Data analysis & plotting framework — CLI, Python API, and Streamlit UI in one package.

---

## Installation

```bash
# from local file (basis)
pip install dataplot_framework.tar.gz

# with Streamlit UI
pip install "dataplot_framework.tar.gz[app]"

# from GitHub
pip install "git+https://github.com/YOU/dataplot.git[app]"

# editable (development)
git clone https://github.com/YOU/dataplot.git
cd dataplot
pip install -e ".[app]"
```

---

## Commands

```bash
dataplot app                               # Streamlit UI starten
dataplot data.csv                          # interaktiver Wizard
dataplot data.csv -c config.yaml           # gespeicherte Config nutzen
dataplot data.csv -c config.yaml -s out.png
dataplot data.csv --stats                  # Statistik
dataplot data.csv --anomaly zscore         # Anomalie-Erkennung
dataplot data.csv --fft                    # Frequenzspektrum
dataplot data.csv --correlate              # Korrelations-Heatmap
dataplot data.csv --report                 # PDF-Bericht
dataplot --info                            # Dokumentation
dataplot --info anomaly                    # bestimmter Abschnitt
dataplot app --port 8888                   # anderen Port nutzen
```

---

## Python API

```python
from dataplot import plot
from dataplot.config import PlotConfig, SeriesConfig

cfg = PlotConfig(
    x_column="time", y_label="Speed (m/s)", style="science",
    series=[
        SeriesConfig(column="speed", transform="moving_average",
                     transform_params={"window": 7}),
        SeriesConfig(column="temp", axis="y2"),
    ]
)
plot("data.csv", config=cfg, save="out.png")

# Anomalie-Erkennung
from dataplot.anomaly import detect
r = detect("sensors.csv", columns=["pressure","temp"], method="isolation_forest")
r.summary(); r.plot(); r.to_csv("flagged.csv"); r.report("report.pdf")

# Analyse
from dataplot.analysis import statistics, trend, peaks, fft, correlate, compare, batch
statistics("data.csv")
trend("data.csv", "time", "speed", mode="linear")
compare(["run1.csv","run2.csv"], x="time", y="speed")
batch("data/*.csv", config=cfg, save_dir="plots/")

# Doku im Terminal
import dataplot; dataplot.info()
```

---

## Plot-Typen
`line` · `scatter` · `bar` · `area` · `step` · `histogram` · `boxplot` · `violin` · `heatmap` · `polar` · `fft` · `subplot`

## Styles
`clean` · `dark` · `science` · `pastel` · `high_contrast` · `minimal`

## Transforms
`normalize` · `standardize` · `log` · `log10` · `relative` · `percent_change` · `cumulative` · `moving_average` · `seconds_to_min` · `min_to_seconds` · `invert` · `abs` · `diff`

## Anomalie-Methoden
`zscore` · `iqr` · `threshold` · `rolling_std` · `isolation_forest` · `lof` · `dbscan`

---

## Struktur

```
dataplot/
├── dataplot/
│   ├── cli.py          alle Commands + App-Launcher
│   ├── app/app.py      Streamlit UI
│   ├── config.py       PlotConfig + SeriesConfig
│   ├── io/             CSV / Excel / Numbers
│   ├── transform/      13 Transforms + @register
│   ├── dialog/         interaktiver Wizard
│   ├── plot/           Backends (matplotlib, plotly)
│   ├── anomaly/        7 Erkennungsmethoden
│   ├── analysis/       Statistik, Trend, FFT, Peaks, Compare, Batch
│   ├── report/         PDF-Generator
│   └── info/           Rich Terminal-Doku
├── tests/
├── examples/
└── pyproject.toml
```

---

## License
MIT
