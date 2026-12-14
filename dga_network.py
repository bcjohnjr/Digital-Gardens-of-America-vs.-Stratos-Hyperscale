#!/usr/bin/env python3
"""dga_network.py -- DGA dedicated-fibre backbone and a first-order simulation of frontier-model training across the
18 nodes over NVIDIA Spectrum-XGS ("scale-across") Ethernet.

What it does
  1. Builds the fibre graph: dedicated cables along existing rights-of-way (I-5, SR-14 north bank, I-84 south bank,
     I-82, US-97), route length = digitised corridor polyline x slack.  Latency = 4.9 us/km (glass, n~1.47) + switching.
  2. Places GPUs at each node in proportion to IT power.
  3. Simulates training throughput (v2.1 hierarchical model) for two runs -- the v1.6 2T-parameter MoE reference
     (1e27 FLOP) and a "DGA-scale" run sized to fill the DGA fleet for `dga_scale_run_days` -- under three
     synchronisation schemes (synchronous data parallel; DiLoCo outer sync every 10 or 100 steps), two networks
     (Spectrum-XGS vs off-the-shelf Ethernet) and two fibre media (single-mode glass vs hollow-core fibre).

v2.1-v2.2 changes (replacing the v1.6 flat model)
  * Parallelism is hierarchical, data-parallel outermost: tensor/expert/pipeline parallelism stay inside a node
    (scale-up NVLink + scale-out Spectrum-X); only gradient synchronisation crosses the backbone (scale-across).
    Each site first reduce-scatters locally, then the 18 sites ring-all-reduce the full gradient over the backbone:
    2(S-1)/S x gradient bytes on the slowest hop, plus 2(S-1) hop latencies.
  * The global batch scales with the fleet (`tokens_per_gpu_step` per GPU) instead of a fixed 64M tokens, which had
    left 47 tokens/GPU per step (an unattainable MFU) and made the backbone all-reduce dominate artificially.
  * The trained model is sized to the fleet: compute budget = GPUs x peak x MFU x days; active parameters from a
    tokens-per-active-parameter ratio; total parameters = active x MoE sparsity.
  * Hollow-core fibre (HCF) cuts propagation from 4.9 to ~3.33 us/km; it changes the latency term only.
  * v2.2: a whole model replica must fit inside one site (sites too small are excluded and their GPUs stay on inference);
    the ring runs over participating sites only; one DiLoCo worker per site; efficiency is reported against an ideal
    campus holding the whole fleet; batch-size and backbone line-rate sensitivities (dga_training_sensitivity.csv).
  * Results are computational throughput (time to execute a FLOP budget), not time to equal model quality.

This is an analytic step-time model (compute + exposed hierarchical all-reduce), not a packet simulation.
Vendor figures (Spectrum-XGS nearly doubling multi-site NCCL performance) are treated as claims and parameterised.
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


def fibre_graph(N, medium="SMF"):
    """medium: 'SMF' (solid-core single-mode glass) or 'HCF' (hollow-core fibre)."""
    us_km = N["us_per_km"] if medium == "SMF" else N["hcf_us_per_km"]
    rows = []
    for name, pts in CORRIDORS.items():
        km = sum(hav(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) * N["route_slack"]
        a, b = EDGE_NODES[name]
        rows.append(dict(corridor=name, a=a, b=b, route_km=km, one_way_ms=km * us_km / 1000 + N["switch_us_per_hop"] / 1000,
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


def size_runs(N, G):
    """Training runs: the v1.6 reference models plus a run sized to fill G GPUs for `dga_scale_run_days`."""
    F = N["gpu_peak_pflops"] * 1e15 * N["mfu"]
    runs = {k: dict(v) for k, v in N["models"].items()}
    budget = G * F * N["dga_scale_run_days"] * 86400
    active = math.sqrt(budget / (6 * N["tokens_per_active_param"]))
    runs["DGA-scale MoE (fills the fleet for %d days)" % N["dga_scale_run_days"]] = dict(
        total_params=active * N["total_to_active_params"], active_params=active, train_flop=budget,
        critical_batch_tokens=None)
    return runs


def replica_gpus(N, m):
    """Minimum GPUs holding one model replica (weights, gradients, sharded optimizer, activations)."""
    return math.ceil(m["total_params"] * N["replica_bytes_per_param"] * N["activation_headroom"] / (N["gpu_hbm_gb"] * 1e9))


def placement(g, P):
    """Whole replicas per site. Sites smaller than one replica are excluded (their GPUs stay on inference);
    GPUs left over after whole replicas are stranded for this campaign."""
    reps = (g // P).astype(int)
    used = reps * P
    return dict(replica_gpus=int(P), replicas=int(reps.sum()), participating_gpus=int(used.sum()),
                participating_sites=[s for s in g.index if reps[s] > 0], excluded_sites=[s for s in g.index if reps[s] == 0],
                excluded_gpus=int(g[reps == 0].sum()), stranded_gpus=int((g - used)[reps > 0].sum()))


def site_ring(E, sites):
    """Ring hops over the participating sites, in geographic ring order, via shortest backbone paths.
    Bottleneck capacity is that of the primary spans."""
    order = [s for s in RING if s in sites]
    lat = shortest_ms(E, RING)
    cap = float(E[~E.diverse].capacity_tbps.min())
    return pd.DataFrame([dict(a=a, b=b, ms=float(lat.loc[a, b]), tbps=cap) for a, b in zip(order, order[1:] + order[:1])])


def intra_sync_s(N, m, P, H=1):
    """In-site (or in-campus) data-parallel sync of one replica's gradient shards over per-GPU scale-out NICs:
    reduce-scatter + all-gather across replicas, 2 x (gradient bytes / replica GPUs) per GPU."""
    payload = m["total_params"] * N["grad_bytes_per_param"]
    return 2 * payload / P / (N["nic_gbps_per_gpu"] * 1e9 / 8 * N["scaleout_efficiency"])


def campus_step(N, m, G, P, tokens_step, overlap):
    """Single campus holding the whole fleet: compute plus exposed in-campus sync (s per step)."""
    F = N["gpu_peak_pflops"] * 1e15 * N["mfu"]
    t_c = 6 * m["active_params"] * tokens_step / (G * F)
    t_in = intra_sync_s(N, m, P)
    return t_c, t_in, max(0.0, t_in - overlap * t_c)


def hierarchical_step(N, hops, S, G, m, tokens_step, H, eta, overlap=None, backbone_tbps=None, P=None):
    """Step time for data-parallel-outermost training over the backbone ring of S participating sites.
    Each step: in-site sync over scale-out NICs (as in a campus), then -- every step (H = 1) or every H inner steps
    (DiLoCo, one worker per site, compressed pseudo-gradients, streamed) -- an inter-site ring all-reduce.
    Returns compute, inter-site bandwidth, inter-site latency, total sync time and exposed sync per inner step (s)."""
    F = N["gpu_peak_pflops"] * 1e15 * N["mfu"]
    t_c = 6 * m["active_params"] * tokens_step / (G * F)
    payload = m["total_params"] * N["grad_bytes_per_param"] * (N["diloco_compression"] if H > 1 else 1.0)
    line = (backbone_tbps if backbone_tbps is not None else hops.tbps.min()) * 1e12 / 8
    t_bw = 2 * (S - 1) / S * payload / (line * eta)                         # slowest ring hop
    t_lat = 2 * (S - 1) * (hops.ms.mean() / 1000 + N["nccl_step_overhead_s"])
    t_in = intra_sync_s(N, m, P) if P else 0.0
    if overlap is None:
        overlap = N["overlap_fraction_sync"] if H == 1 else N["overlap_fraction_diloco"]
    if H == 1:
        t_comm = t_in + t_bw + t_lat
        exposed = max(0.0, t_comm - overlap * t_c)
    else:
        t_comm = t_bw + t_lat
        exposed = max(0.0, t_in - N["overlap_fraction_sync"] * t_c) + max(0.0, t_comm - overlap * t_c * H) / H
    return t_c, t_bw, t_lat, t_comm + (t_in if H > 1 else 0.0), exposed


SYNC_CASES = lambda N: (("synchronous every step", 1, "optimistic overlap", N["overlap_fraction_sync"]),
                        ("synchronous every step", 1, "conservative overlap", N["overlap_fraction_sync_conservative"]),
                        ("DiLoCo outer sync every 10 steps", 10, "streamed outer sync", N["overlap_fraction_diloco"]),
                        ("DiLoCo outer sync every 100 steps", 100, "streamed outer sync", N["overlap_fraction_diloco"]))
NETS = lambda N: (("Spectrum-XGS", N["xgs_efficiency"]), ("off-the-shelf Ethernet", N["xgs_efficiency"] / N["xgs_ncc_speedup_claim"]))


def simulate(N, E, g, flex_unavailability=0.0):
    """Training days on the DGA fleet relative to an ideal single campus holding the whole fleet (g.sum() GPUs).
    Only sites that hold at least one whole replica take part; the rest of the fleet's compute is lost to the run."""
    G_fleet = int(g.sum()); F = N["gpu_peak_pflops"] * 1e15 * N["mfu"]
    out = []
    for mname, m in size_runs(N, G_fleet).items():
        pl = placement(g, replica_gpus(N, m)); G = pl["participating_gpus"]; S = len(pl["participating_sites"])
        tokens_step = N["tokens_per_gpu_step"] * G
        train_tokens = m["train_flop"] / (6 * m["active_params"])
        compute_days = m["train_flop"] / (G_fleet * F) / 86400                      # whole fleet, no communication
        ideal_days = m["train_flop"] / (G * F * (1 - flex_unavailability)) / 86400   # DGA participating GPUs, no comm
        crit = m.get("critical_batch_tokens")
        for medium in ("SMF", "HCF"):
            hops = site_ring(E if medium == "SMF" else fibre_graph(N, "HCF"), pl["participating_sites"])
            for sync, H, ov_case, ov in SYNC_CASES(N):
              for net, eta in NETS(N):
                    t_c, t_bw, t_lat, t_comm, exposed = hierarchical_step(N, hops, S, G, m, tokens_step, H, eta, ov, P=pl["replica_gpus"])
                    eff = t_c / (t_c + exposed)
                    c_ov = ov if H == 1 else N["overlap_fraction_sync"]
                    tc_c, tin_c, exp_c = campus_step(N, m, G_fleet, pl["replica_gpus"], N["tokens_per_gpu_step"] * G_fleet, c_ov)
                    campus_days = compute_days * (tc_c + exp_c) / tc_c
                    notes = ["computational throughput only: time to execute the FLOP budget, not time to equal model quality; campus comparator pays its own in-campus sync"]
                    if crit and tokens_step > crit:
                        notes.append("global batch %.3gB tokens is %.0fx the assumed critical batch (%.0fM); statistical-efficiency loss not modelled and would apply equally to a single campus"
                                     % (tokens_step / 1e9, tokens_step / crit, crit / 1e6))
                    if pl["excluded_sites"]:  # noqa
                        notes.append("sites too small for one %d-GPU replica excluded: %s" % (pl["replica_gpus"], ", ".join(pl["excluded_sites"])))
                    if H > 1:
                        notes.append("hardware efficiency only; DiLoCo convergence with %d site-level workers at this model scale is unverified" % S)
                    out.append(dict(model=mname, total_params=m["total_params"], active_params=m["active_params"], train_flop=m["train_flop"],
                                    fibre=medium, sync=sync, overlap_case=ov_case, overlap_fraction=ov, network=net,
                                    fleet_gpus=G_fleet, gpus=G, replica_gpus=pl["replica_gpus"], replicas=pl["replicas"],
                                    participating_sites=S, excluded_gpus=pl["excluded_gpus"], stranded_gpus=pl["stranded_gpus"],
                                    tokens_per_step=tokens_step, tokens_per_gpu_step=tokens_step / G, optimizer_steps=train_tokens / tokens_step,
                                    step_compute_s=t_c, allreduce_bandwidth_s=t_bw, allreduce_latency_s=t_lat, allreduce_s=t_comm,
                                    exposed_comm_per_step_s=exposed, efficiency_vs_single_campus=campus_days / (ideal_days / eff),
                                    comm_efficiency=eff, training_days=ideal_days / eff, single_campus_days=campus_days,
                                    diloco_workers=(0 if H == 1 else S), caveat="; ".join(notes)))
    return pd.DataFrame(out)


def sensitivity(N, E, g, flex_unavailability=0.0):
    """DGA-scale run: global batch x backbone line rate x overlap x network (single-mode fibre)."""
    G_fleet = int(g.sum()); F = N["gpu_peak_pflops"] * 1e15 * N["mfu"]
    mname, m = [(k, v) for k, v in size_runs(N, G_fleet).items() if k.startswith("DGA-scale")][0]
    pl = placement(g, replica_gpus(N, m)); G = pl["participating_gpus"]; S = len(pl["participating_sites"])
    hops = site_ring(E, pl["participating_sites"])
    compute_days = m["train_flop"] / (G_fleet * F) / 86400
    ideal_days = m["train_flop"] / (G * F * (1 - flex_unavailability)) / 86400
    batches = list(N["batch_sensitivity_tokens"]) + [N["tokens_per_gpu_step"] * G]
    out = []
    for B in batches:
        for cap in N["backbone_sensitivity_tbps"]:
            for sync, H, ov_case, ov in SYNC_CASES(N)[:2]:
                for net, eta in NETS(N):
                    t_c, t_bw, t_lat, t_comm, exposed = hierarchical_step(N, hops, S, G, m, B, H, eta, ov, backbone_tbps=cap, P=pl["replica_gpus"])
                    eff = t_c / (t_c + exposed)
                    tc_c, tin_c, exp_c = campus_step(N, m, G_fleet, pl["replica_gpus"], B, ov)
                    campus_days = compute_days * (tc_c + exp_c) / tc_c
                    out.append(dict(model=mname, global_batch_tokens=B, tokens_per_gpu_step=B / G, tokens_per_replica_step=B / pl["replicas"],
                                    backbone_tbps=cap, overlap_case=ov_case, network=net, step_compute_s=t_c, allreduce_s=t_comm,
                                    exposed_comm_per_step_s=exposed, comm_efficiency=eff, training_days=ideal_days / eff,
                                    single_campus_days=campus_days, campus_comm_efficiency=tc_c / (tc_c + exp_c), days_vs_campus=ideal_days / eff / campus_days,
                                    optimizer_steps=m["train_flop"] / (6 * m["active_params"]) / B,
                                    note="computational throughput only; statistical efficiency of each batch size not modelled"))
    return pd.DataFrame(out)


def run(write=True):
    N = load_params()
    nodes = pd.read_csv(HERE / "dga_communities.csv")
    R = json.loads((HERE / "dga_results.json").read_text()) if (HERE / "dga_results.json").exists() else {}
    it_share = json.loads((HERE / "dga_parameters.json").read_text())["dga"]["it_share_of_facility"]["v"]
    E = fibre_graph(N); g = gpus(nodes, N, it_share)
    flex = R.get("dga_dispatch", {}).get("flex_hours_per_year", 0.0) / 8760.0
    sim = simulate(N, E, g, flex)
    sens = sensitivity(N, E, g, flex)
    lat = shortest_ms(E, RING)
    res = dict(edges=E.to_dict("records"), total_route_km=float(E.route_km.sum()), primary_route_km=float(E[~E.diverse].route_km.sum()),
               max_one_way_ms=float(lat.values.max()), longview_yakima_ms=float(lat.loc["Longview", "Yakima"]),
               gpus_total=int(g.sum()), gpus_by_node=g.to_dict(), flex_unavailability=flex,
               ring_bottleneck_tbps=float(ring_hops(E).tbps.min()), simulation=sim.to_dict("records"),
               hcf_max_one_way_ms=float(shortest_ms(fibre_graph(N, "HCF"), RING).values.max()),
               note="v2.2 hierarchical (data-parallel-outermost) step-time model; global batch scales with the fleet; Spectrum-XGS advantage "
                    "is NVIDIA's claim (nearly 2x multi-site NCCL performance) applied as an effective-bandwidth ratio.")
    if write:
        E.to_csv(HERE / "dga_fibre_routes.csv", index=False); sim.to_csv(HERE / "dga_training_sim.csv", index=False)
        sens.to_csv(HERE / "dga_training_sensitivity.csv", index=False)
        lat.round(3).to_csv(HERE / "dga_latency_matrix_ms.csv")
        shortest_ms(fibre_graph(N, "HCF"), RING).round(3).to_csv(HERE / "dga_latency_matrix_hcf_ms.csv")
        (HERE / "dga_network_results.json").write_text(json.dumps(res, indent=1, default=float))
    return res


if __name__ == "__main__":
    r = run()
    print(f"fibre: {r['total_route_km']:.0f} km of route ({r['primary_route_km']:.0f} km primary); max one-way {r['max_one_way_ms']:.2f} ms; "
          f"{r['gpus_total']:,} GPUs; ring bottleneck {r['ring_bottleneck_tbps']:.0f} Tb/s")
    print(pd.DataFrame(r["simulation"])[["model", "fibre", "sync", "network", "step_compute_s", "allreduce_s", "efficiency_vs_single_campus", "training_days", "optimizer_steps"]].round(3).to_string())
