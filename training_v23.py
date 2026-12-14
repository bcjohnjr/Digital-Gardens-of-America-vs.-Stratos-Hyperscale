#!/usr/bin/env python3
"""training_v23.py -- frontier-model training time and training-campaign footprint for the three architectures.

Stratos-type gas campus : ideal single campus holding the whole fleet (upper bound on single-site performance).
Digital Gardens (DGA)   : dga_network.simulate() -- whole replicas inside each site, data-parallel outermost over the
                          Spectrum-XGS backbone, single-mode (SMF) or hollow-core (HCF) fibre, two overlap cases, DiLoCo.
Orbital (Starmind-type) : the same model, batch and live GPU count, 72 GPUs per satellite. A replica larger than one
                          satellite is pipelined across satellites over one optical link; gradients (or DiLoCo
                          pseudo-gradients) cross the constellation's cut (and each satellite's own laser links: injection limit), derived from a 2-D torus mesh
                          (bisection = links/2 x sqrt(N) links) and also swept from 1 to 1,000 Tb/s.
Campaign footprint      : proportional inventory estimate from the matched-fleet annual inventories (energy-driven
                          terms scaled to full-time use with an upper bound at matched-gas intensity for the extra
                          energy; fixed terms per day; energy and fixed costs separated; useful heat demand-limited).
                          Not a re-dispatch at continuous load. Kept separate from the inference LCA.
Orbital                 : whole replicas only (stranded satellites excluded); optimistic engineering bound.

All results are computational throughput -- time to execute the FLOP budget -- not time to equal model quality.
Durations above `infeasible_days` mean the assumed capacity is unsuitable, not a forecast completion date.
Outputs training_v23.csv, training_footprint_v23.csv, training_v23.json, memory_sensitivity_v23.csv, backbone_bounds_v23.csv. Run after dga_network.py and run_v19.py.
"""
import json, math, sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dga_network as net  # noqa: E402


def load(name):
    raw = json.loads((HERE / name).read_text())
    return {k: (v["v"] if isinstance(v, dict) and "v" in v else v) for k, v in raw.items()}


def mesh_cut_tbps(n_sat, link_tbps, links_per_sat):
    """Bisection of a 2-D mesh of n_sat satellites: (links per satellite / 2) x sqrt(n) links (torus with 4 links: 2 sqrt(n))."""
    return links_per_sat / 2 * math.sqrt(n_sat) * link_tbps


def orbital_rows(N, T, gps, m, mname, G):
    """G live GPUs, gps GPUs per satellite."""
    F = N["gpu_peak_pflops"] * 1e15 * N["mfu"]
    n_sat = G // gps                                    # whole satellites within the fleet GPU count
    P = net.replica_gpus(N, m)
    sats_per_replica = max(1, math.ceil(P / gps))
    replicas = n_sat // sats_per_replica                 # whole replicas only (as for the terrestrial sites)
    G_used = replicas * sats_per_replica * gps
    tokens_step = N["tokens_per_gpu_step"] * G_used
    tokens_replica = tokens_step / replicas
    t_c = 6 * m["active_params"] * tokens_step / (G_used * F)
    days0 = m["train_flop"] / (G_used * F) / 86400
    d_model = (T["aspect_ratio_d_over_layers"] * m["active_params"] / 12) ** (1 / 3)
    payload = m["total_params"] * N["grad_bytes_per_param"]
    cases = [(f"mesh-derived cut, {l:g} Tb/s links", l, mesh_cut_tbps(n_sat, l, T["isl_links_per_satellite"])) for l in T["isl_link_tbps"]]
    cases += [(f"cut sensitivity {c:g} Tb/s, {T['headline_link_tbps']:g} Tb/s links", T["headline_link_tbps"], float(c)) for c in T["orbital_cut_sensitivity_tbps"]]
    rows = []
    for label, link, cut in cases:
        t_pp = 0.0
        if sats_per_replica > 1:   # activations forward + gradients backward across each stage boundary, one link
            t_pp = tokens_replica * 2 * d_model * T["activation_bytes"] / (link * 1e12 / 8) + 2 * (sats_per_replica - 1) * T["isl_hop_ms"] / 1000
        pp_exposed = max(0.0, t_pp - T["pipeline_overlap_fraction"] * t_c)
        for sync, H, ov_case, ov in net.SYNC_CASES(N):
            comp = N["diloco_compression"] if H > 1 else 1.0
            t_cut = 2 * payload * comp * 8 / (cut * 1e12)                                   # constellation bisection limit
            t_inj = 2 * payload * comp / sats_per_replica * 8 / (T["isl_links_per_satellite"] * link * 1e12)  # per-satellite laser injection limit
            t_dp = max(t_cut, t_inj) + T["satellite_worker_rtt_ms"] / 1000
            exposed = pp_exposed + max(0.0, t_dp - ov * t_c * H) / H
            eff = t_c / (t_c + exposed)
            days = days0 / eff
            rows.append(dict(architecture="Orbital (Starmind-type)", model=mname, configuration=f"{sync}, {label}" + (f", {ov_case}" if H == 1 else ""),
                             sync=sync, overlap_case=ov_case, network="optical ISL", fibre="", link_tbps=link, cut_tbps=cut, gpus=G_used,
                             fleet_gpus=G, stranded_gpus=G - G_used,
                             satellites=n_sat, replica_gpus=P, satellites_per_replica=sats_per_replica, replicas=replicas,
                             step_compute_s=t_c, pipeline_s=t_pp, gradient_sync_s=t_dp, cut_limited_s=t_cut, injection_limited_s=t_inj, exposed_comm_per_step_s=exposed,
                             efficiency_vs_single_campus=eff, training_days=days, single_campus_days=days0,
                             feasible=days <= T["infeasible_days"],
                             caveat="optimistic engineering bound: idealized mesh bisection, not a routed network simulation; computational throughput only; excludes pipeline bubbles, checkpoint recovery, satellite attrition "
                                    "interruptions, eclipse throttling and communication power/radiators" +
                                    ("; DiLoCo convergence unverified" if H > 1 else "") +
                                    ("" if days <= T["infeasible_days"] else "; capacity unsuitable for this workload (duration is not a forecast)")))
    return rows


def footprints(T, df, G_fleet):
    """Proportional campaign inventory from the matched-fleet annual inventories (lifecycle_results.json, cost_v18.json).
    Energy-driven terms (electricity, operating carbon, energy cost, water) scale with full-time operation from the
    85%-scheduled annual inventory -- a proportional estimate, not a re-dispatch at continuous load. Fixed terms
    (hardware, infrastructure, launch, network, reentry, disposal; capital and O&M cost) accrue per calendar day.
    Useful heat is demand-limited: the modelled delivered heat per day, not scaled with compute.
    Upper bound: the energy above the scheduled inventory supplied at the matched-gas intensity."""
    lc = {r["platform"]: r for r in json.loads((HERE / "lifecycle_results.json").read_text())["rows"] if r["scenario"] == "central"}
    cost = {(r["platform"], r["scenario"]): r for r in json.loads((HERE / "cost_v18.json").read_text())["rows"]}
    _res = json.loads((HERE / "dga_results.json").read_text())
    dga = _res["dga_annual"]
    # v2.5: DGA water terms are read from the terrestrial model output, not hard-coded (the v2.4 river run changed evaporation)
    T = dict(T, dga_supply_water_m3_y=_res["it_water"]["dga_supply_freshwater_m3"], dga_instream_evaporation_m3_y=_res["it_water"]["dga_river_evap_m3"])
    op = json.loads((HERE / "orbital_parameters.json").read_text())
    sf = T["schedule_fraction"]
    full_day = 1 / (365 * sf)
    orb_installed = cost[("Starmind", "central")]["satellites"] * op["gpu_per_satellite"]
    twh = dga["facility_twh"]
    spec = {   # lifecycle row, cost row, fleet scale, energy $/MWh, annual facility TWh, useful heat TWh/yr, water m3/yr, evaporation m3/yr
        "Stratos-type single campus": (lc["Stratos-type"], cost[("Stratos", "matched")], 1.0, T["gas_energy_usd_per_mwh"], twh, 0.0, T["stratos_water_m3_y"], 0.0),
        "Digital Gardens (18 sites)": (lc["Digital Gardens"], cost[("DGA", "bundled net")], None, T["dga_energy_usd_per_mwh"], twh, T["dga_delivered_heat_twh_y"], T["dga_supply_water_m3_y"], T["dga_instream_evaporation_m3_y"]),
        "Orbital (Starmind-type)": (lc["SpaceXAI / Starmind"], cost[("Starmind", "central")], None, 0.0, 0.0, 0.0, 0.0, 0.0),
    }
    out = []
    for _, r in df.iterrows():
        if not r.get("headline", False):
            continue
        L, C, scale, usd_mwh, e_twh, heat, water, evap = spec[r.architecture]
        if r.architecture.startswith("Digital"):
            scale = r.gpus / G_fleet                      # participating share of the fleet
        elif r.architecture.startswith("Orbital"):
            scale = (r.gpus / L["mean_live_fraction"]) / orb_installed
        d = r.training_days
        feasible = d <= T["infeasible_days"]
        operating_t = L["energy_t_y"] * full_day * d * scale
        fixed_t = (L["total_t_y"] - L["energy_t_y"]) / 365 * d * scale
        energy_mwh = e_twh * 1e6 * full_day * d * scale
        incremental_mwh = e_twh * 1e6 * (full_day - 1 / 365) * d * scale     # above the 85%-scheduled inventory
        inc_bound_t = incremental_mwh * T["incremental_energy_upper_bound_kg_per_mwh"] / 1000 - (L["energy_t_y"] * (full_day - 1 / 365) * d * scale)
        energy_cost = energy_mwh * usd_mwh
        annual_energy_cost = e_twh * 1e6 * usd_mwh
        fixed_cost = (C["annual_cost_usd"] - annual_energy_cost) / 365 * d * scale
        out.append(dict(architecture=r.architecture, configuration=r.configuration, training_days=d, feasible=feasible,
                        facility_electricity_twh=(energy_mwh / 1e6 if e_twh else float("nan")),
                        operating_kt_co2e=operating_t / 1e3, fixed_kt_co2e=fixed_t / 1e3, total_kt_co2e=(operating_t + fixed_t) / 1e3,
                        total_kt_co2e_upper_bound=(operating_t + fixed_t + max(0.0, inc_bound_t)) / 1e3,
                        useful_heat_twh_th=heat / 365 * min(d, 365 * 10),
                        supply_water_m3=water * full_day * d * scale, instream_evaporation_m3=evap * full_day * d * scale,
                        onboard_operational_water_m3=(0.0 if r.architecture.startswith("Orbital") else float("nan")),
                        energy_cost_usd_billion=energy_cost / 1e9, fixed_cost_usd_billion=fixed_cost / 1e9,
                        cost_usd_billion=(energy_cost + fixed_cost) / 1e9,
                        note=("proportional inventory estimate from the 85%-scheduled annual inventory, not a re-dispatch at continuous load; "
                              "upper bound supplies the extra full-time energy at matched-gas intensity; useful heat is demand-limited delivered heat; "
                              "orbital: zero onboard operational water, lifecycle freshwater not inventoried, uncharacterized launch/reentry atmospheric effects excluded; "
                              "Stratos water is the developer's stated intensity" + ("" if feasible else "; capacity unsuitable: footprint not meaningful"))))
    return pd.DataFrame(out)


def memory_sensitivity(N, T, gps):
    """Replica size, site participation, DGA and orbital training days for each bytes-per-parameter assumption."""
    import copy
    R = json.loads((HERE / "dga_network_results.json").read_text())
    g = pd.Series(R["gpus_by_node"]); E = net.fibre_graph(N)
    out = []
    for b in N["replica_bytes_sensitivity"]:
        M = copy.deepcopy(N); M["replica_bytes_per_param"] = b
        sim = net.simulate(M, E, g)
        k = sim[sim.model.str.startswith("DGA-scale") & (sim.fibre == "SMF") & (sim.network == "Spectrum-XGS") & sim.sync.str.startswith("synchronous")]
        m = [v for kk, v in net.size_runs(M, int(g.sum())).items() if kk.startswith("DGA-scale")][0]
        orb = orbital_rows(M, T, gps, m, "DGA-scale", int(g.sum()))
        o = [r for r in orb if "mesh-derived" in r["configuration"] and r["link_tbps"] == T["headline_link_tbps"] and r["sync"].startswith("DiLoCo outer sync every 10 ")][0]
        r0 = k.iloc[0]
        out.append(dict(bytes_per_param=b, replica_gpus=int(r0.replica_gpus), participating_sites=int(r0.participating_sites),
                        participating_gpus=int(r0.gpus), fleet_participation=r0.gpus / g.sum(), replicas=int(r0.replicas),
                        dga_days_xgs_optimistic=float(k[k.overlap_case == "optimistic overlap"].training_days.iloc[0]),
                        dga_days_xgs_conservative=float(k[k.overlap_case == "conservative overlap"].training_days.iloc[0]),
                        campus_days_conservative=float(k[k.overlap_case == "conservative overlap"].single_campus_days.iloc[0]),
                        orbital_satellites_per_replica=o["satellites_per_replica"], orbital_gpus_used=o["gpus"],
                        orbital_days_diloco_0p2tbps=o["training_days"]))
    return pd.DataFrame(out)


def backbone_bounds(N):
    """Bill of quantities for the dedicated backbone and break-even thresholds (no unit prices or emission factors assumed)."""
    R = json.loads((HERE / "dga_network_results.json").read_text())
    E = pd.DataFrame(R["edges"])
    lc = {r["platform"]: r for r in json.loads((HERE / "lifecycle_results.json").read_text())["rows"] if r["scenario"] == "central"}
    cost = {(r["platform"], r["scenario"]): r for r in json.loads((HERE / "cost_v18.json").read_text())["rows"]}
    op = json.loads((HERE / "orbital_parameters.json").read_text())
    dga, gas = lc["Digital Gardens"], lc["Stratos-type"]
    trillions = dga["annual_tokens"] / 1e12
    lam = N["fibre_pairs_per_route"] * N["wavelengths_per_pair"]
    base_prem = cost[("DGA", "bundled net")]["net_usd_per_trillion"] / cost[("Stratos", "matched")]["net_usd_per_trillion"] - 1
    strat = cost[("Stratos", "matched")]["net_usd_per_trillion"]
    rows = dict(route_km=float(E.route_km.sum()), primary_route_km=float(E[~E.diverse].route_km.sum()), routes=len(E),
                lit_fibre_pairs=int(len(E) * N["fibre_pairs_per_route"]), wavelengths=int(len(E) * lam),
                coherent_800g_transceivers=int(2 * len(E) * lam), inline_amplifier_huts=int(E.amplifier_huts.sum()),
                existing_network_allowance_usd_y=R["gpus_total"] * op["ground_network_annual_usd_per_gpu"],
                dga_trillion_tokens_y=trillions,
                usd_y_per_1pct_dga_cost_premium=0.01 * strat * trillions,
                usd_y_for_dga_premium_15pct=(0.15 - base_prem) * strat * trillions,
                usd_y_for_dga_premium_20pct=(0.20 - base_prem) * strat * trillions,
                kt_co2e_y_per_1pct_dga_intensity=0.01 * dga["total_t_y"] / 1e3,
                kt_co2e_y_to_erase_gas_advantage=(gas["t_per_trillion"] - dga["t_per_trillion"]) * trillions / 1e3,
                note="Quantities from the modelled backbone; thresholds are the extra annual backbone cost or embodied carbon "
                     "that would raise DGA's premium or carbon intensity by the stated amount. No unit prices or emission factors are assumed.")
    return pd.DataFrame([rows])


def run(write=True):
    N = net.load_params()
    T = load("training_v23_parameters.json")
    O = json.loads((HERE / "orbital_parameters.json").read_text())
    R = json.loads((HERE / "dga_network_results.json").read_text())
    G = R["gpus_total"]
    sim = pd.DataFrame(R["simulation"])
    runs = net.size_runs(N, G)
    big = [k for k in runs if k.startswith("DGA-scale")][0]
    out = []
    for mname, m in runs.items():
        ideal = m["train_flop"] / (G * N["gpu_peak_pflops"] * 1e15 * N["mfu"]) / 86400
        P = net.replica_gpus(N, m)
        campus = {}
        for ov_case, ov in (("optimistic overlap", N["overlap_fraction_sync"]), ("conservative overlap", N["overlap_fraction_sync_conservative"])):
            t_c, t_in, exp_c = net.campus_step(N, m, G, P, N["tokens_per_gpu_step"] * G, ov)
            campus[ov_case] = ideal * (t_c + exp_c) / t_c / T["single_campus_efficiency"]
            out.append(dict(architecture="Stratos-type single campus", model=mname, configuration=f"single campus, whole fleet, {ov_case}",
                            sync="synchronous every step", fibre="", network="in-campus Spectrum-X", overlap_case=ov_case, gpus=G,
                            replica_gpus=P, step_compute_s=t_c, gradient_sync_s=t_in, exposed_comm_per_step_s=exp_c,
                            efficiency_vs_single_campus=1.0, training_days=campus[ov_case], single_campus_days=campus[ov_case],
                            compute_only_days=ideal, feasible=True,
                            caveat="single campus with its own in-campus gradient sync; computational throughput only"))
        for _, r in sim[sim.model == mname].iterrows():
            out.append(dict(architecture="Digital Gardens (18 sites)", model=mname,
                            configuration=f"{r.sync}, {r.network}, {r.fibre}" + (f", {r.overlap_case}" if r.sync.startswith("synchronous") else ""),
                            sync=r.sync, fibre=r.fibre, network=r.network, overlap_case=r.overlap_case, gpus=r.gpus,
                            replica_gpus=r.replica_gpus, replicas=r.replicas, participating_sites=r.participating_sites,
                            excluded_gpus=r.excluded_gpus, stranded_gpus=r.stranded_gpus, step_compute_s=r.step_compute_s,
                            gradient_sync_s=r.allreduce_s, exposed_comm_per_step_s=r.exposed_comm_per_step_s,
                            efficiency_vs_single_campus=r.efficiency_vs_single_campus, training_days=r.training_days,
                            single_campus_days=r.single_campus_days, feasible=r.training_days <= T["infeasible_days"], caveat=r.caveat))
        orb = orbital_rows(N, T, O["gpu_per_satellite"], m, mname, G)
        for r in orb:
            ref = campus["conservative overlap"] if r["overlap_case"] == "conservative overlap" else campus["optimistic overlap"]
            r["compute_only_days"] = r["single_campus_days"]; r["single_campus_days"] = ref
            r["efficiency_vs_single_campus"] = ref / r["training_days"]
        out += orb
    df = pd.DataFrame(out)
    head = {
        "single campus, whole fleet, optimistic overlap",
        "single campus, whole fleet, conservative overlap",
        "synchronous every step, Spectrum-XGS, SMF, optimistic overlap",
        "synchronous every step, Spectrum-XGS, SMF, conservative overlap",
        "synchronous every step, off-the-shelf Ethernet, SMF, conservative overlap",
        "DiLoCo outer sync every 10 steps, Spectrum-XGS, SMF",
    }
    df["headline"] = (df.model == big) & (df.configuration.isin(head) | (
        df.architecture.str.startswith("Orbital") & df.configuration.str.contains("mesh-derived cut") &
        (df.configuration.str.contains("optimistic overlap") | df.configuration.str.startswith("DiLoCo outer sync every 10 "))))
    fp = footprints(T, df, G)
    if write:
        df.to_csv(HERE / "training_v23.csv", index=False)
        fp.to_csv(HERE / "training_footprint_v23.csv", index=False)
        sats = math.ceil(G / O["gpu_per_satellite"])
        summary = dict(fleet_gpus=G, headline_run=big,
                       runs={k: dict(total_params=v["total_params"], active_params=v["active_params"], train_flop=v["train_flop"],
                                     replica_gpus=net.replica_gpus(N, v)) for k, v in runs.items()},
                       orbital_satellites=sats, orbital_mesh_cut_tbps={str(l): mesh_cut_tbps(sats, l, T["isl_links_per_satellite"]) for l in T["isl_link_tbps"]},
                       note="Computational throughput only (time to execute the FLOP budget), not time to equal model quality.")
        (HERE / "training_v23.json").write_text(json.dumps(summary, indent=1, default=float))
        memory_sensitivity(N, T, O["gpu_per_satellite"]).to_csv(HERE / "memory_sensitivity_v23.csv", index=False)
        backbone_bounds(N).to_csv(HERE / "backbone_bounds_v23.csv", index=False)
    return df, fp


if __name__ == "__main__":
    d, f = run()
    k = d[d.headline]
    print(k[["architecture", "configuration", "efficiency_vs_single_campus", "training_days", "feasible"]].round(3).to_string())
    print(f[["architecture", "configuration", "training_days", "facility_electricity_twh", "total_kt_co2e", "total_kt_co2e_upper_bound", "useful_heat_twh_th", "energy_cost_usd_billion", "fixed_cost_usd_billion", "cost_usd_billion"]].round(3).to_string())
