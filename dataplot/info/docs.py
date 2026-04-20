"""
dataplot.info – vollständige Dokumentation im Terminal via Rich.
Aufruf: dataplot.info() oder CLI: dataplot --info
"""

from __future__ import annotations

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.columns import Columns
    from rich.text import Text
    from rich import box
    from rich.rule import Rule
    from rich.syntax import Syntax
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

from ..transform.transforms import DESCRIPTIONS as TRANSFORM_DESC

console = Console() if HAS_RICH else None


# ── public entry point ────────────────────────────────────────────────────────

def show(topic: str = "all") -> None:
    """
    Print the full dataplot documentation to the terminal.

    Parameters
    ----------
    topic : "all" | "quickstart" | "transforms" | "styles" |
            "plot_types" | "anomaly" | "analysis" | "cli" | "config"
    """
    if not HAS_RICH:
        _fallback()
        return

    topic = topic.lower()
    dispatch = {
        "all":        _all,
        "quickstart": _quickstart,
        "transforms": _transforms,
        "styles":     _styles,
        "plot_types": _plot_types,
        "anomaly":    _anomaly,
        "analysis":   _analysis,
        "cli":        _cli,
        "config":     _config,
    }
    fn = dispatch.get(topic, _all)
    fn()


# ── sections ──────────────────────────────────────────────────────────────────

def _all():
    _header()
    _quickstart()
    _plot_types()
    _transforms()
    _styles()
    _anomaly()
    _analysis()
    _config()
    _cli()
    _footer()


def _header():
    console.print()
    console.print(Panel.fit(
        "[bold cyan]dataplot[/bold cyan]  [dim]v0.2.0[/dim]\n"
        "[white]A flexible data analysis & plotting framework[/white]\n"
        "[dim]CSV · Excel · Apple Numbers · Matplotlib · Plotly[/dim]",
        border_style="cyan",
        padding=(1, 4),
    ))


def _quickstart():
    console.print(Rule("[bold yellow]Quick Start[/bold yellow]", style="yellow"))
    console.print()

    examples = [
        ("Interactive wizard", "from dataplot import plot\nplot('data.csv')"),
        ("Config in code",
         "from dataplot import plot\n"
         "from dataplot.config import PlotConfig, SeriesConfig\n\n"
         "cfg = PlotConfig(\n"
         "    x_column='time',\n"
         "    y_label='Speed (m/s)',\n"
         "    style='science',\n"
         "    series=[SeriesConfig(column='speed', transform='normalize')]\n"
         ")\nplot('data.csv', config=cfg, save='out.png')"),
        ("Replay saved config", "plot('data.csv', config='my_config.yaml')"),
        ("Interactive / Plotly",
         "from dataplot import interactive_plot\n"
         "interactive_plot('data.csv', config='my_config.yaml')"),
        ("Anomaly detection",
         "from dataplot.anomaly import detect\n"
         "result = detect('sensor_data.csv', columns=['pressure','temp'])\n"
         "result.plot()\nresult.report()"),
        ("Compare files",
         "from dataplot import compare\n"
         "compare(['run1.csv','run2.csv'], x='time', y='speed')"),
        ("Batch mode",
         "from dataplot import batch\n"
         "batch('data/*.csv', config='cfg.yaml', save_dir='plots/')"),
        ("Full info",
         "import dataplot\ndataplot.info()          # all docs\n"
         "dataplot.info('anomaly') # specific section"),
    ]

    for title, code in examples:
        console.print(f"  [bold green]▸ {title}[/bold green]")
        console.print(Syntax(code, "python", theme="monokai", background_color="default", indent_guides=False))
        console.print()


def _plot_types():
    console.print(Rule("[bold yellow]Plot Types[/bold yellow]", style="yellow"))
    console.print()
    t = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    t.add_column("Type", style="bold white", width=14)
    t.add_column("Description", style="white")
    t.add_column("Best for", style="dim")
    rows = [
        ("line",      "Connected line through data points",        "Time series, continuous measurements"),
        ("scatter",   "Individual data points",                     "Correlations, distributions"),
        ("bar",       "Vertical bars",                              "Categorical comparisons, histograms"),
        ("area",      "Filled area under line",                     "Cumulative values, stacked data"),
        ("step",      "Staircase line",                             "Digital signals, state changes"),
        ("histogram", "Distribution of a single column",           "Statistical overviews"),
        ("boxplot",   "Median, quartiles, outliers per group",      "Statistical comparisons"),
        ("violin",    "Like boxplot + kernel density shape",        "Distribution shape comparison"),
        ("heatmap",   "Color-coded 2D matrix",                     "Correlations, feature matrices"),
        ("polar",     "Radial / angle-based plot",                  "Wind direction, cyclic data"),
        ("fft",       "Frequency spectrum via Fast Fourier Transform", "Vibration, acoustic, signal data"),
        ("subplot",   "Multiple panels in one figure",             "Side-by-side comparisons"),
    ]
    for r in rows:
        t.add_row(*r)
    console.print(t)
    console.print()


def _transforms():
    console.print(Rule("[bold yellow]Transforms[/bold yellow]", style="yellow"))
    console.print()
    t = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    t.add_column("Name", style="bold white", width=20)
    t.add_column("Formula / Description", style="white")
    t.add_column("Parameters", style="dim")
    param_map = {
        "moving_average": "window=5",
        "log":            "base=e",
        "diff":           "periods=1",
    }
    for name, desc in TRANSFORM_DESC.items():
        t.add_row(name, desc, param_map.get(name, "—"))
    console.print(t)
    console.print()

    console.print("  [bold green]Add a custom transform:[/bold green]")
    console.print(Syntax(
        "from dataplot.transform.transforms import register\nimport pandas as pd\n\n"
        "@register('my_transform')\ndef my_transform(s: pd.Series, factor: float = 2.0) -> pd.Series:\n"
        "    return s * factor",
        "python", theme="monokai", background_color="default"
    ))
    console.print()


def _styles():
    console.print(Rule("[bold yellow]Styles[/bold yellow]", style="yellow"))
    console.print()
    rows = [
        ("clean",         "White bg, thin grid",             "Default – works everywhere"),
        ("dark",          "Dark bg, bright lines",           "Presentations, dashboards"),
        ("science",       "Minimal, serif, publication-ready", "Papers, reports"),
        ("pastel",        "Soft muted palette",              "Infographics, overviews"),
        ("high_contrast", "Bold colors, thick lines",        "Colorblind-safe, projectors"),
        ("minimal",       "No grid, no box, very sparse",    "Inline figures, talks"),
    ]
    t = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    t.add_column("Style", style="bold white", width=16)
    t.add_column("Description", style="white")
    t.add_column("Best for", style="dim")
    for r in rows:
        t.add_row(*r)
    console.print(t)
    console.print()


def _anomaly():
    console.print(Rule("[bold yellow]Anomaly Detection[/bold yellow]", style="yellow"))
    console.print()
    console.print(Panel(
        "[white]Detect high/low anomalies and unusual patterns in sensor or measurement data.\n"
        "Works on 1D up to multi-dimensional datasets. Useful for leak detection,\n"
        "equipment monitoring, quality control, and threshold analysis.[/white]",
        border_style="magenta", padding=(0, 2)
    ))
    console.print()

    t = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    t.add_column("Method", style="bold white", width=18)
    t.add_column("Description", style="white")
    t.add_column("Multidimensional", style="dim", justify="center")
    rows = [
        ("zscore",       "Flag values beyond N standard deviations",       "✓"),
        ("iqr",          "Interquartile range fence (1.5× IQR rule)",       "✓"),
        ("threshold",    "Fixed high/low limits (manual or auto)",          "✓"),
        ("rolling_std",  "Local volatility – flags sudden spikes",          "✓"),
        ("isolation_forest", "ML-based – finds outliers in feature space",  "✓ multi"),
        ("lof",          "Local Outlier Factor – density-based clustering", "✓ multi"),
        ("dbscan",       "Cluster-based – anomalies = unclustered points",  "✓ multi"),
    ]
    for r in rows:
        t.add_row(*r)
    console.print(t)
    console.print()

    console.print("  [bold green]Usage examples:[/bold green]")
    console.print(Syntax(
        "from dataplot.anomaly import detect\n\n"
        "# single column, z-score method\n"
        "r = detect('sensors.csv', columns=['pressure'], method='zscore', threshold=3.0)\n\n"
        "# multi-column, ML-based\n"
        "r = detect('sensors.csv', columns=['pressure','temp','flow'],\n"
        "           method='isolation_forest', contamination=0.05)\n\n"
        "r.summary()    # print statistics\n"
        "r.plot()       # visualise anomalies\n"
        "r.report()     # export PDF report\n"
        "r.to_csv('anomalies.csv')   # export flagged rows",
        "python", theme="monokai", background_color="default"
    ))
    console.print()


def _analysis():
    console.print(Rule("[bold yellow]Analysis Features[/bold yellow]", style="yellow"))
    console.print()
    rows = [
        ("statistics()",    "Per-series min/max/mean/std/median summary"),
        ("trend()",         "Linear/polynomial/exponential regression + R²"),
        ("peaks()",         "Automatic peak detection with prominence threshold"),
        ("fft()",           "Fast Fourier Transform – frequency spectrum"),
        ("compare()",       "Overlay multiple CSV files in one plot"),
        ("batch()",         "Apply one config to many files at once"),
        ("correlate()",     "Correlation matrix heatmap between all columns"),
        ("report()",        "Auto-generate PDF: plots + statistics + anomalies"),
    ]
    t = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    t.add_column("Function", style="bold white", width=18)
    t.add_column("Description", style="white")
    for r in rows:
        t.add_row(*r)
    console.print(t)
    console.print()


def _config():
    console.print(Rule("[bold yellow]PlotConfig Reference[/bold yellow]", style="yellow"))
    console.print()
    t = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    t.add_column("Field", style="bold white", width=20)
    t.add_column("Type", style="cyan", width=14)
    t.add_column("Default", style="dim", width=14)
    t.add_column("Description", style="white")
    rows = [
        ("x_column",       "str",       '""',           "Column to use as X axis"),
        ("x_label",        "str|None",  "None",         "X axis label (None = column name)"),
        ("y_label",        "str|None",  "None",         "Primary Y axis label"),
        ("y2_label",       "str|None",  "None",         "Secondary Y axis label"),
        ("title",          "str|None",  "None",         "Plot title"),
        ("plot_type",      "str",       '"line"',        "line|scatter|bar|area|step|…"),
        ("style",          "str",       '"clean"',       "See styles section"),
        ("backend",        "str",       '"matplotlib"', "matplotlib|plotly"),
        ("figure_size",    "tuple",     "(10, 5)",      "Width × height in inches"),
        ("dpi",            "int",       "150",          "Resolution for PNG/PDF export"),
        ("grid",           "bool",      "True",         "Show grid lines"),
        ("legend",         "bool",      "True",         "Show legend"),
        ("legend_position","str",       '"best"',        "best|upper left|lower right|…"),
        ("series",         "list",      "[]",           "List of SeriesConfig objects"),
    ]
    for r in rows:
        t.add_row(*r)
    console.print(t)
    console.print()

    console.print("  [bold cyan]SeriesConfig fields:[/bold cyan]")
    t2 = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    t2.add_column("Field", style="bold white", width=20)
    t2.add_column("Type", style="cyan", width=14)
    t2.add_column("Default", style="dim", width=10)
    t2.add_column("Description", style="white")
    rows2 = [
        ("column",           "str",      "—",        "DataFrame column name"),
        ("label",            "str|None", "None",     "Legend label"),
        ("axis",             "str",      '"y"',       "y or y2 (secondary)"),
        ("transform",        "str|None", "None",     "Transform name (see transforms)"),
        ("transform_params", "dict",     "{}",       "Keyword args for the transform"),
        ("color",            "str|None", "None",     "Hex color, e.g. '#2563EB'"),
        ("marker",           "str|None", "None",     "'o', 's', '^', …"),
        ("linewidth",        "float",    "1.5",      "Line thickness"),
        ("alpha",            "float",    "1.0",      "Opacity 0–1"),
    ]
    for r in rows2:
        t2.add_row(*r)
    console.print(t2)
    console.print()


def _cli():
    console.print(Rule("[bold yellow]CLI Reference[/bold yellow]", style="yellow"))
    console.print()
    console.print(Syntax(
        "# Basic usage\n"
        "dataplot data.csv                          # interactive wizard\n"
        "dataplot data.csv -c config.yaml           # use saved config\n"
        "dataplot data.csv -c config.yaml -s out.png\n"
        "dataplot data.csv --backend plotly -s out.html\n\n"
        "# Analysis\n"
        "dataplot data.csv --stats                  # print statistics\n"
        "dataplot data.csv --anomaly zscore         # detect anomalies\n"
        "dataplot data.csv --report                 # generate PDF report\n"
        "dataplot data.csv --fft                    # frequency spectrum\n"
        "dataplot data.csv --correlate              # correlation heatmap\n\n"
        "# Info\n"
        "dataplot --info                            # full documentation\n"
        "dataplot --info anomaly                    # specific section",
        "bash", theme="monokai", background_color="default"
    ))
    console.print()


def _footer():
    console.print(Panel(
        "[dim]dataplot.info('quickstart')   dataplot.info('transforms')   "
        "dataplot.info('anomaly')\n"
        "dataplot.info('styles')       dataplot.info('analysis')     "
        "dataplot.info('cli')[/dim]",
        title="[dim]Sections[/dim]",
        border_style="dim",
        padding=(0, 2),
    ))
    console.print()


# ── fallback (no rich) ────────────────────────────────────────────────────────

def _fallback():
    print("\n" + "=" * 60)
    print("  dataplot v0.2.0 – install 'rich' for formatted docs")
    print("  pip install rich")
    print("=" * 60)
    print("\nQuick start:")
    print("  from dataplot import plot")
    print("  plot('data.csv')   # interactive wizard")
    print()
