"""
dataplot – command-line interface

USAGE
─────
  dataplot app                             start the Streamlit UI
  dataplot data.csv                        interactive wizard
  dataplot data.csv -c config.yaml         use saved config
  dataplot data.csv -c cfg.yaml -s out.png save plot
  dataplot data.csv --stats                statistics summary
  dataplot data.csv --anomaly zscore       anomaly detection
  dataplot data.csv --fft                  frequency spectrum
  dataplot data.csv --correlate            correlation heatmap
  dataplot data.csv --report               generate PDF report
  dataplot --info                          full documentation
  dataplot --info anomaly                  specific section
"""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(
        prog="dataplot",
        description="dataplot – data analysis & plotting framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    parser.add_argument("source", nargs="?",
        help="'app' to launch the UI, or path to data file (CSV/Excel/Numbers)")
    parser.add_argument("-c", "--config",   default=None, help="YAML/JSON config file")
    parser.add_argument("-b", "--backend",  choices=["matplotlib","plotly"], default="matplotlib")
    parser.add_argument("-s", "--save",     default=None, help="Output path (.png .pdf .html)")
    parser.add_argument("--port",           type=int, default=8501, help="UI port (default 8501)")
    parser.add_argument("--stats",          action="store_true")
    parser.add_argument("--anomaly",        default=None, metavar="METHOD")
    parser.add_argument("--columns",        nargs="+", default=None)
    parser.add_argument("--threshold",      type=float, default=3.0)
    parser.add_argument("--fft",            action="store_true")
    parser.add_argument("--correlate",      action="store_true")
    parser.add_argument("--report",         action="store_true")
    parser.add_argument("--info",           nargs="?", const="all", metavar="SECTION")

    args = parser.parse_args()

    # ── docs ──────────────────────────────────────────────────────────────────
    if args.info is not None:
        from dataplot.info.docs import show
        show(args.info)
        return

    # ── app ───────────────────────────────────────────────────────────────────
    if args.source == "app" or args.source is None and _no_flags(args):
        _launch_app(args.port)
        return

    if not args.source:
        parser.print_help()
        return

    # ── file-based commands ───────────────────────────────────────────────────
    from dataplot.io.loader import load_data
    df = load_data(args.source)

    if args.stats:
        from dataplot.analysis.functions import statistics
        statistics(df, columns=args.columns)
        return

    if args.anomaly:
        from dataplot.anomaly import detect
        cols = args.columns or list(df.select_dtypes("number").columns)
        result = detect(df, columns=cols, method=args.anomaly, threshold=args.threshold)
        result.summary()
        result.plot(save=args.save)
        if args.report:
            result.report(args.save or "anomaly_report.pdf")
        return

    if args.fft:
        from dataplot.analysis.functions import fft
        cols = args.columns or list(df.select_dtypes("number").columns)
        for col in cols:
            fft(df, y_column=col, save=args.save)
        return

    if args.correlate:
        from dataplot.analysis.functions import correlate
        correlate(df, columns=args.columns, save=args.save)
        return

    if args.report:
        from dataplot.report import generate_report
        from dataplot.config import PlotConfig
        cfg = PlotConfig.from_file(args.config) if args.config else None
        generate_report(df, config=cfg, save=args.save or "report.pdf")
        return

    from dataplot import plot
    plot(args.source, config=args.config, save=args.save, backend=args.backend)


# ── app launcher ──────────────────────────────────────────────────────────────

def _launch_app(port: int = 8501):
    try:
        import streamlit  # noqa – just check it's installed
    except ImportError:
        print("\n  streamlit is not installed.")
        print("  Install it with:  pip install streamlit\n")
        sys.exit(1)

    import subprocess
    from pathlib import Path

    app_path = Path(__file__).parent / "app" / "app.py"
    if not app_path.exists():
        print(f"  ERROR: app not found at {app_path}")
        sys.exit(1)

    print(f"\n  dataplot UI  →  http://localhost:{port}")
    print("  Stop with Ctrl+C\n")

    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        str(app_path),
        "--server.port", str(port),
        "--server.headless", "false",
        "--browser.gatherUsageStats", "false",
        "--theme.base", "dark",
        "--theme.backgroundColor", "#0e1210",
        "--theme.secondaryBackgroundColor", "#141a16",
        "--theme.primaryColor", "#3ddc84",
        "--theme.textColor", "#d4e8dc",
    ], check=False)


def _no_flags(args) -> bool:
    """True when no meaningful flag was passed – bare 'dataplot' → open app."""
    return not any([args.info, args.stats, args.anomaly,
                    args.fft, args.correlate, args.report,
                    args.config, args.save])


if __name__ == "__main__":
    main()
