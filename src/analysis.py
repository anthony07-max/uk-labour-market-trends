"""Analysis and charts: trends, COVID shock, Beveridge curve, real pay and regions."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC, CHARTS = ROOT / "data" / "processed", ROOT / "charts"
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.3})
COVID = (pd.Timestamp("2020-03-01"), pd.Timestamp("2021-09-30"))  # lockdowns to end of furlough


def lfs_label(ts):
    """LFS months are 3-month periods dated at the middle month."""
    a, b = ts - pd.DateOffset(months=1), ts + pd.DateOffset(months=1)
    return f"{a:%b}-{b:%b %Y}"


def at(s, date):
    return float(s.loc[date])


def shade(ax):
    ax.axvspan(*COVID, color="grey", alpha=0.15, label="COVID / furlough")
    ax.axvspan(pd.Timestamp("2008-04-01"), pd.Timestamp("2009-06-30"), color="orange", alpha=0.12, label="2008-09 recession")


def main() -> None:
    CHARTS.mkdir(exist_ok=True)
    uk = pd.read_csv(PROC / "uk_labour_market_monthly.csv", index_col=0, parse_dates=True)
    reg = pd.read_csv(PROC / "regional_unemployment_rate.csv", index_col=0, parse_dates=True)
    u, e, i, v = (uk[c].dropna() for c in ["unemployment_rate", "employment_rate", "inactivity_rate", "vacancies"])
    last_lfs, last_v, last_awe = u.index[-1], v.index[-1], uk["awe_total_pay"].dropna().index[-1]
    pre = pd.Timestamp("2020-01-01")  # Dec 2019 - Feb 2020
    F = {"latest_lfs_period": lfs_label(last_lfs), "latest_vacancy_period": lfs_label(last_v),
         "latest_awe_month": f"{last_awe:%b %Y}"}

    # ---- 1. headline trends ----
    gfc = u.loc["2009":"2013"]
    post = u.loc["2021-06":"2024"]
    F["unemployment"] = {
        "start_2000": at(u, u.index[0]), "gfc_peak": float(gfc.max()), "gfc_peak_period": lfs_label(gfc.idxmax()),
        "pre_covid": at(u, pre), "covid_peak": float(u.loc["2020":"2021"].max()),
        "covid_peak_period": lfs_label(u.loc["2020":"2021"].idxmax()),
        "post_covid_low": float(post.min()), "post_covid_low_period": lfs_label(post.idxmin()),
        "latest": at(u, last_lfs),
        "recent_peak_2025_26": float(u.loc["2025":].max()), "recent_peak_period": lfs_label(u.loc["2025":].idxmax()),
        "recent_peak_highest_since_excl_covid": lfs_label(u.loc[:"2019"][u.loc[:"2019"] >= u.loc["2025":].max()].index[-1]),
        "min_since_2000": float(u.min()), "min_period": lfs_label(u.idxmin())}
    F["employment_rate"] = {"pre_covid": at(e, pre), "peak": float(e.max()), "peak_period": lfs_label(e.idxmax()),
                            "covid_low": float(e.loc["2020":"2022"].min()),
                            "covid_low_period": lfs_label(e.loc["2020":"2022"].idxmin()), "latest": at(e, last_lfs)}
    F["inactivity_rate"] = {"pre_covid": at(i, pre), "low": float(i.min()), "low_period": lfs_label(i.idxmin()),
                            "post_covid_peak": float(i.loc["2020":"2024"].max()),
                            "post_covid_peak_period": lfs_label(i.loc["2020":"2024"].idxmax()), "latest": at(i, last_lfs)}

    fig, axes = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
    for ax, s, t, c in zip(axes, [u, e, i], ["Unemployment rate, 16+ (%) [MGSX]", "Employment rate, 16-64 (%) [LF24]",
                                             "Economic inactivity rate, 16-64 (%) [LF2S]"], ["#d62728", "#1f77b4", "#7f7f7f"]):
        ax.plot(s.index, s.values, color=c); ax.set_title(t, loc="left", fontsize=10); shade(ax)
        ax.annotate(f"{s.iloc[-1]:.1f}%", (s.index[-1], s.iloc[-1]), xytext=(5, 0), textcoords="offset points", fontsize=9)
    axes[0].legend(loc="upper left", fontsize=8)
    fig.suptitle(f"UK labour market since 2000 (LFS, latest {F['latest_lfs_period']})"); fig.tight_layout()
    fig.savefig(CHARTS / "01_headline_rates.png"); plt.close()

    # ---- 2. COVID shock and recovery (index: Dec-Feb 2020 = 100 / change in pp) ----
    win = uk.loc["2019-01":]
    vac_trough = v.loc["2020":"2021"]
    vac_peak = v.loc["2021":"2023"]
    F["vacancies"] = {"pre_covid": at(v, pre), "covid_trough": float(vac_trough.min()),
                      "covid_trough_period": lfs_label(vac_trough.idxmin()), "peak": float(vac_peak.max()),
                      "peak_period": lfs_label(vac_peak.idxmax()), "latest": at(v, last_v),
                      "latest_vs_pre_covid_pct": 100 * (at(v, last_v) / at(v, pre) - 1)}
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    for col, lab, c in [("unemployment_rate", "Unemployment", "#d62728"), ("employment_rate", "Employment", "#1f77b4"),
                        ("inactivity_rate", "Inactivity", "#7f7f7f")]:
        s = win[col].dropna(); axes[0].plot(s.index, s - at(uk[col], pre), label=lab, color=c)
    axes[0].axhline(0, color="k", lw=0.8); axes[0].set_title("Change since Dec 2019-Feb 2020 (percentage points)", loc="left", fontsize=10)
    axes[0].legend(fontsize=8)
    vs = win["vacancies"].dropna()
    axes[1].plot(vs.index, vs, color="#2ca02c"); axes[1].axhline(at(v, pre), ls="--", color="k", lw=0.8)
    axes[1].text(vs.index[0], at(v, pre) + 20, f"pre-COVID {at(v, pre):,.0f}k", fontsize=8)
    for d, lab in [(vac_trough.idxmin(), "trough"), (vac_peak.idxmax(), "peak")]:
        axes[1].annotate(f"{lab} {v[d]:,.0f}k", (d, v[d]), xytext=(8, -4 if lab == "peak" else 4), textcoords="offset points", fontsize=8)
    axes[1].set_title("Vacancies, thousands [AP2Y]", loc="left", fontsize=10)
    for ax in axes:
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax.axvspan(*COVID, color="grey", alpha=0.15)
    fig.suptitle("COVID shock and recovery"); fig.tight_layout(); fig.savefig(CHARTS / "02_covid_shock.png"); plt.close()

    # ---- 3. Beveridge curve ----
    bc = uk[["vacancies", "unemployment_level", "unemployment_rate"]].dropna().copy()
    eras = [("2001-2007", "2001", "2007", "#1f77b4"), ("2008-2019", "2008", "2019", "#ff7f0e"),
            ("2020-21 (COVID)", "2020", "2021", "#7f7f7f"), ("2022-latest", "2022", "2030", "#d62728")]
    fig, ax = plt.subplots(figsize=(8, 6))
    for lab, a, b, c in eras:
        s = bc.loc[a:b]
        ax.plot(s["unemployment_rate"], s["vacancies"], "-o", ms=2.5, lw=0.8, color=c, label=lab)
    for d in [bc.index[0], pd.Timestamp("2011-11-01"), pre, vac_trough.idxmin(), vac_peak.idxmax(), bc.index[-1]]:
        if d in bc.index:
            ax.annotate(lfs_label(d), (bc.loc[d, "unemployment_rate"], bc.loc[d, "vacancies"]), xytext=(5, 5),
                        textcoords="offset points", fontsize=7)
    ax.set(xlabel="Unemployment rate, 16+ (%)", ylabel="Vacancies (thousands)",
           title="UK Beveridge curve: vacancies vs unemployment, 2001 to latest"); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(CHARTS / "03_beveridge_curve.png"); plt.close()
    vu = uk["vacancies_per_unemployed"].dropna()
    F["tightness"] = {"v_per_u_pre_covid": at(vu, pre), "v_per_u_peak": float(vu.max()), "v_per_u_peak_period": lfs_label(vu.idxmax()),
                      "v_per_u_latest": float(vu.iloc[-1]), "u_per_v_latest": float(1 / vu.iloc[-1]),
                      "u_per_v_2011_avg": float(1 / vu.loc["2011"].mean()), "latest_period": lfs_label(vu.index[-1])}

    fig, ax = plt.subplots(figsize=(10, 4))
    upv = uk["unemployed_per_vacancy"].dropna()
    ax.plot(upv.index, upv, color="#9467bd"); shade(ax)
    ax.set_title("Unemployed people per vacancy (MGSC / AP2Y): lower = tighter labour market", loc="left", fontsize=10)
    ax.annotate(f"{upv.iloc[-1]:.2f}", (upv.index[-1], upv.iloc[-1]), xytext=(5, 0), textcoords="offset points")
    ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(CHARTS / "04_unemployed_per_vacancy.png"); plt.close()

    # ---- 4. Real pay ----
    g = uk[["awe_total_growth", "awe_regular_growth", "cpi_annual_rate", "real_total_growth_own", "awe_real_total_growth_ons"]].dropna(subset=["awe_total_growth"])
    real = uk["awe_real_total_pay"].dropna()
    pre_gfc_peak = real.loc[:"2010"]
    neg = g["real_total_growth_own"].dropna() < 0
    runs = (neg != neg.shift()).cumsum()
    longest = neg[neg].groupby(runs[neg]).size()
    lr = runs[neg][runs[neg] == longest.idxmax()].index
    recent = g.loc["2021":]
    cpi_peak = uk["cpi_annual_rate"].loc["2021":].dropna()
    F["pay"] = {"nominal_awe_latest": float(uk["awe_total_pay"].dropna().iloc[-1]),
                "nominal_awe_2000": float(uk["awe_total_pay"].dropna().iloc[0]),
                "real_awe_latest": float(real.iloc[-1]), "real_awe_pre_gfc_peak": float(pre_gfc_peak.max()),
                "real_awe_pre_gfc_peak_month": f"{pre_gfc_peak.idxmax():%b %Y}",
                "real_pay_first_exceeds_2008_peak": next((f"{d:%b %Y}" for d, x in real.loc["2009":].items() if x > pre_gfc_peak.max()), None),
                "real_pay_last_below_2008_peak": f"{real[real <= pre_gfc_peak.max()].index[-1]:%b %Y}",
                "real_awe_jan_2000": float(real.iloc[0]),
                "real_growth_since_2000_pct": 100 * (real.iloc[-1] / real.iloc[0] - 1),
                "real_growth_since_2008_peak_pct": 100 * (real.iloc[-1] / pre_gfc_peak.max() - 1),
                "longest_real_fall_run_months": int(longest.max()), "longest_real_fall_from": f"{lr[0]:%b %Y}",
                "longest_real_fall_to": f"{lr[-1]:%b %Y}",
                "real_growth_low_2021plus": float(recent["real_total_growth_own"].min()),
                "real_growth_low_month": f"{recent['real_total_growth_own'].idxmin():%b %Y}",
                "cpi_peak": float(cpi_peak.max()), "cpi_peak_month": f"{cpi_peak.idxmax():%b %Y}",
                "nominal_growth_latest": float(g["awe_total_growth"].iloc[-1]),
                "regular_growth_latest": float(g["awe_regular_growth"].iloc[-1]),
                "cpi_3m_latest": float(uk["cpi_annual_rate_3m"].loc[g.index[-1]]),
                "real_growth_own_latest": float(g["real_total_growth_own"].iloc[-1]),
                "real_growth_ons_latest": float(g["awe_real_total_growth_ons"].iloc[-1]),
                "cpi_latest": float(uk["cpi_annual_rate"].dropna().iloc[-1]),
                "cpi_latest_month": f"{uk['cpi_annual_rate'].dropna().index[-1]:%b %Y}"}

    fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
    axes[0].plot(g.index, g["awe_total_growth"], label="Nominal total pay growth [KAC3]", color="#1f77b4")
    axes[0].plot(g.index, uk.loc[g.index, "cpi_annual_rate_3m"], label="CPI inflation, 3-month avg [D7G7]", color="#d62728")
    axes[0].fill_between(g.index, g["real_total_growth_own"], 0, where=g["real_total_growth_own"] < 0, color="#d62728", alpha=0.25,
                         label="Real pay falling")
    axes[0].fill_between(g.index, g["real_total_growth_own"], 0, where=g["real_total_growth_own"] >= 0, color="#2ca02c", alpha=0.2,
                         label="Real pay rising")
    axes[0].axhline(0, color="k", lw=0.8); axes[0].set_title("Annual pay growth vs inflation (%)", loc="left", fontsize=10)
    axes[0].legend(fontsize=8, ncol=2)
    axes[1].plot(real.index, real, color="#2ca02c")
    axes[1].axhline(pre_gfc_peak.max(), ls="--", color="k", lw=0.8)
    axes[1].text(real.index[0], pre_gfc_peak.max() + 8, f"pre-2008 peak £{pre_gfc_peak.max():.0f} ({pre_gfc_peak.idxmax():%b %Y})", fontsize=8)
    axes[1].set_title(f"Real average weekly total pay, £ in {uk['cpi_index'].dropna().index[-1]:%b %Y} prices (KAB9 / CPI D7BT)",
                      loc="left", fontsize=10)
    shade(axes[1]); fig.tight_layout(); fig.savefig(CHARTS / "05_real_pay.png"); plt.close()

    # ---- 5. Regions ----
    latest_reg = reg.dropna().iloc[-1].sort_values()
    lon_gap = (reg["London"] - reg["UK"]).dropna()
    F["regions"] = {"period": lfs_label(reg.dropna().index[-1]), "latest": latest_reg.round(1).to_dict(),
                    "london_rank_highest": int(latest_reg.drop("UK").rank(ascending=False)["London"]),
                    "london_minus_uk_latest_pp": float(lon_gap.iloc[-1]),
                    "london_minus_uk_avg_2000_2019_pp": float(lon_gap.loc[:"2019"].mean()),
                    "london_minus_uk_avg_2022_plus_pp": float(lon_gap.loc["2022":].mean()),
                    "london_employment_rate_latest": float(uk["london_employment_rate"].dropna().iloc[-1]),
                    "uk_employment_rate_latest": at(e, last_lfs),
                    "london_employment_rate_2000": float(uk["london_employment_rate"].dropna().iloc[0]),
                    "uk_employment_rate_2000": float(e.iloc[0]),
                    "london_inactivity_latest": float(uk["london_inactivity_rate"].dropna().iloc[-1]),
                    "london_inactivity_2000": float(uk["london_inactivity_rate"].dropna().iloc[0]),
                    "uk_inactivity_2000": float(i.iloc[0]), "uk_inactivity_latest": at(i, last_lfs)}

    fig, ax = plt.subplots(figsize=(8, 5))
    cols = ["#d62728" if r == "London" else ("#333333" if r == "UK" else "#9ecae1") for r in latest_reg.index]
    ax.barh(latest_reg.index, latest_reg.values, color=cols)
    for k, (r, val) in enumerate(latest_reg.items()): ax.text(val + 0.05, k, f"{val:.1f}%", va="center", fontsize=8)
    ax.set(xlabel="Unemployment rate (%)", title=f"Unemployment rate by region, {F['regions']['period']}")
    fig.tight_layout(); fig.savefig(CHARTS / "06_regional_unemployment.png"); plt.close()

    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    pairs = [(reg["London"], reg["UK"], "Unemployment rate (%)"),
             (uk["london_employment_rate"], uk["employment_rate"], "Employment rate 16-64 (%)"),
             (uk["london_inactivity_rate"], uk["inactivity_rate"], "Inactivity rate 16-64 (%)")]
    for ax, (lo, ukk, t) in zip(axes, pairs):
        lo, ukk = lo.dropna(), ukk.dropna()
        ax.plot(lo.index, lo, color="#d62728", label="London"); ax.plot(ukk.index, ukk, color="#333333", label="UK")
        ax.set_title(t, loc="left", fontsize=10); ax.axvspan(*COVID, color="grey", alpha=0.15)
    axes[0].legend(fontsize=8); fig.suptitle("London vs UK"); fig.tight_layout()
    fig.savefig(CHARTS / "07_london_vs_uk.png"); plt.close()

    (ROOT / "key_findings.json").write_text(json.dumps(F, indent=2, default=float))
    print(json.dumps(F, indent=2, default=float))


if __name__ == "__main__":
    main()
