import streamlit as st
from data_fetcher import fetch_boc_data
from analytics import compute_macro_metrics

st.set_page_config(page_title="BoC Macro & Yield Curve Monitor", layout="wide")

# Track whether the user has clicked past the cover page
if "entered" not in st.session_state:
    st.session_state.entered = False

# ==========================================
# VIEW 1: COVER PAGE
# ==========================================
if not st.session_state.entered:
    st.title("Bank of Canada Macro & Yield Curve Monitor")
    st.subheader("Automated Canadian Interest Rate, Yield Spread & FX Analytics")

    st.write(
        "Welcome! This interactive application pulls live daily data from the **Bank of Canada Valet API** "
        "to track Government of Canada bond yields, detect yield-curve inversions, and measure how Canadian "
        "interest-rate expectations move alongside the USD/CAD exchange rate."
    )

    st.markdown("---")

    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("### What the Code Does (3-Stage Pipeline)")
        st.markdown("""
        * **1. Data Ingestion (`data_fetcher.py`):** Connects to the Bank of Canada REST API (`BD.CDN.2YR.DQ.YLD`, `BD.CDN.10YR.DQ.YLD`, `FXUSDCAD`), parses nested JSON responses, safely handles non-trading market holidays, and formats a chronologically sorted `pandas` table.
        * **2. Economic Analytics (`analytics.py`):** Runs vectorized time-series calculations to compute the `10Y–2Y` yield curve spread, flag inverted trading days (`spread < 0`), smooth daily noise with a 30-day moving average, and measure 90-day rolling rate–FX correlations.
        * **3. Interactive Dashboard (`app.py`):** Displays live summary KPI cards, timeframe filters, and interactive charts with automated economic commentary.
        """)

    with col_right:
        st.markdown("### Why These Metrics Matter")
        st.markdown("""
        * **10Y–2Y Yield Curve Spread:** Normally, 10-year bonds yield more than 2-year bonds. When short-term yields rise above long-term yields (**yield curve inversion**), markets are pricing in future rate cuts and potential economic slowdowns.
        * **30-Day Moving Average:** Filters out single-day bond market noise so underlying curve steepening or flattening stands out clearly.
        * **90-Day Rate–FX Correlation:** Shows how tightly shifts in Canadian 2-year interest rate expectations correlate with movements in `USD/CAD`.
        """)

    st.markdown("---")
    if st.button("Enter Live Dashboard →", type="primary"):
        st.session_state.entered = True
        st.rerun()

# ==========================================
# VIEW 2: LIVE DASHBOARD
# ==========================================
else:
    st.sidebar.header("Settings")
    if st.sidebar.button("← Back to Cover Page"):
        st.session_state.entered = False
        st.rerun()

    start_date = st.sidebar.selectbox(
        "Select Start Date",
        options=["2020-01-01", "2022-01-01", "2024-01-01"],
        index=1
    )

    st.title("Bank of Canada Macro & Yield Curve Monitor")
    st.caption("Tracking Canadian Government Bond Yields, Yield Curve Inversions, and USD/CAD Dynamics")

    codes = ["BD.CDN.2YR.DQ.YLD", "BD.CDN.10YR.DQ.YLD", "FXUSDCAD"]
    raw_df = fetch_boc_data(codes, start_date=start_date)
    raw_df = raw_df.rename(columns={
        "BD.CDN.2YR.DQ.YLD": "yield_2y",
        "BD.CDN.10YR.DQ.YLD": "yield_10y",
        "FXUSDCAD": "usdcad"
    })
    df = compute_macro_metrics(raw_df)

    latest = df.iloc[-1]
    inverted_days = int(df["is_inverted"].sum())
    latest_corr = df["corr_2y_usdcad_90d"].dropna().iloc[-1]

    # Top KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("2-Year GoC Yield", f"{latest['yield_2y']:.2f}%")
    col2.metric("10-Year GoC Yield", f"{latest['yield_10y']:.2f}%")
    col3.metric(
        "10Y–2Y Spread",
        f"{latest['spread_10y_2y']:+.2f}%",
        delta="Inverted" if latest["is_inverted"] else "Normal Curve"
    )
    col4.metric("Inverted Trading Days", f"{inverted_days} days")

    # --- CHART 1 + DYNAMIC NOTE ---
    st.subheader("1. Government of Canada Benchmark Yields (2Y vs. 10Y)")
    st.line_chart(df[["yield_2y", "yield_10y"]])

    rate_gap = abs(latest["yield_10y"] - latest["yield_2y"])
    higher_bond = "10-year" if latest["yield_10y"] >= latest["yield_2y"] else "2-year"
    st.info(
        f"**What this indicates:** Currently, the **{higher_bond}** Government of Canada bond carries the higher yield "
        f"(2Y at **{latest['yield_2y']:.2f}%** vs. 10Y at **{latest['yield_10y']:.2f}%**, a gap of **{rate_gap:.2f}%**).\n\n"
        f"**What it means:** The 2-year yield closely tracks near-term **Bank of Canada policy rate** expectations, "
        f"while the 10-year yield reflects long-run economic growth and inflation expectations. When the blue and light-blue lines "
        f"cross over each other, short-term and long-term rate expectations are shifting regimes."
    )

    # --- CHART 2 + DYNAMIC NOTE ---
    st.subheader("2. 10Y–2Y Yield Curve Spread & 30-Day Moving Average (%)")
    st.line_chart(df[["spread_10y_2y", "spread_30d_ma"]])

    if latest["is_inverted"]:
        regime_text = (
            f"The spread is currently **negative ({latest['spread_10y_2y']:+.2f}%)**, meaning the yield curve is **inverted** "
            f"(2-year yields exceed 10-year yields)."
        )
    else:
        regime_text = (
            f"The spread is currently **positive ({latest['spread_10y_2y']:+.2f}%)**, meaning the yield curve has a **normal upward slope** "
            f"(10-year yields exceed 2-year yields)."
        )

    st.info(
        f"**What this indicates:** {regime_text} Since **{start_date}**, the curve has been inverted on **{inverted_days} trading days**.\n\n"
        f"**What it means:** An inverted curve (`spread < 0`) signals that bond investors expect tight monetary policy today "
        f"to slow the economy enough that the Bank of Canada will eventually cut rates. A return above `0.00%` (curve un-inversion) "
        f"typically occurs once rate-cutting cycles are underway or growth expectations stabilize."
    )

    # --- CHART 3 + DYNAMIC NOTE ---
    st.subheader("3. 90-Day Rolling Correlation: 2-Year Yield vs. USD/CAD")
    st.line_chart(df["corr_2y_usdcad_90d"])

    if latest_corr < -0.2:
        corr_direction = "negatively correlated (moving in opposite directions)"
    elif latest_corr > 0.2:
        corr_direction = "positively correlated (moving in the same direction)"
    else:
        corr_direction = "weakly correlated (moving largely independently)"

    st.info(
        f"**What this indicates:** Over the past 90 trading days, Canadian 2-year yields and `USD/CAD` have a rolling correlation "
        f"of **{latest_corr:+.2f}**, meaning they are currently **{corr_direction}**.\n\n"
        f"**What it means:** In standard open-economy macroeconomics, rising Canadian short-term yields attract foreign capital inflows, "
        f"strengthening the Canadian dollar (pushing `USD/CAD` **down**, a negative correlation). When the correlation swings positive, "
        f"it usually indicates that global US dollar strength or commodity/risk shocks are dominating local Canadian rate moves."
    )

    with st.expander("View Recent Data Table"):
        st.dataframe(df.tail(20))
