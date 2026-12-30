import streamlit as st
from data_fetcher import fetch_boc_data
from analytics import compute_macro_metrics

# 1. Configure the browser tab title and wide page layout
st.set_page_config(page_title="BoC Macro & Yield Curve Monitor", layout="wide")

# 2. Main page title and subtitle
st.title("Bank of Canada Macro & Yield Curve Monitor")
st.caption("Tracking Canadian Government Bond Yields, Yield Curve Inversions, and USD/CAD Dynamics")

# 3. Left sidebar dropdown so users can pick the start date
st.sidebar.header("Settings")
start_date = st.sidebar.selectbox(
    "Select Start Date",
    options=["2020-01-01", "2022-01-01", "2024-01-01"],
    index=1
)

# 4. Call your first two files to fetch and calculate the data
codes = ["BD.CDN.2YR.DQ.YLD", "BD.CDN.10YR.DQ.YLD", "FXUSDCAD"]
raw_df = fetch_boc_data(codes, start_date=start_date)
raw_df = raw_df.rename(columns={
    "BD.CDN.2YR.DQ.YLD": "yield_2y",
    "BD.CDN.10YR.DQ.YLD": "yield_10y",
    "FXUSDCAD": "usdcad"
})
df = compute_macro_metrics(raw_df)

# 5. Grab the most recent row and display 4 top KPI summary cards
latest = df.iloc[-1]
inverted_days = int(df["is_inverted"].sum())

col1, col2, col3, col4 = st.columns(4)
col1.metric("2-Year GoC Yield", f"{latest['yield_2y']:.2f}%")
col2.metric("10-Year GoC Yield", f"{latest['yield_10y']:.2f}%")
col3.metric(
    "10Y–2Y Spread",
    f"{latest['spread_10y_2y']:+.2f}%",
    delta="Inverted" if latest["is_inverted"] else "Normal Curve"
)
col4.metric("Inverted Trading Days", f"{inverted_days} days")
# 6. Interactive line charts
st.subheader("1. Government of Canada Benchmark Yields (2Y vs. 10Y)")
st.line_chart(df[["yield_2y", "yield_10y"]])

st.subheader("2. 10Y–2Y Yield Curve Spread & 30-Day Moving Average (%)")
st.line_chart(df[["spread_10y_2y", "spread_30d_ma"]])

st.subheader("3. 90-Day Rolling Correlation: 2-Year Yield vs. USD/CAD")
st.line_chart(df["corr_2y_usdcad_90d"])

# 7. Expandable raw data table at the bottom
with st.expander("View Recent Data Table"):
    st.dataframe(df.tail(20))
