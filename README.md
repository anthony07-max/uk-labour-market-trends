# UK labour market trends, 2000 to 2026: unemployment, inactivity, vacancies and real pay

An end-to-end analysis of the UK labour market using official **ONS time series**, pulled straight from the ONS website,
cleaned into tidy monthly tables and turned into charts and an interactive Streamlit dashboard. It covers long-run trends
since 2000, the COVID shock and recovery, the **Beveridge curve** (vacancies against unemployment), **real wage growth against
CPI inflation**, and a regional comparison of **London against the UK**.

Author: Anthony Adusei-Poku ([@anthony07-max](https://github.com/anthony07-max))

![Headline rates](charts/01_headline_rates.png)

## Key findings (ONS release of 20 October 2026: LFS to Jun-Aug 2026, vacancies to Jul-Sep 2026, pay to Aug 2026, CPI to Sep 2026)

| Measure | Pre-COVID (Dec 2019-Feb 2020) | COVID extreme | Latest |
|---|---|---|---|
| Unemployment rate, 16+ | 3.9% | 5.3% (Oct-Dec 2020) | **4.7%** |
| Employment rate, 16-64 | 76.5% (record high) | 74.3% (Oct-Dec 2020) | **75.3%** |
| Economic inactivity rate, 16-64 | 20.3% (record low) | 22.2% (May-Jul 2022) | **20.9%** |
| Vacancies | 808k | 343k (Apr-Jun 2020) | **691k** (-14%) |

1. **Unemployment has been rising since its 2022 low.** It fell to 3.6% in May-Jul 2022, the lowest since 2000, then climbed
   to 5.2% in Oct-Dec 2025. Outside the COVID period, that was the highest rate since Aug-Oct 2015. It has since eased to 4.7%,
   still 0.8 points above pre-pandemic. For scale, the post-financial-crisis peak was 8.5% (Sep-Nov 2011).
2. **The employment rate has never recovered its pre-pandemic record.** It is 75.3% against 76.5%, more than six years on.
   Most of the gap was first driven by rising **economic inactivity**, which peaked at 22.2% in mid-2022 (long-term sickness,
   early retirement, students). Inactivity has since fallen back to 20.9% (+0.6 points on pre-COVID), so the remaining shortfall is now split between higher inactivity and higher unemployment (+0.8 points).
3. **The vacancy boom has fully unwound.** Vacancies fell from 808k to 343k in the first lockdown, then rose to a record
   **1.29m** (Apr-Jun 2022). They are now 691k, 14% below pre-COVID.
4. **Beveridge curve:** in 2022 the UK briefly had **more vacancies than unemployed people** (1.02 vacancies per unemployed
   person, Jun-Aug 2022). Today there are **2.43 unemployed people per vacancy**, against 1.69 before COVID and 5.5 in 2011.
   Since 2022 the curve has moved down and to the right, back onto its pre-pandemic path. The labour market has loosened
   from very tight to looser than in 2019.
5. **Real pay has barely moved in 18 years.** Average weekly total pay (KAB9) is £757 a week in nominal terms (£305 in 2000).
   Deflated by CPI into Sep 2026 prices, it is £760, only **0.6% above the previous peak of February 2008** (£755). Real pay is
   24% higher than in January 2000, but almost all of that growth happened before 2008. Real pay fell for **46 consecutive months**
   (May 2010 to Feb 2014). In the 2022 inflation shock, CPI peaked at 11.1% (Oct 2022) and real total pay growth bottomed at **-4.6%** (Dec 2022).
6. **Real wages are growing again, but only slowly.** In August 2026, nominal total pay growth was 3.7% (regular pay also 3.7%)
   against 3-month average CPI of 2.9%. That is about **+0.8% real growth**, consistent with ONS's own real-terms series
   A3WW (+0.7%). CPI rose to 3.5% in September 2026, which will squeeze real pay further.
7. **London has the highest unemployment of any UK nation or region:** 6.6% against 4.7% for the UK. Wales is lowest at 3.4%.
   London's gap over the UK has widened to 1.9 points, against an average of 1.4 points in 2000-2019 and 1.2 points since 2022.
   London unemployment hit 7.8% in Nov 2025-Jan 2026. On the other hand, London's **inactivity rate (20.1%) is now below the UK's
   (20.9%)**, having been higher in 2000 (24.0% against 23.3%). Its employment rate has risen from 70.3% to 74.5% and is now close to the UK (75.3%).

| | |
|---|---|
| ![](charts/02_covid_shock.png) | ![](charts/03_beveridge_curve.png) |
| ![](charts/05_real_pay.png) | ![](charts/04_unemployed_per_vacancy.png) |
| ![](charts/06_regional_unemployment.png) | ![](charts/07_london_vs_uk.png) |

## Data sources and licence
All data comes from the **Office for National Statistics**. It is fetched with the public time-series JSON endpoint
(`https://www.ons.gov.uk/<series uri>/data`) and is used under the
[**Open Government Licence v3.0**](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
Source: Office for National Statistics, licensed under the Open Government Licence v3.0.

| CDID | Series | ONS dataset |
|---|---|---|
| [MGSX](https://www.ons.gov.uk/employmentandlabourmarket/peoplenotinwork/unemployment/timeseries/mgsx/lms) | Unemployment rate, aged 16+, SA | Labour market statistics (LMS) |
| [MGSC](https://www.ons.gov.uk/employmentandlabourmarket/peoplenotinwork/unemployment/timeseries/mgsc/lms) | Unemployment level, 16+, thousands | LMS |
| [LF24](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/timeseries/lf24/lms) | Employment rate, 16-64 | LMS |
| [LF2S](https://www.ons.gov.uk/employmentandlabourmarket/peoplenotinwork/economicinactivity/timeseries/lf2s/lms) | Economic inactivity rate, 16-64 | LMS |
| [AP2Y](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/timeseries/ap2y/lms) | Vacancies, thousands (Vacancy Survey) | LMS |
| [KAB9](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/timeseries/kab9/lms) | Average weekly earnings, total pay, £ | LMS |
| [KAC3](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/timeseries/kac3/lms) / [KAI9](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/timeseries/kai9/lms) | AWE total / regular pay growth, 3-month average y/y | LMS |
| [A3WW](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/timeseries/a3ww/lms) | ONS real AWE total pay growth (cross-check) | LMS |
| [D7BT](https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/d7bt/mm23) / [D7G7](https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/d7g7/mm23) | CPI index (2015=100) / CPI annual rate | Consumer price inflation (MM23) |
| [LF3V](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/timeseries/lf3v/lms) / [LF5F](https://www.ons.gov.uk/employmentandlabourmarket/peoplenotinwork/economicinactivity/timeseries/lf5f/lms) | London employment / inactivity rate, 16-64 | LMS |
| YCNC-YCNN | ILO unemployment rate by region (North East to Scotland) | LMS |

## Project structure
```
src/download.py       # fetches every ONS series as JSON into data/raw/ (polite, with retries)
src/clean.py          # parses monthly / rolling-quarter periods, derives real pay and V/U ratios -> data/processed/
src/analysis.py       # key numbers -> key_findings.json, charts -> charts/
app/streamlit_app.py  # interactive dashboard (Plotly)
data/processed/       # tidy monthly CSVs (small, committed so the dashboard runs straight away)
charts/               # PNG outputs
key_findings.json     # every number quoted above
```

## How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./run_pipeline.sh                     # download, clean, analyse (takes about 20 seconds)
streamlit run app/streamlit_app.py    # dashboard at http://localhost:8501
```
Rerun after each monthly ONS labour market release (the next one is 17 November 2026). The findings and charts update automatically.

## Method notes and limitations
- LFS figures are **rolling 3-month averages**. ONS dates each one at its middle month, and the README uses the full
  period label (for example Jun-Aug 2026). Vacancies are also 3-month rolling. AWE and CPI are single months.
- **Real pay** in level terms is KAB9 divided by the CPI index and rebased to the latest CPI month. Real growth is KAC3 minus
  the 3-month average of the CPI annual rate. ONS's headline real pay uses CPIH, so A3WW differs slightly (0.7% against 0.8%).
- **The 2020-21 rise in real average pay is partly a composition effect.** Lower-paid jobs were lost or furloughed, which pushed
  the average up, so this does not mean individual workers got a pay rise.
- **LFS quality:** response rates to the Labour Force Survey fell sharply from 2023. ONS has flagged LFS estimates as less
  reliable and reweighted them. Treat month-to-month moves, and especially regional estimates (smaller samples), with caution.
- The Beveridge curve uses the unemployment *rate* on the x-axis and vacancy *levels* on the y-axis. The "per vacancy" ratio
  uses unemployment levels (MGSC). Northern Ireland is not in the regional chart, because the YCN* regional series run from
  North East to Scotland.
