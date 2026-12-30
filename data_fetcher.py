import requests
import pandas as pd

def fetch_boc_data(series_codes: list[str], start_date: str = "2022-01-01") -> pd.DataFrame:
    joined_series = ",".join(series_codes)
    part1 = "https://" + "www.bankofcanada.ca"
    part2 = f"/valet/observations/{joined_series}/json?start_date={start_date}"
    url = part1 + part2

    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    response.raise_for_status()
    data = response.json()

    rows = []
    for item in data["observations"]:
        row = {"date": item["d"]}
        for code in series_codes:
            val = item.get(code, {}).get("v")
            row[code] = float(val) if val is not None else None
        rows.append(row)

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date").sort_index()
    return df

if __name__ == "__main__":
    codes = ["BD.CDN.2YR.DQ.YLD", "BD.CDN.10YR.DQ.YLD", "FXUSDCAD"]
    df = fetch_boc_data(codes, start_date="2024-01-01")
    df = df.rename(columns={
        "BD.CDN.2YR.DQ.YLD": "yield_2y",
        "BD.CDN.10YR.DQ.YLD": "yield_10y",
        "FXUSDCAD": "usdcad"
    })
    print(df.dropna().tail(5))
