#!/usr/bin/env python3
"""dga_network.py -- DGA dedicated-fibre backbone and a first-order simulation of frontier-model training across the
18 nodes over NVIDIA Spectrum-XGS ("scale-across") Ethernet.

What it does
  1. Builds the fibre graph: dedicated cables along existing rights-of-way (I-5, SR-14 north bank, I-84 south bank,
     I-82, US-97), route length = digitised corridor polyline x slack.  Latency = 4.9 us/km (glass, n~1.47) + switching.
  2. Places GPUs at each node in proportion to IT power.
  3. Simulates training throughput for a reference frontier run under three synchronisation schemes
     (fully synchronous data parallel each step; DiLoCo-style outer sync every H steps) and two networks
     (Spectrum-XGS vs off-the-shelf Ethernet across sites), against an ideal single campus of the same GPU count.

This is an analytic step-time model (compute + exposed ring all-reduce over the backbone), not a packet simulation.
Vendor figures (1.9x NCCL multi-site performance for Spectrum-XGS) are treated as claims and parameterised.
"""
import json, math, os
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(os.environ.get("DGA_DIR", Path(__file__).resolve().parent))

# corridor polylines (lon, lat), digitised from public road/rail alignments; screening accuracy (~5%)
CORRIDORS = {
    "I-5 Longview-Kelso": [(-122.938, 46.138), (-122.908, 46.146)],
    "I-5 Kelso-Kalama": [(-122.908, 46.146), (-122.88, 46.08), (-122.845, 46.008)],
    "I-5 Kalama-Woodland": [(-122.845, 46.008), (-122.79, 45.95), (-122.744, 45.904)],
    "I-5 Woodland-Ridgefield": [(-122.744, 45.904), (-122.743, 45.815)],
    "I-5 Ridgefield-Vancouver": [(-122.743, 45.815), (-122.68, 45.73), (-122.661, 45.639)],
    "SR-14 Vancouver-Camas": [(-122.661, 45.639), (-122.52, 45.60), (-122.40, 45.587)],
    "SR-14 Camas-Washougal": [(-122.40, 45.587), (-122.353, 45.583)],
    "SR-14 Washougal-North Bonneville": [(-122.353, 45.583), (-122.20, 45.57), (-122.05, 45.61), (-121.968, 45.638)],
    "SR-14 North Bonneville-Stevenson": [(-121.968, 45.638), (-121.885, 45.696)],
    "SR-14 Stevenson-White Salmon": [(-121.885, 45.696), (-121.75, 45.72), (-121.60, 45.72), (-121.486, 45.728)],
    "SR-14 White Salmon-Bingen": [(-121.486, 45.728), (-121.465, 45.716)],
    "SR-14 north bank Bingen-Kennewick": [(-121.465, 45.716), (-121.29, 45.69), (-120.97, 45.66), (-120.65, 45.69),
                                          (-120.20, 45.73), (-119.70, 45.86), (-119.35, 45.93), (-119.20, 46.08), (-119.137, 46.211)],
    "I-84 south bank Bingen-Kennewick (diverse)": [(-121.465, 45.716), (-121.52, 45.705), (-121.18, 45.60), (-120.80, 45.66),
                                                   (-120.20, 45.72), (-119.70, 45.84), (-119.34, 45.92), (-119.24, 46.00), (-119.137, 46.211)],
    "Tri-Cities Kennewick-Pasco": [(-119.137, 46.211), (-119.101, 46.240)],
    "Tri-Cities Kennewick-Richland": [(-119.137, 46.211), (-119.284, 46.286)],
    "Tri-Cities Richland-Pasco": [(-119.284, 46.286), (-119.20, 46.27), (-119.101, 46.240)],
    "I-82 Richland-Prosser": [(-119.284, 46.286), (-119.49, 46.26), (-119.769, 46.207)],
    "I-82 Prosser-Sunnyside": [(-119.769, 46.207), (-119.90, 46.25), (-120.009, 46.323)],
    "I-82 Sunnyside-Yakima": [(-120.009, 46.323), (-120.26, 46.40), (-120.48, 46.55), (-120.506, 46.602)],
    "US-97 Yakima-Bingen (ring closure)": [(-120.506, 46.602), (-120.31, 46.38), (-120.62, 46.05), (-120.82, 45.82),
                                           (-120.97, 45.66), (-121.29, 45.69), (-121.465, 45.716)],
}
EDGE_NODES = {
    "I-5 Longview-Kelso": ("Longview", "Kelso"), "I-5 Kelso-Kalama": ("Kelso", "Kalama"), "I-5 Kalama-Woodland": ("Kalama", "Woodland"),
    "I-5 Woodland-Ridgefield": ("Woodland", "Ridgefield"), "I-5 Ridgefield-Vancouver": ("Ridgefield", "Vancouver"),
    "SR-14 Vancouver-Camas": ("Vancouver", "Camas"), "SR-14 Camas-Washougal": ("Camas", "Washougal"),
    "SR-14 Washougal-North Bonneville": ("Washougal", "North Bonneville"), "SR-14 North Bonneville-Stevenson": ("North Bonneville", "Stevenson"),
    "SR-14 Stevenson-White Salmon": ("Stevenson", "White Salmon"), "SR-14 White Salmon-Bingen": ("White Salmon", "Bingen"),
    "SR-14 north bank Bingen-Kennewick": ("Bingen", "Kennewick"), "I-84 south bank Bingen-Kennewick (diverse)": ("Bingen", "Kennewick"),
    "Tri-Cities Kennewick-Pasco": ("Kennewick", "Pasco"), "Tri-Cities Kennewick-Richland": ("Kennewick", "Richland"),
    "Tri-Cities Richland-Pasco": ("Richland", "Pasco"), "I-82 Richland-Prosser": ("Richland", "Prosser"),
    "I-82 Prosser-Sunnyside": ("Prosser", "Sunnyside"), "I-82 Sunnyside-Yakima": ("Sunnyside", "Yakima"),
    "US-97 Yakima-Bingen (ring closure)": ("Yakima", "Bingen"),
}
# logical all-reduce ring: geographic order; each physical span is used once per direction
RING = ["Longview", "Kelso", "Kalama", "Woodland", "Ridgefield", "Vancouver", "Camas", "Washougal", "North Bonneville",
        "Stevenson", "White Salmon", "Bingen", "Kennewick", "Pasco", "Richland", "Prosser", "Sunnyside", "Yakima"]


def hav(a, b):
    (lo1, la1), (lo2, la2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2); dp = p2 - p1; dl = math.radians(lo2 - lo1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def load_params():
    raw = json.loads((HERE / "dga_parameters.json").read_text())
    return {k: (v["v"] if isinstance(v, dict) and "v" in v else v) for k, v in raw.get("network", {}).items()}


def fibre_graph(N):
    rows = []
    for name, pts in CORRIDORS.items():
        km = sum(hav(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) * N["route_slack"]
        a, b = EDGE_NODES[name]
        rows.append(dict(corridor=name, a=a, b=b, route_km=km, one_way_ms=km * N["us_per_km"] / 1000 + N["switch_us_per_hop"] / 1000,
                         amplifier_huts=max(int(km // N["amplifier_spacing_km"]), 0),
                         capacity_tbps=N["fibre_pairs_per_route"] * N["wavelengths_per_pair"] * N["gbps_per_wavelength"] / 1000,
                         diverse=("diverse" in name or "ring closure" in name)))
    return pd.DataFrame(rows)


def shortest_ms(E, nodes):
    idx = {n: i for i, n in enumerate(nodes)}; d = np.full((len(nodes), len(nodes)), np.inf); np.fill_diagonal(d, 0)
    for _, e in E.iterrows():
        i, j = idx[e.a], idx[e.b]; d[i, j] = d[j, i] = min(d[i, j], e.one_way_ms)
    for k in range(len(nodes)):
        d = np.minimum(d, d[:, [k]] + d[[k], :])
    return pd.DataFrame(d, index=nodes, columns=nodes)


def ring_hops(E):
    """Physical one-way latency and bottleneck capacity of each logical ring hop (primary routes)."""
    prim = E[~E.diverse]
    out = []
    for a, b in zip(RING, RING[1:] + RING[:1]):
        m = prim[((prim.a == a) & (prim.b == b)) | ((prim.a == b) & (prim.b == a))]
        if len(m):
            out.append(dict(a=a, b=b, ms=float(m.one_way_ms.iloc[0]), tbps=float(m.capacity_tbps.iloc[0]))); continue
        # ring closure Yakima -> Longview runs back over the chain (each span then carries the ring in its other direction)
        out.append(dict(a=a, b=b, ms=float(shortest_ms(E, RING).loc[a, b]), tbps=float(prim.capacity_tbps.min())))
    return pd.DataFrame(out)


def gpus(nodes, N, it_share):
    return (nodes.set_index("community").facility_mw * it_share * 1000 / N["it_kw_per_gpu"]).round().astype(int)


def simulate(N, E, g, flex_unavailability=0.0):
    hops = ring_hops(E); S = len(RING); G = sum(g)
    F = N["gpu_peak_pflops"] * 1e15 * N["mfu"]
    M = N["models"]; out = []
    for mname, m in M.items():
        grad_bytes = m["total_params"] * N["grad_bytes_per_param"]
        for sync, H in (("synchronous every step", 1), ("DiLoCo outer sync every 10 steps", 10), ("DiLoCo outer sync every 100 steps", 100)):
            # synchronous DP uses the model's global batch; DiLoCo workers each use a local batch per GPU
            if H == 1:
                tokens_step = m["global_batch_tokens"]
            else:
                tokens_step = N["local_tokens_per_gpu"] * G
            t_c = 6 * m["active_params"] * tokens_step / (G * F)
            for net, eta in (("Spectrum-XGS", N["xgs_efficiency"]), ("off-the-shelf Ethernet", N["xgs_efficiency"] / N["xgs_ncc_speedup_claim"])):
                bw = hops.tbps.min() * 1e12 / 8 * eta                               # bytes/s on the slowest ring hop
                payload = grad_bytes * (N["diloco_compression"] if H > 1 else 1.0)
                t_bw = 2 * (S - 1) / S * payload / bw
                t_lat = 2 * (S - 1) * (hops.ms.mean() / 1000 + N["nccl_step_overhead_s"])
                t_comm = t_bw + t_lat
                overlap = N["overlap_fraction_sync"] if H == 1 else N["overlap_fraction_diloco"]
                exposed = max(0.0, t_comm - overlap * t_c * H) / H
                eff = t_c / (t_c + exposed)
                days = m["train_flop"] / (G * F * eff * (1 - flex_unavailability)) / 86400
                out.append(dict(model=mname, sync=sync, network=net, gpus=G, tokens_per_step=tokens_step, step_compute_s=t_c,
                                allreduce_s=t_comm, exposed_comm_per_step_s=exposed, efficiency_vs_single_campus=eff,
                                training_days=days, single_campus_days=m["train_flop"] / (G * F * (1 - flex_unavailability)) / 86400,
                                tokens_per_gpu_step=tokens_step / G,
                                diloco_workers=(0 if H == 1 else int(round(G / N["diloco_worker_gpus"]))),
                                caveat=("per-GPU micro-batch of %.0f tokens: the assumed MFU is unattainable, so real efficiency is lower" % (tokens_step / G)
                                        if (H == 1 and tokens_step / G < 512) else
                                        ("hardware efficiency only; convergence with %d workers is beyond the 8 workers demonstrated for DiLoCo"
                                         % round(G / N["diloco_worker_gpus"]) if H > 1 else ""))))
    return pd.DataFrame(out)


def run(write=True):
    N = load_params()
    nodes = pd.read_csv(HERE / "dga_communities.csv")
    R = json.loads((HERE / "dga_results.json").read_text()) if (HERE / "dga_results.json").exists() else {}
    it_share = json.loads((HERE / "dga_parameters.json").read_text())["dga"]["it_share_of_facility"]["v"]
    E = fibre_graph(N); g = gpus(nodes, N, it_share)
    flex = R.get("dga_dispatch", {}).get("flex_hours_per_year", 0.0) / 8760.0
    sim = simulate(N, E, g, flex)
    lat = shortest_ms(E, RING)
    res = dict(edges=E.to_dict("records"), total_route_km=float(E.route_km.sum()), primary_route_km=float(E[~E.diverse].route_km.sum()),
               max_one_way_ms=float(lat.values.max()), longview_yakima_ms=float(lat.loc["Longview", "Yakima"]),
               gpus_total=int(g.sum()), gpus_by_node=g.to_dict(), flex_unavailability=flex,
               ring_bottleneck_tbps=float(ring_hops(E).tbps.min()), simulation=sim.to_dict("records"),
               note="Analytic step-time model; Spectrum-XGS advantage is NVIDIA's claim (1.9x NCCL multi-site) applied as an efficiency ratio.")
    if write:
        E.to_csv(HERE / "dga_fibre_routes.csv", index=False); sim.to_csv(HERE / "dga_training_sim.csv", index=False)
        lat.round(3).to_csv(HERE / "dga_latency_matrix_ms.csv")
        (HERE / "dga_network_results.json").write_text(json.dumps(res, indent=1, default=float))
    return res


if __name__ == "__main__":
    r = run()
    print(f"fibre: {r['total_route_km']:.0f} km of route ({r['primary_route_km']:.0f} km primary); max one-way {r['max_one_way_ms']:.2f} ms; "
          f"{r['gpus_total']:,} GPUs; ring bottleneck {r['ring_bottleneck_tbps']:.0f} Tb/s")
    print(pd.DataFrame(r["simulation"])[["model", "sync", "network", "step_compute_s", "allreduce_s", "efficiency_vs_single_campus", "training_days", "diloco_workers"]].round(3).to_string())
