"""Turn ONS JSON into tidy monthly CSVs in data/processed/."""
import json
from pathlib import Path

import pandas as pd

from src.download import REGIONS, SERIES

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
START = "2000-01-01"


def monthly(cdid: str) -> pd.Series:
    d = json.loads((RAW / f"{cdid}.json").read_text())
    df = pd.DataFrame(d["months"])
    # LFS/vacancy months are 3-month rolling periods; ONS dates them at the middle month (e.g. JUN-AUG -> JUL)
    idx = pd.to_datetime(df["date"], format="%Y %b")
    return pd.Series(pd.to_numeric(df["value"], errors="coerce").values, index=idx, name=cdid).sort_index()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    national = {name: monthly(cdid) for name, (cdid, _) in SERIES.items() if not name.startswith("region_")}
    uk = pd.DataFrame(national).loc[START:]
    uk.index.name = "month"
    # Real average weekly earnings in constant prices of the latest CPI month
    latest_cpi = uk["cpi_index"].dropna().iloc[-1]
    uk["awe_real_total_pay"] = uk["awe_total_pay"] * latest_cpi / uk["cpi_index"]
    uk["vacancies_per_unemployed"] = uk["vacancies"] / uk["unemployment_level"]
    uk["unemployed_per_vacancy"] = uk["unemployment_level"] / uk["vacancies"]
    # 3-month-average CPI inflation, comparable with ONS's 3-month-average pay growth
    uk["cpi_annual_rate_3m"] = uk["cpi_annual_rate"].rolling(3).mean()
    uk["real_total_growth_own"] = uk["awe_total_growth"] - uk["cpi_annual_rate_3m"]
    uk.round(4).to_csv(OUT / "uk_labour_market_monthly.csv")

    reg = pd.DataFrame({r: monthly(c) for r, c in REGIONS.items()}).loc[START:]
    reg["UK"] = uk["unemployment_rate"]
    reg.index.name = "month"
    reg.to_csv(OUT / "regional_unemployment_rate.csv")
    print(f"UK table: {uk.shape}, {uk.index.min():%b %Y} to {uk.index.max():%b %Y}; regions: {reg.shape}")
    print(uk.dropna(how="all").tail(3).T)


if __name__ == "__main__":
    main()
