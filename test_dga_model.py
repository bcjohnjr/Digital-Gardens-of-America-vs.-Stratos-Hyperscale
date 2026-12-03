#!/usr/bin/env python3
"""Unit and integration tests.  Synthetic weather is used ONLY to exercise the code paths; it is never a result.
Run:  python3 -m pytest -q test_dga_model.py   (or: python3 test_dga_model.py)"""
import importlib, json, os, re, shutil, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd

SRC = Path(__file__).resolve().parent


def fresh_model(tmp):
    for f in ("dga_parameters.json", "dga_communities.csv", "dga_wind_sites.csv", "dga_river_map.json"):
        shutil.copy(SRC / f, tmp / f)
    os.environ["DGA_DIR"] = str(tmp)
    sys.path.insert(0, str(SRC))
    import dga_model
    return importlib.reload(dga_model)


def test_gas_ledger_hand_calc():
    m = fresh_model(Path(tempfile.mkdtemp())); P = m.load_params()
    g = m.gas_ledger(P, 10.0, 0.5, 0.0)                    # 10 TWh at 50% -> 20 TWh fuel = 68.24e6 MMBtu
    assert abs(g["co2_mt"] - 68.24e6 * 52.91 / 1e9) < 1e-6
    assert g["ch4_mt_co2e"] == 0.0 and abs(g["nonelectric_heat_twh"] - 10.0) < 1e-9


def test_network_totals_match_site():
    c = pd.read_csv(SRC / "dga_communities.csv")
    assert len(c) == 18 and c.population_2020.sum() == 651086 and abs(c.facility_mw.sum() - 2995.0) < 0.01


def test_river_rule():
    m = fresh_model(Path(tempfile.mkdtemp())); P = m.load_params()
    # 10 C background: 28/17 C increment at 25% of 1000 m3/s
    assert abs(float(m.river_allowance_mw(P, 1000, 10.0)) - 4.18 * 250 * 28 / 17) < 1e-6
    # never above the criterion at the mixing-zone edge (referee check: 19.99 C -> 10.45 MW, not 125.4 MW)
    assert abs(float(m.river_allowance_mw(P, 1000, 19.99)) - 4.18 * 250 * 0.01) < 1e-6
    for t in np.linspace(0, 19.999, 400):
        rise = float(m.river_allowance_mw(P, 1000, t)) / (4.18 * 250)
        assert t + rise <= 20.0 + 1e-9
    # central case: no DGA warming at/above the criterion (EPA 2021 disapproval); optional sensitivity restores 0.03 C
    assert float(m.river_allowance_mw(P, 1000, 21.0)) == 0.0
    P2 = dict(P); P2["river.warm_allowance_enabled"] = 1
    assert abs(float(m.river_allowance_mw(P2, 1000, 21.0)) - 4.18 * 1000 * 0.03) < 1e-6


def test_power_curve():
    m = fresh_model(Path(tempfile.mkdtemp()))
    p = m.power_curve(np.array([0, 2.9, 3, 11.5, 20, 25, 30]))
    assert list(p[[0, 1, 2]]) == [0, 0, 0] and p[3] == 1 and p[4] == 1 and p[5] == 0 and p[6] == 0


def test_energy_balance_dispatch():
    m = fresh_model(Path(tempfile.mkdtemp())); P = m.load_params()
    T = 8760 * 2; rng = np.random.default_rng(1)
    load = np.full(T, 2700.0); w = np.clip(rng.weibull(2, T) * 0.35, 0, 1); s = np.clip(np.sin(np.arange(T) / 24 * 2 * np.pi), 0, None) * 0.6
    yrs = np.repeat([2020, 2021], 8760)
    d = m.dispatch(P, load, w, s, 5, 5, 8, yrs, 1e5, flex_mw=500.0)
    supply = d["wind"] + d["pv"] + d["dis"] + d["bio"] + d["b100"] + d["hvo"] + d["imp"] + d["flex"] + d["uns"]
    use = d["load"] + d["ch"] + d["exp"] + d["curt"]
    assert np.allclose(supply, use, atol=1e-6)
    assert (d["imp"] <= P["dga.grid_import_cap_mw"] + 1e-9).all() and (d["exp"] <= P["dga.grid_export_cap_mw"] + 1e-9).all()


def test_full_run_with_synthetic_files():
    tmp = Path(tempfile.mkdtemp()); m = fresh_model(tmp); P = m.load_params()
    P_raw = json.loads((tmp / "dga_parameters.json").read_text()); P_raw["years"] = [2020, 2021]
    (tmp / "dga_parameters.json").write_text(json.dumps(P_raw))
    t = pd.date_range("2020-01-01", "2021-12-31 23:00", freq="h"); rng = np.random.default_rng(7)
    names = list(pd.read_csv(tmp / "dga_wind_sites.csv").wind_site) + list(pd.read_csv(tmp / "dga_communities.csv").community)
    doy = t.dayofyear.to_numpy(); hr = t.hour.to_numpy()
    for n in names:
        df = pd.DataFrame(dict(time_utc=t.strftime("%Y-%m-%dT%H:%M"), wind_speed_100m=rng.weibull(2, len(t)) * 8.5,
                               wind_speed_10m=rng.weibull(2, len(t)) * 5, wind_direction_100m=270.0,
                               temperature_2m=10 - 10 * np.cos(2 * np.pi * (doy - 15) / 365) + 4 * np.sin(2 * np.pi * (hr - 15) / 24),
                               shortwave_radiation=np.clip(800 * np.sin(np.pi * ((hr - 8) % 24 - 6) / 12), 0, None)))
        df.to_csv(tmp / f"dga_era5_{re.sub(r'[^a-z0-9]+', '_', n.lower()).strip('_')}.csv.gz", index=False, compression="gzip")
    days = pd.date_range("2020-01-01", "2021-12-31")
    segs = json.loads((tmp / "dga_river_map.json").read_text())["segments"]
    for r in segs:
        pd.DataFrame(dict(date=days.strftime("%Y-%m-%d"), value=120000.0)).to_csv(tmp / f"dga_usgs_{r['flow'][0]}_00060.csv", index=False)
        pd.DataFrame(dict(date=days.strftime("%Y-%m-%d"), value=13 - 9 * np.cos(2 * np.pi * (days.dayofyear - 30) / 365))).to_csv(tmp / f"dga_usgs_{r['temp'][0]}_00010max.csv", index=False)
    m = fresh_model(tmp)
    r = m.run(write=True)
    assert r["status"]["hourly"].startswith("RUN") and "dga_dispatch" in r
    assert 0 <= r["heat_cascade_hourly"]["river_share_of_residual"] <= 1
    assert (tmp / "dga_hourly_dispatch_central.csv.gz").exists()
    hn = r["heat_network"]
    assert hn["delivered_total_twh"] <= hn["recoverable_twh"] + 1e-6
    assert abs(hn["delivered_total_twh"] + hn["dumped_twh"] - hn["recoverable_twh"]) / hn["recoverable_twh"] < 0.02   # balance (storage loss small)
    assert all(hn["delivered_twh"][k] <= hn["caps_twh"][k] * 1.001 for k in hn["caps_twh"])
    assert r["community_carbon"]["stratos_total_mt"] == 0 and r["community_carbon"]["total_mt"] > 0
    assert r["it_water"]["dga_m3"] <= r["it_water"]["dga_river_loop_m3"]
    rv = r["heat_rejection_v16"]
    assert abs(rv["dryers_twh"] + rv["river_twh"] + rv["drycooler_twh"] - hn["dumped_twh"]) < 1e-6 * max(1, hn["dumped_twh"]) + 1e-9
    assert 0 <= rv["river_heat_to_ocean_twh"] <= rv["river_twh"] + 1e-12


def test_river_map_covers_all_nodes_once():
    segs = json.loads((SRC / "dga_river_map.json").read_text())["segments"]
    nodes = [n for r in segs for n in r["nodes"]]
    assert sorted(nodes) == sorted(pd.read_csv(SRC / "dga_communities.csv").community) and len(nodes) == len(set(nodes))


def test_wind_calibration_monotone():
    m = fresh_model(Path(tempfile.mkdtemp()))
    df = pd.DataFrame(dict(wind_speed_100m=np.linspace(0, 12, 500), wind_speed_10m=np.linspace(0, 8, 500)))
    assert m.wind_cf_from_era5(df, beta=1.5).mean() > m.wind_cf_from_era5(df, beta=1.0).mean()


def test_equal_service_denominator():
    r = json.loads((SRC / "dga_results.json").read_text())
    if "dga_dispatch" in r:
        g = next(iter(r["matched_gas"].values()))
        assert abs(g["electric_twh"] - r["dga_dispatch"]["load_twh"]) < 1e-9


def test_architecture_cells_consistent():
    r = json.loads((SRC / "dga_results.json").read_text())
    if "architecture_decomposition" in r:
        c = r["architecture_decomposition"]["cells_mt"]
        assert c["central + gas power"] > c["central + renewable power"] and c["central + renewable power"] > c["distributed + renewable power"]


def test_reach_rules_match_table_602():
    segs = {s["name"]: s for s in json.loads((SRC / "dga_river_map.json").read_text())["segments"]}
    assert segs["Yakima upper"]["criterion_c"] == 21.0 and segs["Yakima lower"]["increment"] == "34/(T+9)"
    assert segs["Columbia Tri-Cities"]["increment"] == "34/(T+9)" and segs["Columbia lower (below Willamette)"]["criterion_c"] == 20.0


def test_central_heat_pump_control_present():
    r = json.loads((SRC / "dga_results.json").read_text())
    if "architecture_decomposition" in r:
        c = r["architecture_decomposition"]["cells_mt"]
        assert "central + renewable power, heat pumps" in c
        assert c["central + renewable power, heat pumps"] < c["central + renewable power"]


def test_no_heat_pumps_in_dga():
    m = fresh_model(Path(tempfile.mkdtemp())); P = m.load_params(); A = m.dga_annual(P, m.load_nodes())
    assert A["heat_pump_elec_twh"] == {} and not any("heat pump" in k for k in A["electricity_twh"])


def test_heat_lp_small_case():
    sys.path.insert(0, str(SRC)); import dga_thermal as th
    m = fresh_model(Path(tempfile.mkdtemp())); P = m.load_params()
    D = 730; sup = np.full(D, 100.0); f = 1 + 0.8 * np.cos(2 * np.pi * np.arange(D) / 365)
    sol = th.node_lp(P, sup, {"a": 40 * f, "b": 200 * np.ones(D)}, {"a": "must", "b": "elastic"}, ptes_on=True)
    assert np.allclose(sol["served"]["a"], 40 * f, atol=1e-6)            # must-serve met
    assert sol["size"]["b"] <= 60 / 200 / 0.95 + 1e-3                                          # elastic sized to the heat left, not its cap
    assert sol["served"]["b"].sum() >= 0.95 * sol["size"]["b"] * 200 * D - 1e-3


def test_forced_evaporation_share_physical():
    sys.path.insert(0, str(SRC)); import dga_thermal as th
    m = fresh_model(Path(tempfile.mkdtemp())); P = m.load_params()
    sh, K = th.forced_evap_share(P, np.array([5.0, 20.0]))
    assert 0.3 < sh[0] < sh[1] < 0.7 and np.all(K > 15)


def test_fibre_network_and_training_sim():
    sys.path.insert(0, str(SRC)); import dga_network as net
    N = net.load_params(); E = net.fibre_graph(N)
    lat = net.shortest_ms(E, net.RING)
    assert np.isfinite(lat.values).all() and lat.values.max() < 5.0          # all 18 nodes connected, < 5 ms one-way
    g = pd.Series({c: 1000 for c in net.RING}); sim = net.simulate(N, E, g)
    s = sim[sim.sync.str.startswith("synchronous")]
    x = s[s.network == "Spectrum-XGS"].efficiency_vs_single_campus.to_numpy(); o = s[s.network != "Spectrum-XGS"].efficiency_vs_single_campus.to_numpy()
    assert np.all(x >= o) and sim.efficiency_vs_single_campus.between(0, 1).all()


def test_pending_mode_never_invents_weather():
    m = fresh_model(Path(tempfile.mkdtemp())); r = m.run(write=False)
    assert r["status"]["hourly"] == "PENDING_DATA" and "dga_dispatch" not in r


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("PASS", k)
