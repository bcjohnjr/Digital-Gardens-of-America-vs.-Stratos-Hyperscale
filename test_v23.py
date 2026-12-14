"""Tests for the v2.2 training and latency models. Run: python -m pytest -q test_v23.py (after dga_network.py,
run_v19.py, training_v23.py and latency_v23.py have written their outputs)."""
import json, math, sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dga_network as net  # noqa: E402
import training_v23 as tr  # noqa: E402
import latency_v23 as la  # noqa: E402

N = net.load_params()
E = net.fibre_graph(N)
G_SITES = pd.read_csv(HERE / "dga_communities.csv").set_index("community").facility_mw


def fleet():
    it = json.loads((HERE / "dga_parameters.json").read_text())["dga"]["it_share_of_facility"]["v"]
    return (G_SITES * it * 1000 / N["it_kw_per_gpu"]).round().astype(int)


def big(G):
    return [v for k, v in net.size_runs(N, G).items() if k.startswith("DGA-scale")][0]


def test_replica_fits_every_participating_site():
    g = fleet(); m = big(int(g.sum())); P = net.replica_gpus(N, m); pl = net.placement(g, P)
    assert all(g[s] >= P for s in pl["participating_sites"])
    assert all(g[s] < P for s in pl["excluded_sites"])
    assert pl["participating_gpus"] + pl["excluded_gpus"] + pl["stranded_gpus"] == int(g.sum())
    assert pl["participating_gpus"] % P == 0


def test_hollow_core_lowers_latency_only():
    smf = net.shortest_ms(E, net.RING).values.max(); hcf = net.shortest_ms(net.fibre_graph(N, "HCF"), net.RING).values.max()
    assert hcf < smf and math.isclose(hcf / smf, N["hcf_us_per_km"] / N["us_per_km"], rel_tol=0.05)
    sim = net.simulate(N, E, fleet())
    a = sim[sim.fibre == "SMF"].training_days.to_numpy(); b = sim[sim.fibre == "HCF"].training_days.to_numpy()
    assert (b <= a + 1e-9).all() and (abs(a - b) / a < 0.01).all()      # propagation barely matters for training


def test_spectrum_xgs_never_slower_and_efficiency_bounded():
    sim = net.simulate(N, E, fleet())
    x = sim[sim.network == "Spectrum-XGS"].training_days.to_numpy(); o = sim[sim.network != "Spectrum-XGS"].training_days.to_numpy()
    assert (x <= o + 1e-9).all()
    assert sim.comm_efficiency.between(0, 1).all() and sim.efficiency_vs_single_campus.between(0, 1.0 + 1e-9).all()


def test_more_backbone_and_larger_batch_never_slow_training():
    s = net.sensitivity(N, E, fleet())
    for (_, _), k in s.groupby(["overlap_case", "network"]):
        p = k.pivot(index="global_batch_tokens", columns="backbone_tbps", values="days_vs_campus")
        assert (p.diff(axis=1).iloc[:, 1:] <= 1e-9).all().all()           # more line rate -> not slower
        q = k.pivot(index="global_batch_tokens", columns="backbone_tbps", values="training_days")
        assert (q.diff(axis=0).iloc[1:] <= 1e-9).all().all()             # bigger batch -> not slower (throughput only)


def test_mesh_cut_scales_with_sqrt_satellites_and_link_rate():
    assert math.isclose(tr.mesh_cut_tbps(10000, 0.2, 4), 2 * 100 * 0.2)
    assert math.isclose(tr.mesh_cut_tbps(40000, 0.2, 3) / tr.mesh_cut_tbps(10000, 0.2, 3), 2.0)


def test_orbital_faster_links_never_slower_and_diloco_helps():
    d = pd.read_csv(HERE / "training_v23.csv"); o = d[d.architecture.str.startswith("Orbital") & d.model.str.startswith("DGA-scale")]
    syn = o[o.configuration.str.contains("mesh-derived") & o.configuration.str.contains("optimistic")].sort_values("link_tbps")
    assert syn.training_days.is_monotonic_decreasing or syn.training_days.diff().iloc[1:].le(1e-9).all()
    for l in o.link_tbps.unique():
        a = o[(o.link_tbps == l) & o.configuration.str.startswith("synchronous") & o.configuration.str.contains("mesh-derived") & o.configuration.str.contains("optimistic")].training_days.min()
        b = o[(o.link_tbps == l) & o.configuration.str.startswith("DiLoCo outer sync every 10 ") & o.configuration.str.contains("mesh-derived")].training_days.min()
        assert b <= a + 1e-9


def test_footprint_scales_with_days():
    f = pd.read_csv(HERE / "training_footprint_v23.csv")
    dga = f[f.architecture.str.startswith("Digital")].sort_values("training_days")
    assert dga.total_kt_co2e.is_monotonic_increasing and dga.cost_usd_billion.is_monotonic_increasing
    s = f[f.architecture.str.startswith("Stratos")].iloc[0]; d0 = dga.iloc[0]
    assert d0.total_kt_co2e < s.total_kt_co2e                            # low-carbon power vs gas at similar duration


def test_latency_regional_vs_distant_and_hcf():
    L = la.run(write=False).pivot(index="user", columns="architecture", values="rtt_ms")
    assert L.loc["Portland, OR", "Digital Gardens (SMF)"] < L.loc["Portland, OR", "Stratos-type campus (SMF)"]
    assert L.loc["Salt Lake City, UT", "Stratos-type campus (SMF)"] < L.loc["Salt Lake City, UT", "Digital Gardens (SMF)"]
    assert (L["Digital Gardens (hollow-core fibre)"] <= L["Digital Gardens (SMF)"]).all()
    assert (L["Orbital, via ground gateway"] > L["Orbital, direct terminal"]).all()


def test_memory_sensitivity_monotonic():
    m = pd.read_csv(HERE / "memory_sensitivity_v23.csv").sort_values("bytes_per_param")
    assert m.replica_gpus.is_monotonic_increasing and m.participating_gpus.is_monotonic_decreasing
    assert (m.fleet_participation > 0.9).all() and m.orbital_satellites_per_replica.is_monotonic_increasing


def test_orbital_whole_replicas_and_footprint_accounting():
    d = pd.read_csv(HERE / "training_v23.csv"); o = d[d.architecture.str.startswith("Orbital")]
    assert (o.gpus <= o.fleet_gpus).all() and (o.gpus % (o.satellites_per_replica * 72) == 0).all()
    f = pd.read_csv(HERE / "training_footprint_v23.csv")
    dga = f[f.architecture.str.startswith("Digital")]
    per_day_heat = dga.useful_heat_twh_th / dga.training_days
    assert (per_day_heat.max() - per_day_heat.min()) < 1e-9                # heat is demand-limited, not compute-scaled
    assert (f.total_kt_co2e_upper_bound >= f.total_kt_co2e - 1e-9).all()
    assert ((f.energy_cost_usd_billion + f.fixed_cost_usd_billion - f.cost_usd_billion).abs() < 1e-9).all()
    assert (f[f.architecture.str.startswith("Orbital")].onboard_operational_water_m3 == 0).all()


def test_backbone_bounds_consistent():
    b = pd.read_csv(HERE / "backbone_bounds_v23.csv").iloc[0]
    assert b.coherent_800g_transceivers == 2 * b.wavelengths and b.usd_y_for_dga_premium_20pct > b.usd_y_for_dga_premium_15pct > 0
