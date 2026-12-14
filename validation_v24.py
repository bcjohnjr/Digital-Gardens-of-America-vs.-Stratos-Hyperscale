#!/usr/bin/env python3
"""validation_v24.py -- v2.4 validation of the terrestrial model against observations.

1. Wind: compares the calibrated ERA5 six-area DGA wind fleet (same code and calibration as dga_model.py) with Bonneville
   Power Administration balancing-authority wind generation, 2010-2025 (hourly files from bpa_tidy.py). BPA installed
   capacity is approximated by a rolling 30-day 99.5th percentile of output, as in dga_model.bpa_validation.
2. River temperature: compares USGS daily-maximum water temperature (statistic 00001) with the model's fallback
   'daily mean + diel offset' on paired days, and counts days at or above the Washington criterion both ways.

Inputs (repository root): dga_era5_*.csv.gz, dga_wind_sites.csv, dga_bpa_wind_load_<year>.csv.gz,
dga_usgs_<site>_00010.csv, dga_usgs_<site>_00010max.csv, dga_parameters.json.
Outputs: validation_wind_v24.csv, validation_wind_monthly_v24.csv, validation_wind_diurnal_v24.csv,
validation_wind_by_year_v24.csv, validation_river_v24.csv, validation_bpa_shape_consequence_v24.csv, FigS11_validation_v24.png.
(The consequence table reads dga_results.json and headline_v19.csv: run dga_model.py and run_v19.py first.)

    python validation_v24.py
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CALM = 0.05
RIVER_SITES = {  # temperature gauge: (system, reach label, criterion C) -- from dga_river_map.json
    "12500450": ("Yakima", "Yakima upper", 21.0),
    "12507573": ("Yakima", "Yakima lower", 21.0),
    "12514400": ("Columbia", "Columbia Tri-Cities", 20.0),
    "14105700": ("Columbia", "Columbia Gorge (The Dalles)", 20.0),
    "453439122223900": ("Columbia", "Columbia below Bonneville", 20.0),
}


def era5_fleet():
    import dga_model as M
    P = M.load_params(); nodes = M.load_nodes(); sites = pd.read_csv(HERE / "dga_wind_sites.csv"); y0, y1 = P["years"]
    wx, missing = M.load_weather(nodes, sites, y0, y1)
    if wx is None:
        raise SystemExit(f"ERA5 files missing: {missing[:5]}")
    weights = sites.set_index("wind_site").max_gw / sites.max_gw.sum()
    fleet = lambda b: sum(M.wind_cf_from_era5(wx["wind"][s], losses=P["dga.wind_losses"], beta=b) * weights[s] for s in sites.wind_site)
    lo, hi = 0.8, 3.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fleet(mid).mean() < P["dga.wind_target_cf"] else (lo, mid)
    beta = (lo + hi) / 2
    e = pd.Series(fleet(beta), index=pd.DatetimeIndex(wx["time"])).tz_localize("UTC").tz_convert("America/Los_Angeles").tz_localize(None)
    return e[~e.index.duplicated()], beta


def bpa_cf():
    files = sorted(HERE.glob("dga_bpa_wind_load_*.csv.gz"))
    if not files:
        raise SystemExit("no dga_bpa_wind_load_*.csv.gz files - run: python bpa_tidy.py")
    b = pd.concat([pd.read_csv(f, index_col=0, parse_dates=True) for f in files]).sort_index()
    w = b["bpa_wind_mw"].clip(lower=0); w = w[~w.index.duplicated()]
    cap = w.rolling("30D", min_periods=240).quantile(0.995).replace(0, np.nan)
    return (w / cap).clip(0, 1)


def calm_runs(x):
    lo = (x < CALM).astype(int); g = (lo.diff() != 0).cumsum()
    r = lo.groupby(g).agg(["first", "size"])
    return r.loc[r["first"] == 1, "size"]


def wind():
    e, beta = era5_fleet(); b = bpa_cf()
    j = pd.concat([e.rename("era5"), b.rename("bpa")], axis=1, join="inner").dropna()
    rE, rB = calm_runs(j.era5), calm_runs(j.bpa)
    m = dict(hours=len(j), speed_scale=beta, r_hourly=j.corr().iloc[0, 1], r_daily=j.resample("D").mean().corr().iloc[0, 1],
             r_monthly=j.resample("ME").mean().corr().iloc[0, 1], r_diurnal=j.groupby(j.index.hour).mean().corr().iloc[0, 1],
             r_month_of_year=j.groupby(j.index.month).mean().corr().iloc[0, 1],
             mean_cf_era5=j.era5.mean(), mean_cf_bpa_proxy=j.bpa.mean(),
             calm_share_era5=(j.era5 < CALM).mean(), calm_share_bpa=(j.bpa < CALM).mean(),
             longest_calm_h_era5=int(rE.max()), longest_calm_h_bpa=int(rB.max()),
             share_hours_in_calms_ge24h_era5=rE[rE >= 24].sum() / len(j), share_hours_in_calms_ge24h_bpa=rB[rB >= 24].sum() / len(j),
             ramp_p99_era5=j.era5.diff().abs().quantile(0.99), ramp_p99_bpa=j.bpa.diff().abs().quantile(0.99))
    pd.DataFrame([dict(metric=k, value=v) for k, v in m.items()]).to_csv(HERE / "validation_wind_v24.csv", index=False)
    j.groupby(j.index.month).mean().rename_axis("month").to_csv(HERE / "validation_wind_monthly_v24.csv")
    j.groupby(j.index.hour).mean().rename_axis("hour_pacific").to_csv(HERE / "validation_wind_diurnal_v24.csv")
    yy = j.groupby(j.index.year).mean(); yy["r_hourly"] = j.groupby(j.index.year).apply(lambda g: g.corr().iloc[0, 1])
    yy.rename_axis("year").to_csv(HERE / "validation_wind_by_year_v24.csv")
    return m, j, rE, rB


def _rd(p):
    d = pd.read_csv(p); s = pd.to_numeric(d["value"], errors="coerce"); s.index = pd.to_datetime(d["date"])
    return s[~s.index.duplicated()].sort_index()


def river():
    P = json.loads((HERE / "dga_parameters.json").read_text())["river"]
    off = {"Columbia": P["diel_offset_columbia_c"]["v"], "Yakima": P["diel_offset_yakima_c"]["v"]}
    rows = []
    for s, (sysn, name, crit) in RIVER_SITES.items():
        fmax, fmean = HERE / f"dga_usgs_{s}_00010max.csv", HERE / f"dga_usgs_{s}_00010.csv"
        if not (fmax.exists() and fmean.exists()):
            continue
        j = pd.concat([_rd(fmax).rename("max"), _rd(fmean).rename("mean")], axis=1, join="inner").dropna()
        d = j["max"] - j["mean"]; js = j[j.index.month.isin([7, 8, 9])]; ds = js["max"] - js["mean"]
        obs, mod = j["max"] >= crit, (j["mean"] + off[sysn]) >= crit
        rows.append(dict(site=s, reach=name, system=sysn, paired_days=len(j), first=str(j.index.min().date()), last=str(j.index.max().date()),
                         model_offset_c=off[sysn], obs_mean_offset_c=d.mean(), obs_p90_offset_c=d.quantile(0.9),
                         jas_days=len(js), jas_mean_offset_c=ds.mean(), jas_p90_offset_c=ds.quantile(0.9), criterion_c=crit,
                         days_ge_crit_observed=int(obs.sum()), days_ge_crit_model=int(mod.sum()), exceedance_agreement=(obs == mod).mean()))
    T = pd.DataFrame(rows); T.to_csv(HERE / "validation_river_v24.csv", index=False)
    return T


def consequence():
    """Cost and carbon if the portfolio is re-optimised on BPA's observed fleet shape (dga_model wind_profiles)."""
    r = json.loads((HERE / "dga_results.json").read_text()); H = pd.read_csv(HERE / "headline_v19.csv")
    bp = r["wind_profiles"].get("BPA observed fleet shape, scaled to 32% CF")
    if bp is None:
        return None
    lw = r["dga_low_wind_reoptimised"]; c0, c1 = lw["central_annual_cost_usd"], bp["annual_cost_usd"]
    dga = H[H.platform == "Digital Gardens"].iloc[0]; st = H[H.platform == "Stratos-type"].iloc[0]
    new_cost = dga.cost_usd_per_trillion + (c1 - c0) / (dga.annual_tokens / 1e12)
    k0, k1, gas = r["dga_dispatch"]["carbon_total_mt"], bp["carbon_mt"], r["headline"]["stratos_type_gas_same_service_mt"]
    out = dict(central_portfolio_cost_busd=c0 / 1e9, bpa_portfolio_cost_busd=c1 / 1e9, portfolio_cost_change_pct=100 * (c1 / c0 - 1),
               premium_central_pct=dga.premium_vs_stratos_pct, premium_bpa_pct=100 * (new_cost / st.cost_usd_per_trillion - 1),
               carbon_central_mt=k0, carbon_bpa_mt=k1, carbon_change_pct=100 * (k1 / k0 - 1), ratio_central=k0 / gas, ratio_bpa=k1 / gas,
               central_portfolio_unserved_gwh_on_bpa_shape=bp["central_portfolio_unserved_gwh"],
               bpa_portfolio=f"{bp['wind_gw']} GW wind, {bp['pv_gw']} GW PV, {bp['battery_gwh']} GWh storage")
    pd.DataFrame([out]).to_csv(HERE / "validation_bpa_shape_consequence_v24.csv", index=False)
    return out


def cf_sensitivity():
    """v2.5: supply-portfolio cost and carbon for every wind case, on one basis (size_portfolio's annualized cost)."""
    r = json.loads((HERE / "dga_results.json").read_text()); H = pd.read_csv(HERE / "headline_v19.csv")
    dga = H[H.platform == "Digital Gardens"].iloc[0]; st = H[H.platform == "Stratos-type"].iloc[0]
    gas = r["headline"]["stratos_type_gas_same_service_mt"]; lw = r["dga_low_wind_reoptimised"]; c0 = lw["central_annual_cost_usd"]
    cases = {"ERA5 32% (central)": (c0, r["dga_dispatch"]["carbon_total_mt"], r["dga_dispatch"]),
             "BPA shape 32% (capped)": (None, None, r["wind_profiles"].get("BPA observed fleet shape, scaled to 32% CF")),
             "ERA5 28%": (lw["annual_cost_usd"], lw["carbon_total_mt"], lw),
             "ERA5 24%": (None, None, r["wind_profiles"].get("ERA5 scaled to 24% CF"))}
    rows = []
    for k, (c, k_mt, d) in cases.items():
        if d is None:
            continue
        c = d["annual_cost_usd"] if c is None else c; k_mt = d["carbon_mt"] if k_mt is None else k_mt
        cost = dga.cost_usd_per_trillion + (c - c0) / (dga.annual_tokens / 1e12)
        rows.append(dict(case=k, wind_gw=d["wind_gw"], pv_gw=d["pv_gw"], battery_gwh=d["battery_gwh"], portfolio_cost_busd=c / 1e9,
                         portfolio_cost_change_pct=100 * (c / c0 - 1), premium_pct=100 * (cost / st.cost_usd_per_trillion - 1),
                         carbon_mt=k_mt, ratio_to_gas=k_mt / gas))
    out = pd.DataFrame(rows); out.to_csv(HERE / "validation_wind_cf_sensitivity_v25.csv", index=False)
    return out


def figure(j, rE, rB, T):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8, "xtick.labelsize": 7,
                         "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                         "axes.titlelocation": "left"})
    mo, di = j.groupby(j.index.month).mean(), j.groupby(j.index.hour).mean(); C = ["#1f5aa6", "#b3591d"]
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.2))
    a = ax[0, 0]; a.plot(mo.index, mo.era5, "-o", color=C[0], ms=3, label="ERA5 model fleet"); a.plot(mo.index, mo.bpa, "--s", color=C[1], ms=3, label="BPA observed")
    a.set_xticks(range(1, 13)); a.set_xticklabels(list("JFMAMJJASOND")); a.set_ylabel("Capacity factor"); a.set_title("Season: monthly mean"); a.set_ylim(0, 0.5); a.legend(loc="lower center")
    a = ax[0, 1]; a.plot(di.index, di.era5, "-", color=C[0]); a.plot(di.index, di.bpa, "--", color=C[1]); a.set_xticks([0, 6, 12, 18, 23])
    a.set_xlabel("Hour (Pacific)"); a.set_ylabel("Capacity factor"); a.set_title("Diurnal shape"); a.set_ylim(0, 0.5)
    a = ax[1, 0]
    for r, c, ls in ((rE, C[0], "-"), (rB, C[1], "--")):
        L = np.arange(1, int(r.max()) + 1); a.plot(L, [r[r >= x].sum() / len(j) for x in L], ls, color=c)
    a.set_yscale("log"); a.set_ylim(5e-4, 0.5); a.set_xlim(0, 250); a.set_xlabel("Calm run length (h, CF < 0.05)"); a.set_ylabel("Share of hours"); a.set_title("Lulls: BPA has more long calms")
    a = ax[1, 1]; x = np.arange(len(T))
    a.bar(x - 0.2, T.jas_mean_offset_c, 0.4, color="#4d4d4d", label="Observed (Jul-Sep)")
    a.bar(x + 0.2, T.model_offset_c, 0.4, color="white", edgecolor="#4d4d4d", hatch="///", label="Model assumption")
    a.set_xticks(x); a.set_xticklabels(["Yak. up", "Yak. low", "Tri-Cities", "Dalles", "L. Col."][:len(T)])
    a.set_ylabel("Daily max − mean (°C)"); a.set_title("River diel offset"); a.set_ylim(0, 2.0); a.legend(loc="upper right")
    for k, l in zip(ax.flat, "abcd"):
        k.text(-0.18, 1.02, l, transform=k.transAxes, fontweight="bold", fontsize=10, va="bottom")
    fig.tight_layout(); fig.savefig(HERE / "FigS11_validation_v24.png", dpi=400, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    m, j, rE, rB = wind()
    for k, v in m.items():
        print(f"{k}: {v:.4f}" if isinstance(v, float) else f"{k}: {v}")
    T = river(); print(T.round(3).to_string())
    print(consequence())
    print(cf_sensitivity().round(4).to_string())
    figure(j, rE, rB, T)
