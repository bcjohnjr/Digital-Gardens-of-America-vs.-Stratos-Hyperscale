#!/usr/bin/env python3
"""dga_figures.py -- builds manuscript figures (PNG 300 dpi + PDF) from dga_results.json. Run after dga_model.py."""
import json, os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(os.environ.get("DGA_DIR", Path(__file__).resolve().parent))
R = json.loads((HERE / "dga_results.json").read_text())
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6"
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.labelsize": 10.5, "xtick.labelsize": 10, "ytick.labelsize": 10, "legend.fontsize": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF})
PENDING = R["status"]["hourly"] == "PENDING_DATA"
TAG = " (pre-dispatch screening)" if PENDING else ""


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(HERE / f"{name}.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)


def grid(ax, axis="x"):
    ax.grid(axis=axis, color=GRID, lw=0.6); ax.set_axisbelow(True)


# Figure 1A -- v1.5 headline: DGA vs Stratos on IT carbon, IT water and community carbon
NC, WT, CC0 = R.get("net_claim"), R.get("it_water"), R.get("community_carbon")
if NC and WT and CC0:
    fig, axs = plt.subplots(1, 4, figsize=(9.0, 2.7), gridspec_kw=dict(wspace=0.95))
    names = ["Stratos 7.5 GW", "Stratos-type gas,\nDGA's IT load", "DGA"]
    panels = [("IT carbon\n(Mt CO$_2$e/yr)", [NC["stratos_75gw_mt"], NC["stratos_same_service_it_mt"], NC["dga_it_mt"]], "{:.1f}"),
              ("IT freshwater from supply\n(thousand m$^3$/yr)", [WT["stratos_75gw_claim_m3"] / 1e3, WT["stratos_same_service_claim_m3"] / 1e3, WT["dga_m3"] / 1e3], "{:.0f}"),
              ("River water evaporated\nin-stream (thousand m$^3$/yr)", [0.0, 0.0, WT.get("dga_river_evap_m3", 0.0) / 1e3], "{:,.0f}"),
              ("Community emissions cut\n(Mt CO$_2$e/yr)", [0.0, 0.0, CC0["total_mt"]], "{:.2f}")]
    for ax, (title, v, fmt) in zip(axs, panels):
        yy = np.arange(3)[::-1]
        ax.barh(yy, v, color=[ORANGE, YELLOW, BLUE], height=0.6, edgecolor=SURF, lw=1.5)
        mx = max(v) if max(v) > 0 else 1
        for yi, val in zip(yy, v):
            ax.text(val + mx * 0.04, yi, fmt.format(val), va="center", fontsize=8, color=INK)
        ax.set_xlim(0, mx * 1.45); ax.set_title(title, fontsize=9, loc="left")
        ax.set_yticks(yy, names if ax is axs[0] else [""] * 3, fontsize=8.5); grid(ax)
    save(fig, "Figure_1a_three_way")

# Figure 1 -- annual carbon
S = R["stratos"]["cases"]; M = R["matched_gas"]
k = lambda gw, tech, ch4: f"{gw} | {tech} | {ch4}"
g75, g9 = "7.5 GW generation (application)", "9 GW full build (reported)"
rows = [("Stratos 9 GW, recip. engines, 2.3% CH4", S[k(g9, "reciprocating 44% HHV", "2.3% CH4")]["total_mt_co2e"], ORANGE),
        ("Stratos 9 GW, CCGT, 1% CH4", S[k(g9, "CCGT 57% HHV", "1% CH4")]["total_mt_co2e"], ORANGE),
        ("Stratos 7.5 GW, CCGT, 1% CH4", S[k(g75, "CCGT 57% HHV", "1% CH4")]["total_mt_co2e"], ORANGE),
        ("Stratos-type gas at DGA's service", list(M.values())[0]["total_mt_co2e"], YELLOW),
        ("Digital Gardens of America" + TAG, R["headline"]["dga_carbon_mt"], BLUE)]
fig, ax = plt.subplots(figsize=(7.0, 3.0))
y = np.arange(len(rows))[::-1]
ax.barh(y, [r[1] for r in rows], color=[r[2] for r in rows], height=0.6, edgecolor=SURF, lw=2)
xoff = {yi: r[1] for yi, r in zip(y, rows)}
if PENDING:
    xoff[y[-1]] = R["dga_portfolio_screening"]["high"]["carbon_total_mt"]
for yi, r in zip(y, rows):
    ax.text(xoff[yi] + 0.4, yi, f"{r[1]:.1f}", va="center", color=INK, fontsize=8)
if PENDING:
    lo, hi = R["dga_portfolio_screening"]["low"]["carbon_total_mt"], R["dga_portfolio_screening"]["high"]["carbon_total_mt"]
    ax.errorbar(R["headline"]["dga_carbon_mt"], y[-1], xerr=[[R["headline"]["dga_carbon_mt"] - lo], [hi - R["headline"]["dga_carbon_mt"]]], color=INK, capsize=3, lw=1)
ax.set_yticks(y, [r[0] for r in rows]); ax.set_xlabel("Mt CO$_2$e per year (combustion + upstream CH$_4$; DGA life-cycle partial)")
grid(ax); save(fig, "Figure_1_carbon")

# Figure 2 -- v1.5 heat-use design: delivered heat by sink (no heat pumps) and what is still rejected
A = R["dga_annual"]; HN = R.get("heat_network")
if HN:
    dl = sorted(HN["delivered_twh"].items(), key=lambda kv: kv[1])
    RV = R.get("heat_rejection_v16", {})
    rej = [("rejected: dryers run empty (no water)", RV.get("dryers_twh", 0.0)), ("rejected: in-river exchangers (no withdrawal)", RV.get("river_twh", 0.0)),
           ("rejected: dry coolers (no water)", RV.get("drycooler_twh", HN["dumped_twh"]))] if RV else [("rejected to dry coolers (no water)", HN["dumped_twh"])]
    labs = [k for k, _ in dl] + [k for k, _ in rej]
    vals = [v for _, v in dl] + [v for _, v in rej]
    cols = [GREEN] * len(dl) + ["#c9c8c3", BLUE, "#9c9b96"][-len(rej):] if len(rej) == 3 else [GREEN] * len(dl) + ["#9c9b96"]
    fig, ax = plt.subplots(figsize=(7.0, 5.0))
    yy = np.arange(len(vals))[::-1]
    ax.barh(yy, vals, color=cols, height=0.62, edgecolor=SURF, lw=1.5)
    for yi, v in zip(yy, vals):
        ax.text(v + 0.06, yi, f"{v:.2f}", va="center", fontsize=8, color=INK)
    ax.set_xlim(0, max(vals) * 1.18)
    ax.set_yticks(yy, labs, fontsize=8.5)
    ax.set_xlabel(f"TWh thermal per year from the 60 °C server loop (delivered {HN['delivered_total_twh']:.1f} of "
                  f"{HN['recoverable_twh']:.1f} recoverable = {100*HN['utilisation_of_recoverable']:.0f}%)", fontsize=9)
    grid(ax); save(fig, "Figure_2_heat_cascade")

# Figure 3 -- river limit
import importlib, sys; sys.path.insert(0, str(Path(__file__).resolve().parent)); import dga_model
Pp = dga_model.load_params(); tt = np.linspace(2, 23, 211)
rt = [dict(background_c=t, mw_th_per_1000_m3s=float(dga_model.river_allowance_mw(Pp, 1000.0, t))) for t in tt]
fig, ax = plt.subplots(figsize=(5.0, 3.0))
ax.plot([r["background_c"] for r in rt], [r["mw_th_per_1000_m3s"] for r in rt], color=BLUE, lw=2)
ax.axvline(20, color=INK2, lw=0.8, ls="--"); ax.text(20.15, max(r["mw_th_per_1000_m3s"] for r in rt) * 0.9, "20 °C criterion:\nno DGA warming\n(central case)", color=INK2, fontsize=7.5)
ax.set_xlabel("Background river temperature (°C), lower Columbia rule"); ax.set_ylabel("Permissible DGA heat rejection\n(MW$_{th}$ per 1,000 m$^3$ s$^{-1}$)")
grid(ax, "both"); save(fig, "Figure_3_river_limit")

# Figure 4 -- community carbon reductions (DGA vs Stratos) and programme budget
CC = R.get("community_carbon")
if CC:
    it = sorted(CC["items_mt"].items(), key=lambda kv: kv[1])
    fig, ax = plt.subplots(figsize=(7.0, 4.4))
    yy = np.arange(len(it))
    ax.barh(yy, [v for _, v in it], color=AQUA, height=0.62, edgecolor=SURF, lw=1.5)
    for yi, (_, v) in zip(yy, it):
        ax.text(v + 0.012, yi, f"{v:.2f}", va="center", fontsize=8, color=INK)
    ax.set_xlim(0, max(v for _, v in it) * 1.2)
    ax.set_yticks(yy, [k for k, _ in it], fontsize=8)
    ax.set_xlabel(f"Mt CO$_2$e per year avoided in the host communities (DGA total {CC['total_mt']:.2f}; Stratos 0)", fontsize=9)
    grid(ax); save(fig, "Figure_4a_community_carbon")
E = R["economics"]["cost_usd"]
keys = [("free produce + seafood operating cost", "Free produce + seafood (operating)"),
        ("food, seafood and seaweed capital (annuity)", "Greenhouse, RAS + seaweed capital"),
        ("free EVs and hybrids (annuity) + upkeep", "Free EVs + hybrids"),
        ("free hot water + heat network, dryers, digesters, PTES (annuity)", "Hot water + heat network, dryers,\ndigesters, storage"),
        ("chloramine dosing + monitoring, digester leak detection", "Chloramine + leak detection"),
        ("free biogas (upgrading + delivery)", "Free biogas"),
        ("renewable-fuel subsidy to residents", "Renewable-fuel subsidy"),
        ("Free From Fentanyl + recovery housing", "Free From Fentanyl +\nfree recovery housing"),
        ("Animal shelter and adoption center", "Animal shelter + adoption")]
vals = [E[x] / 1e6 for x, _ in keys]
fig, ax = plt.subplots(figsize=(7.0, 3.6))
yy = np.arange(len(vals))[::-1]
ax.barh(yy, vals, color=BLUE, height=0.6, edgecolor=SURF, lw=2)
for yi, v in zip(yy, vals):
    ax.text(v + max(vals) * 0.01, yi, f"${v:,.1f}M", va="center", fontsize=8, color=INK)
ax.set_xlim(0, max(vals) * 1.2)
ax.set_yticks(yy, [l for _, l in keys], fontsize=8.5); ax.set_xlabel("US$ million per year (screening)"); grid(ax)
save(fig, "Figure_4_community_budget")

# Figure 5 -- Low Carbon Cannabis
C = R["cannabis"]
fig, ax = plt.subplots(figsize=(5.0, 2.4))
ax.barh([2, 1, 0], [C["dga_kgco2e_per_kg"], C["threshold_kgco2e_per_kg"], 0], color=[GREEN, "#c9c8c3", SURF], height=0.55)
ax.barh(0, C["dga_kgco2e_per_kg"] * 0, color=SURF)
ax.plot([2283, 5184], [0, 0], color=ORANGE, lw=8, solid_capstyle="butt")
ax.set_xscale("log"); ax.set_xlim(10, 10000)
ax.set_yticks([2, 1, 0], ["DGA greenhouse (waste heat)", "Low Carbon Cannabis ceiling", "U.S. indoor range (Summers 2021)"])
for yi, v in ((2, C["dga_kgco2e_per_kg"]), (1, C["threshold_kgco2e_per_kg"])):
    ax.text(v * 1.1, yi, f"{v:,.0f}", va="center", fontsize=8)
ax.text(5184 * 1.05, 0, "2,283–5,184", va="center", fontsize=8)
ax.set_xlabel("kg CO$_2$e per kg dried flower (cradle-to-gate, log scale)"); grid(ax)
save(fig, "Figure_5_low_carbon_cannabis")

# Figure 6 -- jobs
W = R["workforce"]["fte"]
fig, ax = plt.subplots(figsize=(6.5, 2.6))
left = 0; cols = [BLUE, GREEN, MAGENTA, VIOLET, AQUA, YELLOW]
for (l, v), c in zip(W.items(), cols):
    ax.barh(1, v, left=left, color=c, edgecolor=SURF, lw=2, height=0.55, label=f"{l}: {v:,.0f}"); left += v
ax.barh(0, R["stratos"]["operating_jobs"], color=ORANGE, height=0.55, edgecolor=SURF, lw=2, label=f"Stratos (developer claim, 7.5 GW): {R['stratos']['operating_jobs']:,}")
ax.set_yticks([0, 1], ["Stratos", "DGA (2.995 GW)"]); ax.set_xlabel("Permanent operating jobs (FTE)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=2, frameon=False, fontsize=7); grid(ax)
save(fig, "Figure_6_jobs")
print("figures written")


# Supplementary figures (only when the hourly run exists)
if not PENDING and (HERE / "dga_hourly_dispatch_central.csv.gz").exists():
    import pandas as pd
    d = pd.read_csv(HERE / "dga_hourly_dispatch_central.csv.gz", index_col=0, parse_dates=True)
    # S1: monthly supply mix (mean over 2010-2025)
    m = d.groupby(d.index.month).mean() / 1000
    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    layers = [("wind", "Wind", BLUE), ("pv", "Solar PV", YELLOW), ("dis", "Battery", VIOLET), ("bio", "Biogas", GREEN),
              ("imp", "Grid imports", "#9c9b96"), ("b100", "B100", MAGENTA), ("hvo", "HVO", ORANGE)]
    bottom = np.zeros(12)
    for k, lab, c in layers:
        v = (m[k] - (m["ch"] if k == "dis" else 0) * 0).to_numpy() if k != "wind" and k != "pv" else (m[k] - (m["exp"] + m["curt"] + m["ch"]) * (m[k] / (m["wind"] + m["pv"]))).to_numpy()
        ax.bar(m.index, v, bottom=bottom, color=c, edgecolor=SURF, lw=1, label=lab, width=0.75); bottom += v
    ax.plot(m.index, m["load"], color=INK, lw=1.5, marker="o", ms=3, label="Load")
    ax.set_xticks(range(1, 13), ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]); ax.set_ylabel("Mean GW, 2010–2025")
    ax.legend(ncol=4, fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12)); grid(ax, "y")
    save(fig, "Figure_S1_monthly_supply")
    # S2: worst 14-day stress window (largest HVO + import use)
    stress = (d["hvo"] + d["imp"] + d["b100"]).rolling(24 * 14).sum()
    end = stress.idxmax(); w = d.loc[end - pd.Timedelta(days=14):end] / 1000
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    ax.stackplot(w.index, w["wind"] - w["curt"] - w["exp"] - w["ch"] * 0, w["pv"], w["dis"], w["imp"], w["b100"] + w["hvo"] + w["bio"],
                 colors=[BLUE, YELLOW, VIOLET, "#9c9b96", ORANGE], labels=["Wind (used)", "Solar", "Battery", "Imports", "Renewable fuels"])
    ax.plot(w.index, w["load"], color=INK, lw=1.2, label="Load")
    ax.set_ylabel("GW"); ax.set_title(f"Hardest 14 days in 2010–2025 (ending {end:%d %b %Y})", fontsize=9, loc="left")
    import matplotlib.dates as mdates
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b")); ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
    ax.legend(ncol=6, fontsize=6.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1)); grid(ax, "y")
    save(fig, "Figure_S2_stress_window")
    # S3: heat delivered vs rejected by node
    n = pd.read_csv(HERE / "dga_node_heat_use.csv").merge(pd.read_csv(HERE / "dga_node_rejection.csv"), on="community")
    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    y = np.arange(len(n))[::-1]; left = np.zeros(len(n))
    for col, c, lab in (("delivered_twh_per_yr", GREEN, "delivered to heat uses"), ("dryers_twh", "#c9c8c3", "dryers run empty"),
                        ("river_twh", BLUE, "in-river exchangers"), ("drycooler_twh", "#9c9b96", "dry coolers")):
        ax.barh(y, n[col], left=left, color=c, height=0.65, edgecolor=SURF, lw=1, label=lab); left += n[col].to_numpy()
    ax.set_yticks(y, n["community"]); ax.set_xlabel("Loop heat, TWh per year"); ax.legend(frameon=False, fontsize=7, loc="lower right"); grid(ax)
    save(fig, "Figure_S3_river_by_node")
    print("supplementary figures written")


# Decomposition panel and composite display items (Science: <= 5 display items incl. Table 1)
if "architecture_decomposition" in R:
    D = R["architecture_decomposition"]["cells_mt"]
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    labs = ["Central, gas power,\ngas boilers", "Central, gas power,\nheat pumps", "Distributed, gas power,\nloop heat (no heat pumps)",
            "Central, renewable,\ngas boilers", "Central, renewable,\nheat pumps", "Distributed, renewable,\nloop heat (no heat pumps)"]
    vals = [D["central + gas power"], D["central + gas power, heat pumps"], D["distributed + gas power"],
            D["central + renewable power"], D["central + renewable power, heat pumps"], D["distributed + renewable power"]]
    cols = [ORANGE, ORANGE, ORANGE, BLUE, BLUE, BLUE]; hatch = ["", "..", "//", "", "..", "//"]
    yy = np.arange(6)[::-1]
    for yi, v, c, h in zip(yy, vals, cols, hatch):
        ax.barh(yi, v, color=c, hatch=h, edgecolor=SURF, lw=0.5, height=0.6)
        ax.text(v + 0.1, yi, f"{v:.2f}", va="center", fontsize=8)
    ax.set_xlim(0, max(vals) * 1.15)
    ax.set_yticks(yy, labs, fontsize=9); ax.set_xlabel(f"Mt CO$_2$e per year, same computing + same {R['architecture_decomposition']['heat_twh_th']:.1f} TWh$_{{th}}$ of heat services"); grid(ax)
    save(fig, "Figure_1b_decomposition")

from PIL import Image, ImageDraw, ImageFont
def composite(parts, name):
    ims = [Image.open(HERE / f"{p}.png").convert("RGB") for p in parts]
    W = max(i.width for i in ims); out = Image.new("RGB", (W, sum(i.height for i in ims) + 30 * len(ims)), SURF)
    try:
        fnt = ImageFont.truetype("DejaVuSans-Bold.ttf", 64)
    except Exception:
        fnt = ImageFont.load_default()
    y = 0; d = ImageDraw.Draw(out)
    for k, im in enumerate(ims):
        out.paste(im, (0, y + 30)); d.text((10, y), "ABCD"[k], fill=INK, font=fnt); y += im.height + 30
    out.save(HERE / f"{name}.png", dpi=(300, 300)); out.save(HERE / f"{name}.pdf", resolution=300)

if not PENDING:
    composite(["Figure_1a_three_way", "Figure_1_carbon", "Figure_1b_decomposition"], "Fig2_carbon_water_and_control")
    import shutil
    for ext in ("png", "pdf"):
        shutil.copy(HERE / f"Figure_map_system.{ext}", HERE / f"Fig1_system_map.{ext}")
    composite(["Figure_2_heat_cascade", "Figure_3_river_limit", "Figure_S3_river_by_node"], "Fig3_heat_and_river")
    composite(["Figure_S1_monthly_supply", "Figure_S2_stress_window"], "FigS_adequacy")
    composite(["Figure_4a_community_carbon", "Figure_4_community_budget"], "Fig4_community")
    print("composites written")
