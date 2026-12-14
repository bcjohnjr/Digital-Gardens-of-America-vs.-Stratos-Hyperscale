#!/usr/bin/env python3
"""figures_v23.py -- Figure 4 (latency and content delivery) and Figure 5 (frontier training time and batch sensitivity).
Run from the repository root after dga_network.py, run_v19.py, training_v23.py and latency_v23.py.
Writes Fig4_latency_delivery_v23.{png,tiff} and Fig5_frontier_training_v23.{png,tiff}.
No text is drawn on bars or data marks; values sit beside their marks."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 8,
                     "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 600, "savefig.bbox": "tight", "legend.frameon": False})

STYLE = {  # colour, marker
    "Stratos-type campus (SMF)": ("#6B6B6B", "s"),
    "Digital Gardens (SMF)": ("#009E73", "o"),
    "Digital Gardens (hollow-core fibre)": ("#56B4E9", "D"),
    "Orbital, direct terminal": ("#0072B2", "^"),
    "Orbital, via ground gateway": ("#E69F00", "<"),
    "Orbital, distant compute satellite": ("#CC79A7", "v"),
}
ORDER = ["Seattle, WA", "Portland, OR", "Spokane, WA", "Salt Lake City, UT", "Los Angeles, CA", "Chicago, IL", "New York, NY"]


def fig4():
    L = pd.read_csv(HERE / "latency_v23.csv")
    P = json.loads((HERE / "latency_v23_parameters.json").read_text())
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 4.0), gridspec_kw=dict(width_ratios=[1.0, 1.0]))
    y = {c: i for i, c in enumerate(reversed(ORDER))}
    offs = dict(zip(STYLE, [0.25, 0.15, 0.05, -0.05, -0.15, -0.25]))
    for arch, (col, mk) in STYLE.items():
        k = L[L.architecture == arch]
        a.scatter(k.rtt_ms, [y[u] + offs[arch] for u in k.user], color=col, marker=mk, s=22, label=arch, zorder=3)
    a.set_yticks(list(y.values())); a.set_yticklabels(list(y.keys()))
    a.set_xlabel("Network round trip per request (ms)")
    a.set_title("Round trip depends on user location", loc="left")
    a.set_xlim(0, L.rtt_ms.max() * 1.08); a.grid(axis="x", alpha=0.25)
    a.legend(loc="upper left", bbox_to_anchor=(-0.45, -0.2), ncol=3, handletextpad=0.3, columnspacing=0.8)
    # (b) time to first token = network round trip + prompt processing, for a regional and a distant user
    pre_ms = 1000 * P["prompt_tokens"]["v"] / P["prefill_tokens_per_s"]["v"]
    short = {"Stratos-type campus (SMF)": "Stratos-type", "Digital Gardens (SMF)": "Digital Gardens",
             "Digital Gardens (hollow-core fibre)": "Digital Gardens, HCF", "Orbital, direct terminal": "Orbital, terminal",
             "Orbital, via ground gateway": "Orbital, gateway", "Orbital, distant compute satellite": "Orbital, distant"}
    rows = []
    for city in ("Seattle, WA", "New York, NY"):
        for arch in STYLE:
            r = L[(L.user == city) & (L.architecture == arch)].iloc[0]
            rows.append((f"{city.split(',')[0]}: {short[arch]}", r.rtt_ms))
    yy = list(range(len(rows)))[::-1]
    net_ms = [v for _, v in rows]
    b.barh(yy, net_ms, color="#7F3C8D", height=0.62, label="Network round trip")
    b.barh(yy, [pre_ms] * len(rows), left=net_ms, color="#BBBBBB", height=0.62, label=f"Prompt processing ({P['prompt_tokens']['v']:,} tokens)")
    for yi, n in zip(yy, net_ms):
        b.text(n + pre_ms + 4, yi, f"{n + pre_ms:.0f} ms", va="center", fontsize=7)
    b.set_yticks(yy); b.set_yticklabels([n for n, _ in rows])
    b.set_xlim(0, (max(net_ms) + pre_ms) * 1.22); b.set_xlabel("Time to first token (ms)")
    b.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=1)
    for ax, letter in ((a, "a"), (b, "b")):
        ax.text(-0.02, 1.06, letter, transform=ax.transAxes, fontweight="bold", fontsize=10, ha="right")
    fig.subplots_adjust(wspace=0.85)
    return fig


def fig5():
    T = pd.read_csv(HERE / "training_v23.csv")
    S = pd.read_csv(HERE / "dga_training_sensitivity.csv")
    run = [m for m in T.model.unique() if m.startswith("DGA-scale")][0]
    k = T[T.model == run]
    c = lambda cfg: k[k.configuration == cfg]
    pick = [
        ("Stratos-type campus", c("single campus, whole fleet, conservative overlap"), "#6B6B6B", "s"),
        ("DGA, Spectrum-XGS, optimistic", c("synchronous every step, Spectrum-XGS, SMF, optimistic overlap"), "#009E73", "o"),
        ("DGA, Spectrum-XGS, conservative", c("synchronous every step, Spectrum-XGS, SMF, conservative overlap"), "#009E73", "o"),
        ("DGA, XGS + hollow-core, conservative", c("synchronous every step, Spectrum-XGS, HCF, conservative overlap"), "#56B4E9", "D"),
        ("DGA, standard Ethernet, conservative", c("synchronous every step, off-the-shelf Ethernet, SMF, conservative overlap"), "#E69F00", "P"),
        ("DGA, DiLoCo (convergence unverified)", c("DiLoCo outer sync every 10 steps, Spectrum-XGS, SMF"), "#009E73", "X"),
    ]
    for l in (0.2, 1.0, 10.0):
        sel = k[k.architecture.str.startswith("Orbital") & (k.link_tbps == l) & k.configuration.str.contains("mesh-derived")
                & k.configuration.str.startswith("synchronous") & k.configuration.str.contains("optimistic")]
        pick.append((f"Orbital, {l:g} Tb/s links" + (" (Starlink today)" if l == 0.2 else ""), sel, "#0072B2", "^"))
    sel = k[k.architecture.str.startswith("Orbital") & (k.link_tbps == 0.2) & k.configuration.str.contains("mesh-derived") & k.configuration.str.startswith("DiLoCo outer sync every 10 ")]
    pick.append(("Orbital, 0.2 Tb/s links, DiLoCo", sel, "#0072B2", "X"))
    fig, (a, b) = plt.subplots(1, 2, figsize=(5.5, 3.8), gridspec_kw=dict(width_ratios=[1.0, 1.0]))
    for i, (name, sel, col, mk) in enumerate(pick):
        d = float(sel.training_days.iloc[0]); yi = len(pick) - 1 - i
        a.scatter([d], [yi], color=col, marker=mk, s=32, zorder=3)
        a.text(d + 22, yi, f"{d:,.0f} d", va="center", fontsize=8)
    a.set_yticks(range(len(pick))); a.set_yticklabels([p[0] for p in reversed(pick)])
    a.set_xlim(0, 600); a.axvline(float(pick[0][1].training_days.iloc[0]), color="#BBBBBB", lw=0.8, zorder=1)
    a.set_xlabel("Days to train (fleet-scaled batch)"); a.grid(axis="x", alpha=0.25)
    a.set_title("Training time by architecture", loc="left")
    # (b) global batch sensitivity, Spectrum-XGS, conservative overlap
    x = S[(S.network == "Spectrum-XGS") & (S.overlap_case == "conservative overlap")]
    cam = x[x.backbone_tbps == 409.6].sort_values("global_batch_tokens")
    b.plot(cam.global_batch_tokens / 1e6, cam.single_campus_days, color="#6B6B6B", marker="s", ms=4, label="Stratos-type campus")
    for cap, col, ls in ((409.6, "#009E73", "-"), (100, "#009E73", "--")):
        q = x[x.backbone_tbps == cap].sort_values("global_batch_tokens")
        b.plot(q.global_batch_tokens / 1e6, q.training_days, color=col, ls=ls, marker="o", ms=4, label=f"DGA, {cap:g} Tb/s backbone")
    b.set_xscale("log"); b.set_yscale("log")
    b.set_xticks([16, 64, 256, 1350]); b.set_xticklabels(["16M", "64M", "256M", "1.35B"])
    b.set_yticks([100, 300, 1000, 3000, 10000]); b.set_yticklabels(["100", "300", "1k", "3k", "10k"])
    b.set_xlabel("Global batch (tokens per optimizer step)"); b.set_ylabel("Days to train (log)")
    b.set_title("")
    b.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.08), ncol=1); b.grid(alpha=0.25)
    for ax, letter in ((a, "a"), (b, "b")):
        ax.text(-0.02, 1.06, letter, transform=ax.transAxes, fontweight="bold", fontsize=10, ha="right")
    fig.subplots_adjust(wspace=0.55)
    return fig


def save(fig, stem):
    fig.savefig(HERE / f"{stem}.png")
    fig.savefig(HERE / f"{stem}.tiff", pil_kwargs={"compression": "tiff_lzw"})
    return fig


if __name__ == "__main__":
    save(fig4(), "Fig4_latency_delivery_v23")
    save(fig5(), "Fig5_frontier_training_v23")
    print("wrote Fig4_latency_delivery_v23 and Fig5_frontier_training_v23")
