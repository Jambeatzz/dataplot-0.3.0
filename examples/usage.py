# dataplot – example usage
# Run cell by cell in Jupyter, or as a plain Python script.

# ── 0. install (first time) ──────────────────────────────────────────────────
# pip install -e ".[plotly]"          # editable install from repo root

# ── 1. start the interactive wizard ─────────────────────────────────────────
from dataplot import plot

# Launches the step-by-step dialog; saves the config when done.
plot("your_data.csv")


# ── 2. skip the wizard – build config in code ────────────────────────────────
from dataplot import plot
from dataplot.config import PlotConfig, SeriesConfig

cfg = PlotConfig(
    x_column="time_s",
    x_label="Time (s)",
    y_label="Speed (m/s)",
    title="Velocity over time",
    style="science",
    plot_type="line",
    backend="matplotlib",
    series=[
        SeriesConfig(column="speed_raw",  label="Raw",      transform=None),
        SeriesConfig(column="speed_filt", label="Filtered", transform="moving_average",
                     transform_params={"window": 10}, linewidth=2.0),
    ],
)
plot("your_data.csv", config=cfg, save="velocity.png")


# ── 3. load config from YAML and plot interactively with Plotly ──────────────
from dataplot import interactive_plot

interactive_plot("your_data.csv", config="plot_config.yaml")


# ── 4. apply transforms manually ────────────────────────────────────────────
from dataplot.io.loader import load_data
from dataplot.transform.transforms import apply, available

df = load_data("your_data.csv")
print("Available transforms:", available())

df["speed_norm"] = apply(df["speed_raw"], "normalize")
df["speed_rel"]  = apply(df["speed_raw"], "relative")
df["speed_ma"]   = apply(df["speed_raw"], "moving_average", {"window": 5})


# ── 5. save / load config ────────────────────────────────────────────────────
cfg.save("my_analysis.yaml")    # save
cfg.save("my_analysis.json")    # or JSON

from dataplot.config import PlotConfig
cfg2 = PlotConfig.from_file("my_analysis.yaml")


# ── 6. CLI usage (terminal) ──────────────────────────────────────────────────
# dataplot data.csv                              # wizard
# dataplot data.csv --config my_analysis.yaml   # replay
# dataplot data.csv --backend plotly --save out.html
