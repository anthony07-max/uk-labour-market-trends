"""Interactive UK labour market dashboard (ONS data)."""
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
st.set_page_config(page_title="UK labour market trends", layout="wide")


@st.cache_data
def load():
    uk = pd.read_csv(PROC / "uk_labour_market_monthly.csv", index_col=0, parse_dates=True)
    reg = pd.read_csv(PROC / "regional_unemployment_rate.csv", index_col=0, parse_dates=True)
    return uk, reg, json.loads((ROOT / "key_findings.json").read_text())


uk, reg, F = load()
st.title("UK labour market trends, 2000 to today")
st.caption(f"ONS Labour Force Survey and vacancy data to {F['latest_lfs_period']}; AWE to {F['latest_awe_month']}. "
           "Open Government Licence v3.0.")

c = st.columns(5)
c[0].metric("Unemployment rate", f"{F['unemployment']['latest']:.1f}%", f"{F['unemployment']['latest'] - F['unemployment']['pre_covid']:+.1f}pp vs pre-COVID", delta_color="inverse")
c[1].metric("Employment rate", f"{F['employment_rate']['latest']:.1f}%", f"{F['employment_rate']['latest'] - F['employment_rate']['pre_covid']:+.1f}pp")
c[2].metric("Inactivity rate", f"{F['inactivity_rate']['latest']:.1f}%", f"{F['inactivity_rate']['latest'] - F['inactivity_rate']['pre_covid']:+.1f}pp", delta_color="inverse")
c[3].metric("Vacancies", f"{F['vacancies']['latest']:,.0f}k", f"{F['vacancies']['latest_vs_pre_covid_pct']:+.0f}% vs pre-COVID")
c[4].metric("Real pay growth", f"{F['pay']['real_growth_own_latest']:+.1f}%", "total pay vs CPI")

start, end = st.slider("Period", min_value=2000, max_value=int(uk.index.max().year), value=(2000, int(uk.index.max().year)))
view = uk.loc[str(start):str(end)]
t1, t2, t3, t4 = st.tabs(["Headline rates", "Beveridge curve", "Pay vs inflation", "Regions"])
with t1:
    series = st.multiselect("Series", ["unemployment_rate", "employment_rate", "inactivity_rate"], default=["unemployment_rate"])
    if series:
        st.plotly_chart(px.line(view[series].dropna(how="all"), labels={"value": "%", "month": ""}), width="stretch")
    st.plotly_chart(px.line(view["vacancies"].dropna(), labels={"value": "Vacancies (thousands)", "month": ""}), width="stretch")
with t2:
    bc = view[["unemployment_rate", "vacancies"]].dropna().reset_index()
    bc["year"] = bc["month"].dt.year
    fig = px.scatter(bc, x="unemployment_rate", y="vacancies", color="year", hover_data=["month"],
                     labels={"unemployment_rate": "Unemployment rate (%)", "vacancies": "Vacancies (thousands)"})
    fig.update_traces(mode="lines+markers", line=dict(width=0.5, color="lightgrey"))
    st.plotly_chart(fig, width="stretch")
with t3:
    pay = view[["awe_total_growth", "awe_regular_growth", "cpi_annual_rate_3m", "real_total_growth_own"]].dropna(how="all")
    st.plotly_chart(px.line(pay, labels={"value": "% year on year", "month": ""}), width="stretch")
    st.plotly_chart(px.line(view["awe_real_total_pay"].dropna(), labels={"value": "£ per week, latest prices", "month": ""}), width="stretch")
with t4:
    regions = st.multiselect("Regions", list(reg.columns), default=["London", "UK"])
    if regions:
        st.plotly_chart(px.line(reg.loc[str(start):str(end), regions], labels={"value": "Unemployment rate (%)", "month": ""}), width="stretch")
    latest = reg.dropna().iloc[-1].sort_values()
    st.plotly_chart(px.bar(latest, orientation="h", labels={"value": f"Unemployment rate, {F['regions']['period']} (%)", "index": ""}),
                    width="stretch")
