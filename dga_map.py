#!/usr/bin/env python3
"""dga_map.py -- schematic system map: Washington, the Columbia/Yakima/Snake rivers, the 18 DGA nodes (sized by MW),
candidate wind areas and the dedicated fibre backbone (primary routes and diverse routes), with a route table.
Geography is hand-digitised at screening accuracy (no GIS layers are bundled); it is not survey-grade.
Run after dga_network.py."""
import json, math, os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import dga_network as net

HERE = Path(os.environ.get("DGA_DIR", Path(__file__).resolve().parent))
INK, INK2, SURF, LAND, OR_LAND, WATER, RIVER = "#0b0b0b", "#52514e", "#fcfcfb", "#f1efe8", "#f8f7f3", "#cfe6f8", "#3b8fd6"
FIB, DIV = "#6250d6", "#eb6834"
REG = {"Cowlitz / Lower Columbia": "#1baf7a", "Metro Columbia": "#2a78d6", "Columbia Gorge": "#e87ba4", "Yakima Basin": "#eda100", "Tri-Cities": "#008300"}
KX = math.cos(math.radians(47.0))
X = lambda lon: np.asarray(lon) * KX

WA = [(-124.73, 48.38), (-124.10, 48.18), (-123.80, 48.15), (-123.43, 48.12), (-123.10, 48.15), (-122.76, 48.12), (-123.05, 48.45),
      (-123.20, 48.70), (-123.05, 49.0), (-117.03, 49.0), (-117.04, 46.42), (-116.92, 46.0), (-118.99, 46.0)]
COLUMBIA = [(-124.05, 46.25), (-123.83, 46.22), (-123.55, 46.25), (-123.38, 46.20), (-123.20, 46.17), (-122.98, 46.10), (-122.88, 46.03),
            (-122.85, 46.00), (-122.80, 45.86), (-122.77, 45.80), (-122.75, 45.70), (-122.67, 45.62), (-122.45, 45.58), (-122.30, 45.55),
            (-122.10, 45.58), (-121.95, 45.63), (-121.85, 45.68), (-121.60, 45.71), (-121.48, 45.71), (-121.20, 45.62), (-120.90, 45.65),
            (-120.69, 45.71), (-120.20, 45.73), (-119.70, 45.86), (-119.30, 45.93), (-119.05, 46.00), (-118.95, 46.08), (-119.03, 46.20),
            (-119.12, 46.23), (-119.27, 46.28), (-119.32, 46.40), (-119.45, 46.60), (-119.62, 46.65), (-119.92, 46.64), (-119.98, 46.95),
            (-120.05, 47.15), (-120.00, 47.35), (-120.30, 47.42), (-120.15, 47.60), (-120.00, 47.85), (-119.85, 47.95), (-119.65, 48.00),
            (-119.40, 47.95), (-118.98, 47.96), (-118.60, 47.92), (-118.20, 47.90), (-118.15, 48.30), (-118.00, 48.60), (-117.75, 48.90), (-117.63, 49.0)]
COAST = [(-124.06, 46.28), (-124.06, 46.40), (-124.05, 46.60), (-124.08, 46.75), (-124.12, 46.95), (-124.17, 47.15), (-124.30, 47.40),
         (-124.43, 47.70), (-124.64, 47.91), (-124.72, 48.17), (-124.73, 48.38)]
SOUND = [(-123.05, 48.45), (-122.75, 48.60), (-122.55, 48.78), (-122.48, 48.70), (-122.50, 48.45), (-122.42, 48.20), (-122.30, 48.00),
         (-122.40, 47.72), (-122.35, 47.55), (-122.45, 47.30), (-122.65, 47.15), (-122.92, 47.05), (-122.95, 47.20), (-122.78, 47.38),
         (-122.70, 47.60), (-122.95, 47.62), (-123.10, 47.45), (-123.00, 47.85), (-122.80, 47.95), (-122.75, 48.15)]
GRAYS = [(-124.12, 46.92), (-123.85, 46.93), (-123.82, 47.00), (-124.12, 47.00)]
WILLAPA = [(-124.04, 46.40), (-123.90, 46.45), (-123.92, 46.70), (-124.03, 46.72)]
SNAKE = [(-119.03, 46.21), (-118.88, 46.25), (-118.54, 46.56), (-118.03, 46.58), (-117.43, 46.66), (-117.20, 46.42), (-117.04, 46.42), (-116.92, 46.00), (-116.85, 45.70)]
YAKIMA = [(-121.00, 47.20), (-120.55, 46.99), (-120.45, 46.80), (-120.50, 46.60), (-120.35, 46.45), (-120.10, 46.30), (-119.77, 46.21), (-119.49, 46.26), (-119.27, 46.25)]
WILLAMETTE = [(-122.77, 45.65), (-122.67, 45.52), (-122.60, 45.30)]
COWLITZ = [(-122.92, 46.10), (-122.90, 46.27), (-122.70, 46.45), (-122.30, 46.55)]
LEWIS = [(-122.78, 45.86), (-122.60, 45.93), (-122.30, 45.98)]

# label anchors in empty space (lon, lat, ha) -- ocean to the west, Oregon to the south, open plateau to the north-east
LAB = {"Longview": (-124.35, 46.62, "right"), "Kelso": (-124.35, 46.44, "right"), "Kalama": (-124.35, 46.26, "right"),
       "Woodland": (-124.35, 46.08, "right"), "Ridgefield": (-124.35, 45.90, "right"), "Vancouver": (-124.35, 45.72, "right"),
       "Camas": (-124.35, 45.54, "right"), "Washougal": (-124.35, 45.36, "right"), "North Bonneville": (-122.80, 45.05, "center"),
       "Stevenson": (-122.10, 44.82, "center"), "Bingen": (-121.40, 45.05, "center"), "White Salmon": (-120.70, 44.82, "center"),
       "Yakima": (-121.75, 46.85, "center"), "Sunnyside": (-120.00, 45.05, "center"), "Prosser": (-119.30, 44.82, "center"),
       "Richland": (-118.35, 47.15, "left"), "Pasco": (-118.35, 46.95, "left"), "Kennewick": (-118.35, 46.75, "left")}


def poly(ax, pts, **kw):
    a = np.array(pts); ax.fill(X(a[:, 0]), a[:, 1], **kw)


def line(ax, pts, **kw):
    a = np.array(pts); ax.plot(X(a[:, 0]), a[:, 1], **kw)


def main():
    nodes = pd.read_csv(HERE / "dga_communities.csv"); sites = pd.read_csv(HERE / "dga_wind_sites.csv")
    N = net.load_params(); E = net.fibre_graph(N)
    lat = net.shortest_ms(E, net.RING)
    fig = plt.figure(figsize=(15.5, 9.6), facecolor=SURF)
    ax = fig.add_axes([0.01, 0.12, 0.66, 0.80]); tb = fig.add_axes([0.69, 0.12, 0.30, 0.80]); tb.axis("off")
    ax.set_facecolor(WATER)
    # Oregon/Idaho/BC land behind WA, WA land, water bodies
    poly(ax, [(-124.06, 44.6), (-116.3, 44.6), (-116.3, 46.0), (-118.99, 46.0), (-124.05, 46.25)], color=OR_LAND, lw=0)
    poly(ax, [(-116.92, 46.0), (-116.3, 46.0), (-116.3, 49.4), (-117.03, 49.4), (-117.03, 49.0), (-117.04, 46.42)], color=OR_LAND, lw=0)
    poly(ax, [(-123.05, 49.0), (-116.3, 49.0), (-116.3, 49.4), (-123.3, 49.4)], color=OR_LAND, lw=0)
    col_wa = [p for p in COLUMBIA if p[0] <= -118.99 or p[1] <= 46.0][:26]           # river from mouth to Wallula
    poly(ax, WA + col_wa[::-1][1:] + COAST, color=LAND, ec=INK2, lw=0.8, zorder=1)
    for w in (SOUND, GRAYS, WILLAPA):
        poly(ax, w, color=WATER, ec=INK2, lw=0.4, zorder=2)
    for rv, lw in ((COLUMBIA, 2.6), (SNAKE, 1.6), (YAKIMA, 1.6), (WILLAMETTE, 1.2), (COWLITZ, 1.0), (LEWIS, 1.0)):
        line(ax, rv, color=RIVER, lw=lw, zorder=3, solid_capstyle="round")
    # fibre
    for name, pts in net.CORRIDORS.items():
        d = "diverse" in name or "ring closure" in name
        line(ax, pts, color=DIV if d else FIB, lw=1.6 if d else 2.2, ls=(0, (4, 2)) if d else "-", zorder=4)
    # wind areas
    ax.scatter(X(sites.lon), sites.lat, marker="^", s=80, color="#9c9b96", ec=INK, lw=0.6, zorder=5)
    WL = {"Columbia Hills / Goldendale": (-121.05, 46.12), "Horse Heaven Hills": (-118.40, 45.55), "Rattlesnake Hills": (-119.25, 47.45),
          "Kittitas Valley": (-120.95, 47.55), "Lower Columbia ridge": (-123.55, 46.62), "Columbia Gorge west": (-122.20, 46.62)}
    for _, s in sites.iterrows():
        lx, ly = WL[s.wind_site]
        ax.plot([X(s.lon), X(lx)], [s.lat, ly], color="#9c9b96", lw=0.5, zorder=4)
        ax.text(X(lx), ly, s.wind_site.replace(" / ", " /\n") + f"\n(wind area, ≤{s.max_gw:.1f} GW)", fontsize=6.8, color=INK2, ha="center",
                va="bottom" if ly > s.lat else "top", zorder=6)
    # nodes
    for _, n in nodes.iterrows():
        ax.scatter(X(n.lon), n.lat, s=12 + n.facility_mw * 0.55, color=REG[n.region], ec=INK, lw=0.6, zorder=7, alpha=0.95)
        lx, ly, ha = LAB[n.community]
        ax.plot([X(n.lon), X(lx) + (0 if ha == "center" else 0)], [n.lat, ly], color=INK2, lw=0.45, zorder=6)
        va = "bottom" if ly > n.lat else "top"
        if ha in ("left", "right"):
            va = "center"
        ax.text(X(lx) + {"left": 0.03, "right": -0.03}.get(ha, 0), ly, f"{n.community}  {n.facility_mw:,.0f} MW", fontsize=7.6, ha=ha, va=va, color=INK, zorder=8)
    # reference cities and region names (placed in empty land)
    for nm, lo, la, dx, dy in (("Seattle", -122.33, 47.61, -0.95, 0.0), ("Spokane", -117.43, 47.66, 0.0, 0.18), ("Portland", -122.68, 45.52, -0.42, -0.22)):
        ax.scatter(X(lo), la, s=10, color=INK2, zorder=6)
        ax.text(X(lo + dx), la + dy, nm, fontsize=7, color=INK2, ha="center", va="center", style="italic")
    for t, lo, la in (("WASHINGTON", -121.2, 48.45), ("OREGON", -117.8, 45.25), ("IDAHO", -116.62, 47.6), ("BRITISH COLUMBIA", -119.6, 49.2), ("PACIFIC\nOCEAN", -125.4, 47.55)):
        ax.text(X(lo), la, t, fontsize=8.5, color="#9c9b96", ha="center", va="center", fontweight="bold")
    for t, lo, la, rot in (("Columbia River", -119.20, 47.20, 0), ("Snake River", -117.60, 46.35, 0), ("Yakima River", -120.95, 46.45, 0),
                           ("Columbia River", -119.75, 45.66, 0)):
        ax.text(X(lo), la, t, fontsize=7.2, color=RIVER, ha="center", va="center", style="italic", rotation=rot)
    # scale bar (100 km) in open Oregon land
    x0 = -117.85; km_per_deg = 111.32 * KX
    ax.plot([X(x0), X(x0) + 100 / 111.32], [44.85, 44.85], color=INK, lw=2)
    ax.text(X(x0) + 50 / 111.32, 44.78, "100 km", fontsize=7, ha="center", va="top")
    ax.set_xlim(X(-126.3), X(-116.3)); ax.set_ylim(44.6, 49.4); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color(INK2); sp.set_lw(0.6)
    ax.set_title("Digital Gardens of America: 18 nodes on the Columbia and Yakima rivers, joined by dedicated fibre (Spectrum-XGS scale-across)",
                 fontsize=10.5, loc="left", color=INK)
    # legend outside the map
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=FIB, lw=2.2, label="Dedicated fibre, primary route"),
         Line2D([], [], color=DIV, lw=1.6, ls=(0, (4, 2)), label="Dedicated fibre, diverse route (I-84 south bank; US-97 ring closure)"),
         Line2D([], [], color=RIVER, lw=2.4, label="River (in-river heat exchangers at each node; no withdrawal)"),
         Line2D([], [], marker="^", ls="", color="#9c9b96", mec=INK, ms=8, label="Candidate wind area")]
    h += [Line2D([], [], marker="o", ls="", color=c, mec=INK, ms=8, label=r) for r, c in REG.items()]
    fig.legend(handles=h, loc="lower left", bbox_to_anchor=(0.01, 0.0), ncol=3, frameon=False, fontsize=8)
    # route table
    rows = E.copy(); rows["seg"] = rows.corridor.str.replace(" (diverse)", "*", regex=False).str.replace(" (ring closure)", "*", regex=False)
    y = 1.0
    tb.text(0.0, y, "Fibre route", fontsize=8.2, fontweight="bold", va="top"); tb.text(0.72, y, "km", fontsize=8.2, fontweight="bold", va="top", ha="right")
    tb.text(0.86, y, "ms", fontsize=8.2, fontweight="bold", va="top", ha="right"); tb.text(1.0, y, "Tb/s", fontsize=8.2, fontweight="bold", va="top", ha="right")
    y -= 0.035
    for _, r in rows.iterrows():
        tb.text(0.0, y, r.seg, fontsize=7.4, va="top", color=DIV if r.diverse else INK)
        tb.text(0.72, y, f"{r.route_km:,.0f}", fontsize=7.4, va="top", ha="right"); tb.text(0.86, y, f"{r.one_way_ms:.2f}", fontsize=7.4, va="top", ha="right")
        tb.text(1.0, y, f"{r.capacity_tbps:,.0f}", fontsize=7.4, va="top", ha="right"); y -= 0.033
    y -= 0.02
    R = json.loads((HERE / "dga_network_results.json").read_text())
    txt = (f"Total cable {R['total_route_km']:,.0f} km ({R['primary_route_km']:,.0f} km primary).\n"
           f"Longest one-way path: {R['max_one_way_ms']:.2f} ms (Longview to Yakima {R['longview_yakima_ms']:.2f} ms).\n"
           f"Each route: {N['fibre_pairs_per_route']} lit pairs x {N['wavelengths_per_pair']} x {N['gbps_per_wavelength']}G DWDM.\n"
           f"GPUs at {N['it_kw_per_gpu']} kW each: {R['gpus_total']:,}.\n"
           "* diverse route (orange). ms = one-way, 4.9 us/km.\n"
           "Geography hand-digitised; schematic, not survey-grade.")
    tb.text(0.0, y, txt, fontsize=7.4, va="top", color=INK2, linespacing=1.4)
    for ext in ("png", "pdf"):
        fig.savefig(HERE / f"Figure_map_system.{ext}", dpi=300, facecolor=SURF)
    plt.close(fig)


if __name__ == "__main__":
    main(); print("map written")
