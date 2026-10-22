"""Download ONS time series (JSON) into data/raw/. Open Government Licence v3.0."""
import json
import time
from pathlib import Path

import requests

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
BASE = "https://www.ons.gov.uk"
LMS = "/employmentandlabourmarket"
# name: (CDID, ONS uri)
SERIES = {
    "unemployment_rate": ("MGSX", f"{LMS}/peoplenotinwork/unemployment/timeseries/mgsx/lms"),
    "unemployment_level": ("MGSC", f"{LMS}/peoplenotinwork/unemployment/timeseries/mgsc/lms"),
    "employment_rate": ("LF24", f"{LMS}/peopleinwork/employmentandemployeetypes/timeseries/lf24/lms"),
    "inactivity_rate": ("LF2S", f"{LMS}/peoplenotinwork/economicinactivity/timeseries/lf2s/lms"),
    "vacancies": ("AP2Y", f"{LMS}/peopleinwork/employmentandemployeetypes/timeseries/ap2y/lms"),
    "awe_total_pay": ("KAB9", f"{LMS}/peopleinwork/earningsandworkinghours/timeseries/kab9/lms"),
    "awe_total_growth": ("KAC3", f"{LMS}/peopleinwork/earningsandworkinghours/timeseries/kac3/lms"),
    "awe_regular_growth": ("KAI9", f"{LMS}/peopleinwork/earningsandworkinghours/timeseries/kai9/lms"),
    "awe_real_total_growth_ons": ("A3WW", f"{LMS}/peopleinwork/earningsandworkinghours/timeseries/a3ww/lms"),
    "cpi_index": ("D7BT", "/economy/inflationandpriceindices/timeseries/d7bt/mm23"),
    "cpi_annual_rate": ("D7G7", "/economy/inflationandpriceindices/timeseries/d7g7/mm23"),
    "london_employment_rate": ("LF3V", f"{LMS}/peopleinwork/employmentandemployeetypes/timeseries/lf3v/lms"),
    "london_inactivity_rate": ("LF5F", f"{LMS}/peoplenotinwork/economicinactivity/timeseries/lf5f/lms"),
}
# Regional ILO unemployment rates (all aged 16+, SA), North East .. Scotland
REGIONS = {"North East": "YCNC", "North West": "YCND", "Yorkshire and The Humber": "YCNE",
           "East Midlands": "YCNF", "West Midlands": "YCNG", "East of England": "YCNH",
           "London": "YCNI", "South East": "YCNJ", "South West": "YCNK", "Wales": "YCNM",
           "Scotland": "YCNN"}
for region, cdid in REGIONS.items():
    SERIES[f"region_unemp::{region}"] = (cdid, f"{LMS}/peoplenotinwork/unemployment/timeseries/{cdid.lower()}/lms")


def fetch(uri: str) -> dict:
    for attempt in range(4):
        r = requests.get(f"{BASE}{uri}/data", timeout=60, headers={"User-Agent": "uk-labour-market-trends (research)"})
        if r.status_code == 200:
            return r.json()
        time.sleep(2 ** attempt)
    r.raise_for_status()


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, (cdid, uri) in SERIES.items():
        d = fetch(uri)
        (RAW / f"{cdid}.json").write_text(json.dumps(d))
        print(f"{cdid:5} {d['description']['title'][:70]:70} release {d['description']['releaseDate'][:10]}")
        time.sleep(0.5)  # be polite to the ONS website


if __name__ == "__main__":
    main()
