import pandas as pd

def compute_macro_metrics(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy().dropna()

    # 1. 10Y minus 2Y yield curve spread (in percentage points)
    out["spread_10y_2y"] = out["yield_10y"] - out["yield_2y"]

    # 2. True whenever the yield curve is inverted (10Y < 2Y)
    out["is_inverted"] = out["spread_10y_2y"] < 0

    # 3. 30-trading-day moving average of the yield spread
    out["spread_30d_ma"] = out["spread_10y_2y"].rolling(window=30).mean()

    # 4. 90-trading-day rolling correlation between 2Y bond yields and USD/CAD
    out["corr_2y_usdcad_90d"] = out["yield_2y"].rolling(window=90).corr(out["usdcad"])

    return out

if __name__ == "__main__":
    from data_fetcher import fetch_boc_data

    codes = ["BD.CDN.2YR.DQ.YLD", "BD.CDN.10YR.DQ.YLD", "FXUSDCAD"]
    raw_df = fetch_boc_data(codes, start_date="2024-01-01")
    raw_df = raw_df.rename(columns={
        "BD.CDN.2YR.DQ.YLD": "yield_2y",
        "BD.CDN.10YR.DQ.YLD": "yield_10y",
        "FXUSDCAD": "usdcad"
    })

    metrics_df = compute_macro_metrics(raw_df)
    print(metrics_df.tail(5))
