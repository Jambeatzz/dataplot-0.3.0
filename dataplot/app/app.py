"""
dataplot-app  –  Streamlit frontend for the dataplot framework.

Run:   streamlit run app.py
"""

import io
import tempfile
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

warnings.filterwarnings("ignore")

# ── page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="dataplot",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── theme / CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500&family=Syne:wght@600;700;800&display=swap');

:root {
  --bg:       #0e1210;
  --bg1:      #141a16;
  --bg2:      #1a2320;
  --green:    #3ddc84;
  --green2:   #2ab86a;
  --green3:   #1a7a46;
  --text:     #d4e8dc;
  --text2:    #8aab94;
  --text3:    #4d7059;
  --border:   #2a3d35;
}

html, body, [class*="css"] {
  font-family: 'JetBrains Mono', monospace !important;
  background-color: #0e1210 !important;
  color: #d4e8dc !important;
}

/* hide streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.2rem 1.8rem 1rem !important; max-width: 100% !important; }

/* sidebar */
section[data-testid="stSidebar"] {
  background: #141a16 !important;
  border-right: 1px solid #2a3d35 !important;
  min-width: 300px !important;
  max-width: 320px !important;
}
section[data-testid="stSidebar"] * { color: #d4e8dc !important; }

/* header bar */
.dp-header {
  display: flex; align-items: center; gap: 12px;
  padding: 0 0 1.1rem;
  border-bottom: 1px solid #2a3d35;
  margin-bottom: 1.2rem;
}
.dp-logo {
  font-family: 'Syne', sans-serif;
  font-weight: 800; font-size: 22px;
  color: #3ddc84; letter-spacing: -0.5px;
}
.dp-version {
  font-size: 10px; color: #4d7059;
  letter-spacing: 0.1em; text-transform: uppercase;
  padding: 3px 8px; border: 1px solid #2a3d35;
  border-radius: 4px;
}

/* section labels */
.dp-section {
  font-size: 9px; letter-spacing: 0.14em;
  text-transform: uppercase; color: #4d7059;
  margin: 1.1rem 0 0.4rem;
}

/* stat cards */
.stat-card {
  background: #141a16; border: 1px solid #2a3d35;
  border-radius: 6px; padding: 10px 16px;
  text-align: center;
}
.stat-val { font-size: 22px; font-weight: 500; color: #3ddc84; }
.stat-lbl { font-size: 9px; letter-spacing: 0.1em; text-transform: uppercase; color: #4d7059; margin-top: 2px; }

/* anomaly summary */
.anom-row {
  display: flex; align-items: center; justify-content: space-between;
  padding: 7px 12px; background: #141a16;
  border: 1px solid #2a3d35; border-radius: 5px; margin-bottom: 5px;
}
.anom-col { color: #3ddc84; font-size: 11px; }
.anom-count { font-size: 13px; font-weight: 500; }
.anom-ok   { color: #3ddc84; }
.anom-warn { color: #d4a832; }
.anom-bad  { color: #e05252; }

/* plot container */
.plot-wrap {
  background: #141a16; border: 1px solid #2a3d35;
  border-radius: 8px; padding: 12px;
}

/* streamlit widget overrides */
.stSelectbox > div > div,
.stMultiSelect > div > div,
.stNumberInput > div > div > input,
.stTextInput > div > div > input {
  background: #1a2320 !important;
  border-color: #2a3d35 !important;
  color: #d4e8dc !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 12px !important;
}
.stButton > button {
  background: #1a7a46 !important;
  border: 1px solid #2ab86a !important;
  color: #3ddc84 !important;
  font-family: 'Syne', sans-serif !important;
  font-weight: 700 !important;
  font-size: 13px !important;
  letter-spacing: 0.05em !important;
  text-transform: uppercase !important;
  border-radius: 6px !important;
  padding: 0.45rem 1.2rem !important;
  transition: all 0.15s ease !important;
}
.stButton > button:hover {
  background: #2ab86a !important;
  color: #fff !important;
}
.stTabs [data-baseweb="tab-list"] {
  background: #141a16 !important;
  border-bottom: 1px solid #2a3d35 !important;
  gap: 4px;
}
.stTabs [data-baseweb="tab"] {
  background: transparent !important;
  color: #4d7059 !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 11px !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  border: 1px solid transparent !important;
  border-radius: 5px !important;
  padding: 6px 16px !important;
}
.stTabs [aria-selected="true"] {
  background: #1d4a30 !important;
  color: #3ddc84 !important;
  border-color: #2a3d35 !important;
}
.stFileUploader {
  background: #141a16 !important;
  border: 1px dashed #344f44 !important;
  border-radius: 6px !important;
}
.stFileUploader label { color: #4d7059 !important; font-size: 11px !important; }
div[data-testid="stDataFrame"] {
  background: #141a16 !important;
  border: 1px solid #2a3d35 !important;
  border-radius: 6px !important;
}
.stCheckbox > label { font-size: 12px !important; color: #8aab94 !important; }
.stExpander {
  background: #141a16 !important;
  border: 1px solid #2a3d35 !important;
  border-radius: 6px !important;
}
</style>
""", unsafe_allow_html=True)


# ── helpers ───────────────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def load_dataframe(file_bytes: bytes, filename: str) -> pd.DataFrame:
    from dataplot.io.loader import load_data, INDEX_COL
    suffix = Path(filename).suffix.lower()
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
        f.write(file_bytes)
        tmp_path = f.name
    df = load_data(tmp_path)
    Path(tmp_path).unlink(missing_ok=True)
    return df


def fig_to_st(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight",
                facecolor=fig.get_facecolor(), dpi=150)
    plt.close("all")
    buf.seek(0)
    return buf


def section(label: str):
    st.markdown(f'<div class="dp-section">{label}</div>', unsafe_allow_html=True)


def stat_card(val, label):
    return f'<div class="stat-card"><div class="stat-val">{val}</div><div class="stat-lbl">{label}</div></div>'


# ── capabilities (auto-discovered from dataplot) ──────────────────────────────

@st.cache_data(show_spinner=False)
def get_caps():
    try:
        from dataplot.transform.transforms import available, DESCRIPTIONS
        from dataplot.plot.styles import STYLES
        return {
            "transforms":      [{"name": k, "desc": DESCRIPTIONS.get(k, "")} for k in available()],
            "transform_names": ["none"] + list(available()),
            "styles":          list(STYLES.keys()),
            "plot_types":      ["line","scatter","bar","area","step","histogram",
                                "boxplot","violin","heatmap","polar","fft","subplot"],
            "anomaly_methods": ["zscore","iqr","threshold","rolling_std",
                                "isolation_forest","lof","dbscan"],
        }
    except ImportError:
        return {}


# ── main UI ───────────────────────────────────────────────────────────────────

caps = get_caps()

# header
st.markdown("""
<div class="dp-header">
  <span class="dp-logo">⬛ dataplot</span>
  <span class="dp-version">v0.2.0</span>
</div>
""", unsafe_allow_html=True)

# ── sidebar: file upload ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="dp-section">Data File</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "CSV · Excel · Numbers",
        type=["csv","tsv","xlsx","xls","xlsm","numbers"],
        label_visibility="collapsed",
    )

df = None
num_cols = []
all_cols = []

if uploaded:
    try:
        df = load_dataframe(uploaded.getvalue(), uploaded.name)
        from dataplot.io.loader import INDEX_COL
        all_cols = list(df.columns)
        num_cols = list(df.select_dtypes("number").columns)

        with st.sidebar:
            cols_r = st.columns(3)
            cols_r[0].markdown(stat_card(f"{len(df):,}", "Rows"), unsafe_allow_html=True)
            cols_r[1].markdown(stat_card(len(all_cols)-1, "Cols"), unsafe_allow_html=True)
            cols_r[2].markdown(stat_card(len(num_cols)-1, "Numeric"), unsafe_allow_html=True)

    except Exception as e:
        st.sidebar.error(f"Load error: {e}")


# ── tabs ──────────────────────────────────────────────────────────────────────
tab_plot, tab_anomaly, tab_analysis = st.tabs(["Plot", "Anomaly Detection", "Analysis"])


# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 – PLOT
# ══════════════════════════════════════════════════════════════════════════════
with tab_plot:
    if df is None:
        st.markdown("""
        <div style="display:flex;flex-direction:column;align-items:center;
                    justify-content:center;height:380px;gap:16px;color:#4d7059">
          <div style="font-size:48px;opacity:.3">⬛</div>
          <div style="font-size:12px;letter-spacing:.1em;text-transform:uppercase">
            Upload a file to get started
          </div>
        </div>""", unsafe_allow_html=True)
    else:
        # ── sidebar plot controls ─────────────────────────────────────────────
        with st.sidebar:
            section("Plot settings")

            x_col = st.selectbox("X axis", all_cols,
                index=all_cols.index(INDEX_COL) if INDEX_COL in all_cols else 0,
                key="x_col")

            y_series_cols = st.multiselect(
                "Y series (columns)", num_cols,
                default=[c for c in num_cols if c != INDEX_COL][:2],
                key="y_series",
            )

            plot_type = st.selectbox("Plot type", caps.get("plot_types", ["line"]), key="plot_type")
            style     = st.selectbox("Style", caps.get("styles", ["clean"]),
                                     index=caps.get("styles",["dark"]).index("dark")
                                     if "dark" in caps.get("styles",[]) else 0,
                                     key="style")

            section("Labels")
            col_l1, col_l2 = st.columns(2)
            x_label = col_l1.text_input("X label", placeholder="auto", key="x_label")
            y_label = col_l2.text_input("Y label", placeholder="auto", key="y_label")
            title   = st.text_input("Title", placeholder="optional", key="title")

            section("Figure")
            col_f1, col_f2 = st.columns(2)
            fig_w = col_f1.number_input("Width (in)", 4.0, 24.0, 11.0, 0.5, key="fig_w")
            fig_h = col_f2.number_input("Height (in)", 2.0, 14.0, 4.5, 0.5, key="fig_h")
            grid   = st.checkbox("Grid", value=True, key="grid")
            legend = st.checkbox("Legend", value=True, key="legend")

            section("Transforms (per series)")
            transforms_per_col = {}
            axis_per_col = {}
            for c in y_series_cols:
                with st.expander(c, expanded=False):
                    t = st.selectbox("Transform", caps.get("transform_names", ["none"]),
                                     key=f"tr_{c}")
                    transforms_per_col[c] = None if t == "none" else t
                    ax = st.selectbox("Axis", ["y", "y2"], key=f"ax_{c}")
                    axis_per_col[c] = ax

            run_plot = st.button("▶  Run Plot", key="run_plot", use_container_width=True)

        # ── run ───────────────────────────────────────────────────────────────
        if run_plot:
            if not y_series_cols:
                st.warning("Select at least one Y column.")
            else:
                with st.spinner("Rendering…"):
                    try:
                        from dataplot.config import PlotConfig, SeriesConfig
                        from dataplot.plot.mpl_backend import render_matplotlib

                        series = [SeriesConfig(
                            column=c,
                            transform=transforms_per_col.get(c),
                            axis=axis_per_col.get(c, "y"),
                        ) for c in y_series_cols]

                        cfg = PlotConfig(
                            x_column=x_col,
                            x_label=x_label or None,
                            y_label=y_label or None,
                            title=title or None,
                            plot_type=plot_type,
                            style=style,
                            backend="matplotlib",
                            figure_size=(fig_w, fig_h),
                            dpi=130,
                            grid=grid,
                            legend=legend,
                            series=series,
                        )

                        render_matplotlib(df, cfg, save=None)
                        fig = plt.gcf()
                        buf = fig_to_st(fig)

                        st.session_state["last_plot_buf"] = buf.getvalue()
                        st.session_state["last_plot_name"] = (
                            f"{plot_type}_{'_'.join(y_series_cols[:2])}.png"
                        )

                    except Exception as e:
                        st.error(f"Plot error: {e}")
                        import traceback; st.code(traceback.format_exc())

        # ── display ───────────────────────────────────────────────────────────
        if "last_plot_buf" in st.session_state:
            st.markdown('<div class="plot-wrap">', unsafe_allow_html=True)
            st.image(st.session_state["last_plot_buf"], use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            st.download_button(
                "⤓ Save PNG",
                data=st.session_state["last_plot_buf"],
                file_name=st.session_state.get("last_plot_name", "plot.png"),
                mime="image/png",
            )


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 – ANOMALY
# ══════════════════════════════════════════════════════════════════════════════
with tab_anomaly:
    if df is None:
        st.info("Upload a file first.")
    else:
        numeric_data_cols = [c for c in num_cols if c != INDEX_COL]

        col_cfg1, col_cfg2, col_cfg3 = st.columns([2, 1.2, 1])

        with col_cfg1:
            anom_cols = st.multiselect(
                "Columns to analyse",
                numeric_data_cols,
                default=numeric_data_cols[:3],
                key="anom_cols",
            )
        with col_cfg2:
            anom_method = st.selectbox(
                "Method",
                caps.get("anomaly_methods", ["zscore"]),
                key="anom_method",
            )
        with col_cfg3:
            if anom_method in ("zscore", "rolling_std"):
                anom_thresh = st.number_input("Threshold (σ)", 0.5, 10.0, 3.0, 0.1, key="anom_thresh")
            elif anom_method in ("isolation_forest", "lof"):
                anom_thresh = st.number_input("Contamination", 0.01, 0.5, 0.05, 0.01, key="anom_thresh2")
            else:
                anom_thresh = 3.0

        run_anom = st.button("▶  Detect Anomalies", key="run_anom")

        if anom_method == "threshold":
            col_th1, col_th2 = st.columns(2)
            anom_high = col_th1.number_input("High limit", value=None, key="anom_high")
            anom_low  = col_th2.number_input("Low limit",  value=None, key="anom_low")
        else:
            anom_high = anom_low = None

        if run_anom:
            if not anom_cols:
                st.warning("Select at least one column.")
            else:
                with st.spinner("Detecting anomalies…"):
                    try:
                        from dataplot.anomaly import detect
                        kw = {}
                        if anom_method in ("zscore", "rolling_std"):
                            kw["threshold"] = anom_thresh
                        elif anom_method in ("isolation_forest", "lof"):
                            kw["contamination"] = anom_thresh
                        if anom_high is not None: kw["high"] = anom_high
                        if anom_low  is not None: kw["low"]  = anom_low

                        result = detect(df, columns=anom_cols, method=anom_method, **kw)

                        # summary cards
                        total = len(df)
                        s_cols = st.columns(len(anom_cols) + 1)
                        for i, col in enumerate(anom_cols):
                            if col in result.mask.columns:
                                n = int(result.mask[col].sum())
                                pct = n / total * 100
                                cls = "anom-bad" if pct > 10 else "anom-warn" if pct > 3 else "anom-ok"
                                s_cols[i].markdown(
                                    f'<div class="stat-card">'
                                    f'<div class="stat-val {cls}">{n}</div>'
                                    f'<div class="stat-lbl">{col} ({pct:.1f}%)</div>'
                                    f'</div>',
                                    unsafe_allow_html=True
                                )
                        s_cols[-1].markdown(
                            stat_card(f"{total:,}", "Total rows"),
                            unsafe_allow_html=True
                        )

                        st.markdown("<br>", unsafe_allow_html=True)

                        # plot
                        result.plot(save=None)
                        fig = plt.gcf()
                        buf = fig_to_st(fig)
                        st.markdown('<div class="plot-wrap">', unsafe_allow_html=True)
                        st.image(buf, use_container_width=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                        st.download_button("⤓ Save PNG", data=buf,
                                           file_name="anomaly.png", mime="image/png")

                        # flagged rows table
                        any_flagged = result.mask.any(axis=1)
                        if any_flagged.sum() > 0:
                            with st.expander(f"Flagged rows ({any_flagged.sum()})"):
                                flagged_df = df[any_flagged].copy()
                                for col in anom_cols:
                                    if col in result.mask.columns:
                                        flagged_df[f"{col}_flag"] = result.mask.loc[any_flagged, col]
                                st.dataframe(flagged_df, use_container_width=True)
                                csv = flagged_df.to_csv(index=False).encode()
                                st.download_button("⤓ Export flagged rows CSV",
                                                   data=csv, file_name="anomalies.csv",
                                                   mime="text/csv")

                    except Exception as e:
                        st.error(f"Error: {e}")
                        import traceback; st.code(traceback.format_exc())


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 – ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
with tab_analysis:
    if df is None:
        st.info("Upload a file first.")
    else:
        numeric_data_cols = [c for c in num_cols if c != INDEX_COL]

        an_kind = st.selectbox(
            "Analysis type",
            ["Statistics", "Correlation heatmap", "FFT spectrum",
             "Trend fit", "Peak detection"],
            key="an_kind",
        )

        # ── Statistics ────────────────────────────────────────────────────────
        if an_kind == "Statistics":
            cols_sel = st.multiselect("Columns", numeric_data_cols,
                                      default=numeric_data_cols, key="stat_cols")
            if st.button("▶  Compute", key="run_stats"):
                with st.spinner("Computing…"):
                    try:
                        from dataplot.analysis.functions import statistics
                        stats = statistics(df[cols_sel + [INDEX_COL]] if INDEX_COL in df.columns
                                           else df[cols_sel])
                        display = stats.loc[[c for c in stats.index if c != INDEX_COL]]
                        st.dataframe(display.style.format("{:.4g}").background_gradient(
                            cmap="Greens", subset=["mean", "std"]),
                            use_container_width=True)
                        csv = display.to_csv().encode()
                        st.download_button("⤓ Export CSV", csv,
                                           file_name="statistics.csv", mime="text/csv")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ── Correlation ───────────────────────────────────────────────────────
        elif an_kind == "Correlation heatmap":
            cols_sel = st.multiselect("Columns", numeric_data_cols,
                                      default=numeric_data_cols, key="corr_cols")
            method   = st.selectbox("Method", ["pearson","spearman","kendall"], key="corr_method")
            if st.button("▶  Compute", key="run_corr"):
                with st.spinner("Computing…"):
                    try:
                        from dataplot.analysis.functions import correlate
                        correlate(df[cols_sel], method=method, save=None)
                        fig = plt.gcf()
                        buf = fig_to_st(fig)
                        st.markdown('<div class="plot-wrap">', unsafe_allow_html=True)
                        st.image(buf, use_container_width=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                        st.download_button("⤓ Save PNG", buf,
                                           file_name="correlation.png", mime="image/png")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ── FFT ───────────────────────────────────────────────────────────────
        elif an_kind == "FFT spectrum":
            fft_col = st.selectbox("Signal column", numeric_data_cols, key="fft_col")
            sr      = st.number_input("Sample rate (Hz)", 0.001, 1e6, 1.0, key="fft_sr")
            if st.button("▶  Compute FFT", key="run_fft"):
                with st.spinner("Computing FFT…"):
                    try:
                        from dataplot.analysis.functions import fft
                        fft(df, y_column=fft_col, sample_rate=sr, save=None)
                        fig = plt.gcf()
                        buf = fig_to_st(fig)
                        st.markdown('<div class="plot-wrap">', unsafe_allow_html=True)
                        st.image(buf, use_container_width=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                        st.download_button("⤓ Save PNG", buf,
                                           file_name="fft.png", mime="image/png")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ── Trend ─────────────────────────────────────────────────────────────
        elif an_kind == "Trend fit":
            c1, c2, c3 = st.columns(3)
            trend_x = c1.selectbox("X column", all_cols, key="trend_x")
            trend_y = c2.selectbox("Y column", numeric_data_cols, key="trend_y")
            trend_m = c3.selectbox("Mode", ["linear","poly","exponential","logarithmic"],
                                   key="trend_mode")
            if st.button("▶  Fit trend", key="run_trend"):
                with st.spinner("Fitting…"):
                    try:
                        from dataplot.analysis.functions import trend
                        res = trend(df, x_column=trend_x, y_column=trend_y,
                                    mode=trend_m, save=None)
                        fig = plt.gcf()
                        buf = fig_to_st(fig)
                        st.markdown('<div class="plot-wrap">', unsafe_allow_html=True)
                        st.image(buf, use_container_width=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                        if "r2" in res:
                            st.metric("R²", f"{res['r2']:.5f}")
                        st.download_button("⤓ Save PNG", buf,
                                           file_name="trend.png", mime="image/png")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ── Peaks ─────────────────────────────────────────────────────────────
        elif an_kind == "Peak detection":
            c1, c2, c3 = st.columns(3)
            pk_x   = c1.selectbox("X column", all_cols, key="pk_x")
            pk_y   = c2.selectbox("Y column", numeric_data_cols, key="pk_y")
            pk_prom= c3.number_input("Prominence (0–1)", 0.01, 1.0, 0.1, 0.01, key="pk_prom")
            if st.button("▶  Find peaks", key="run_peaks"):
                with st.spinner("Detecting peaks…"):
                    try:
                        from dataplot.analysis.functions import peaks
                        pk_df = peaks(df, x_column=pk_x, y_column=pk_y,
                                      prominence=pk_prom, save=None)
                        fig = plt.gcf()
                        buf = fig_to_st(fig)
                        st.markdown('<div class="plot-wrap">', unsafe_allow_html=True)
                        st.image(buf, use_container_width=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                        c_p, c_v = st.columns(2)
                        n_peaks   = int((pk_df["type"] == "peak").sum())
                        n_valleys = int((pk_df["type"] == "valley").sum())
                        c_p.metric("Peaks", n_peaks)
                        c_v.metric("Valleys", n_valleys)
                        st.dataframe(pk_df, use_container_width=True)
                        st.download_button("⤓ Save PNG", buf,
                                           file_name="peaks.png", mime="image/png")
                    except Exception as e:
                        st.error(f"Error: {e}")
