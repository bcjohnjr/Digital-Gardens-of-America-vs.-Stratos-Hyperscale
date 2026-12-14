#!/usr/bin/env python3
"""
dga_model.py -- Digital Gardens of America (18 Washington nodes) vs. Stratos Hyperscale (Box Elder County, Utah)

Run after dga_fetch_wind.py:      python3 dga_model.py
Without the downloaded data the script still runs every data-independent ledger (Stratos gas carbon, heat cascade,
food, mobility, fuels, jobs, Free From Fentanyl + recovery housing, Low Carbon Cannabis, economics, river limits per
1,000 m3/s) and marks the hourly results PENDING_DATA.  It never invents weather.

All inputs: dga_parameters.json, dga_communities.csv, dga_wind_sites.csv.  All outputs are written flat:
  dga_results.json, dga_results_summary.md, dga_hourly_dispatch_<case>.csv.gz, dga_node_heat_river.csv
"""
import json, os, math, os, sys, time
from pathlib import Path
import numpy as np
import dga_thermal as th
import pandas as pd

HERE = Path(os.environ.get("DGA_DIR", Path(__file__).resolve().parent))
VERSION = "DGA-STRATOS-v1.6"
MMBTU_PER_TWH = 3.412e6           # 1 TWh = 3.412e12 Btu
MMBTU_PER_BCF = 1.037e6
HRS = 8760


# ----------------------------------------------------------------------------- inputs
def load_params(path=HERE / "dga_parameters.json"):
    raw = json.loads(Path(path).read_text())
    flat = {}
    for sec, d in raw.items():
        if not isinstance(d, dict):
            flat[sec] = d; continue
        for k, v in d.items():
            if isinstance(v, dict) and "v" in v:
                flat[f"{sec}.{k}"] = v["v"]
                for alt in ("low", "high"):
                    if alt in v:
                        flat[f"{sec}.{k}.{alt}"] = v[alt]
    return flat


def load_nodes():
    c = pd.read_csv(HERE / "dga_communities.csv")
    assert len(c) == 18, "network must have 18 communities"
    return c


def crf(r, n):
    return r * (1 + r) ** n / ((1 + r) ** n - 1)


# ----------------------------------------------------------------------------- A. Stratos gas ledger
def gas_ledger(P, twh, eff, leak):
    """Combustion CO2 + upstream CH4 (CO2e) for gas electricity of `twh` at HHV efficiency `eff`."""
    fuel = twh / eff * MMBTU_PER_TWH
    co2 = fuel * P["stratos.co2_kg_per_mmbtu"] / 1e9
    ch4_kg = fuel * P["stratos.ch4_kg_per_mmbtu_gas"] * leak / (1 - leak)
    ch4e = ch4_kg * P["stratos.ch4_gwp100"] / 1e9
    return dict(electric_twh=twh, gas_fuel_twh_hhv=twh / eff, gas_bcf_per_day=fuel / MMBTU_PER_BCF / 365,
                co2_mt=co2, ch4_mt_co2e=ch4e, total_mt_co2e=co2 + ch4e,
                kg_co2e_per_mwh=(co2 + ch4e) * 1e9 / (twh * 1e6),
                nonelectric_heat_twh=twh / eff - twh)


def stratos_cases(P):
    af = P["stratos.average_output_fraction"]
    out = {}
    for lab, gw in (("7.5 GW generation (application)", P["stratos.generation_nameplate_gw"]),
                    ("9 GW full build (reported)", P["stratos.full_build_demand_gw"])):
        twh = gw * af * HRS / 1000
        for tech, eff in (("CCGT 57% HHV", P["stratos.ccgt_hhv_efficiency"]),
                          ("reciprocating 44% HHV", P["stratos.recip_engine_hhv_efficiency"])):
            for ll, leak in (("1% CH4", P["stratos.ch4_leak_fraction"]), ("2.3% CH4", P["stratos.ch4_leak_fraction_high"])):
                out[f"{lab} | {tech} | {ll}"] = gas_ledger(P, twh, eff, leak)
    jobs = P["stratos.operating_jobs"]
    return dict(cases=out, operating_jobs=jobs, jobs_per_gw_generation=jobs / P["stratos.generation_nameplate_gw"],
                water_claim_gal_per_mwh=P["stratos.developer_water_gal_per_mwh"],
                implied_water_m3_per_year_at_claim=P["stratos.developer_water_gal_per_mwh"] * 3.785e-3 *
                P["stratos.generation_nameplate_gw"] * af * HRS * 1000)


# ----------------------------------------------------------------------------- B. DGA annual service ledger
def dga_annual(P, nodes):
    pop = float(nodes.population_2020.sum()); mw = float(nodes.facility_mw.sum())
    lf = P["dga.facility_load_factor"]
    fac_twh = mw * lf * HRS / 1e6
    hh = pop / P["community.persons_per_household"]
    # food
    produce_t = pop * P["community.produce_kg_per_person"] / 1000
    seafood_t = pop * P["community.seafood_kg_per_person"] / 1000
    gh_m2 = produce_t * 1000 / P["community.greenhouse_yield_kg_m2"]
    # v1.5: heat services fed directly from the ~60 C loop (no heat pumps); annual caps here, sizes from dga_thermal LP
    heat = th.caps_twh(P, dict(population=pop, households=hh, food_greenhouse_m2=gh_m2, seafood_t=seafood_t, facility_twh=fac_twh))
    recoverable = fac_twh * P["dga.liquid_heat_capture_fraction"]
    src_use = sum(heat.values()); residual = recoverable - src_use
    sw = th.seaweed_market(P)
    ev_n = pop * (P["community.shared_ev_per_person"] + P["community.resident_ev_per_person"])
    elec = {
        "data-centre facilities": fac_twh,
        "RAS seafood (free)": seafood_t * 1000 * P["community.ras_elec_kwh_per_kg"] / 1e9,
        "RAS seafood (market)": P["thermal.market_seafood_cap_t"] * P["thermal.cap_multiplier"] * 1000 * P["community.ras_elec_kwh_per_kg"] / 1e9,
        "greenhouse lighting (free produce)": gh_m2 * P["community.greenhouse_light_kwh_m2"] / 1e9,
        "greenhouse lighting (market produce)": P["thermal.market_greenhouse_cap_t"] * P["thermal.cap_multiplier"] * 1000 / P["community.greenhouse_yield_kg_m2"] * P["community.greenhouse_light_kwh_m2"] / 1e9,
        "Asparagopsis pumping/aeration": sw["t_dw_cap"] * 1000 * P["thermal.seaweed_elec_kwh_per_kg_dw"] / 1e9,
        "Low Carbon Cannabis greenhouses": P["cannabis.greenhouse_m2"] * P["cannabis.elec_kwh_m2_yr"] / 1e9,
        "free EV charging": ev_n * P["community.ev_mwh_per_vehicle"] / 1e6,
        "dry-cooler fans (planning: all residual to air)": max(residual, 0) * P["thermal.fan_kwh_per_kwh_th"],
    }
    biogas_twh_th = pop * P["community.digester_feed_t_per_person"] * P["community.biogas_kwh_per_t_feed"] / 1e9
    ev_miles = ev_n * P["community.ev_mwh_per_vehicle"] * P["community.ev_miles_per_mwh"]
    ev_co2_avoided_mt = ev_miles / P["community.ice_mpg"] * P["community.gasoline_kgco2_per_gal"] / 1e9
    return dict(population=pop, households=hh, facility_mw=mw, facility_twh=fac_twh,
                it_twh=fac_twh * P["dga.it_share_of_facility"],
                produce_t=produce_t, seafood_t=seafood_t, food_greenhouse_m2=gh_m2,
                heat_demand_twh_th=heat, heat_total_twh_th=sum(heat.values()),
                heat_pump_elec_twh={}, recoverable_liquid_heat_twh=recoverable,
                heat_from_loop_twh=src_use, residual_heat_for_river_or_air_twh=residual,
                residual_share_of_recoverable=residual / recoverable,
                air_side_heat_twh=fac_twh * (1 - P["dga.liquid_heat_capture_fraction"]),
                electricity_twh=elec, electricity_total_twh=sum(elec.values()),
                distilled_m3_per_year=pop * P["community.distilled_l_per_person_day"] * 365 / 1000,
                shared_evs=pop * P["community.shared_ev_per_person"], resident_evs_on_free_charging=pop * P["community.resident_ev_per_person"],
                ev_miles=ev_miles, ev_tailpipe_co2_avoided_mt=ev_co2_avoided_mt,
                biogas_twh_th=biogas_twh_th,
                subsidised_fuel_mgal=P["community.subsidised_renewable_fuel_mgal"])


# ----------------------------------------------------------------------------- C. River return-loop limits
def river_allowance_mw(P, q_m3s, t_c):
    """Heat (MW_th) DGA may reject to a reach with flow q (m3/s) and background temperature t (C).
    Below the criterion: increment <= min(28/(T+7), criterion - T) at the edge of a chronic mixing zone that uses
    <=25% of the flow, so the mixing-zone edge can never exceed the criterion.  At/above the criterion: zero in the
    central case (EPA disapproved Washington's allowable-human-contribution provision in 2021); optionally DGA's share of
    a 0.3 C cumulative allowance, fully mixed, if river.warm_allowance_enabled = 1."""
    q = np.asarray(q_m3s, float); t = np.asarray(t_c, float)
    rc = P["river.rho_cp_mj_per_m3_k"]; crit = P["river.criterion_c"]
    below = np.minimum(28.0 / (t + 7.0), np.maximum(crit - t, 0.0))
    mw_below = rc * q * P["river.chronic_mixing_flow_share"] * below
    warm = P["river.cumulative_allowance_c"] * P["river.dga_share_of_cumulative"] * P.get("river.warm_allowance_enabled", 0)
    mw_warm = rc * q * warm
    return np.where(t < crit, mw_below, mw_warm)


def river_table(P):
    rows = []
    for t in (4, 8, 12, 16, 18, 19, 19.5, 19.99, 20, 21, 22):
        rows.append(dict(background_c=t, mw_th_per_1000_m3s=float(river_allowance_mw(P, 1000.0, t))))
    return rows


# ----------------------------------------------------------------------------- D. Cannabis, workforce, recovery, economics
def cannabis(P, grid_kg_per_kwh):
    m2 = P["cannabis.greenhouse_m2"]; y = P["cannabis.yield_kg_m2_yr"]
    kwh_per_kg = P["cannabis.elec_kwh_m2_yr"] / y
    fp = kwh_per_kg * grid_kg_per_kwh + P["cannabis.inputs_kgco2e_per_kg"]
    lo, hi = P["cannabis.indoor_us_low_kgco2e_per_kg"], P["cannabis.indoor_us_high_kgco2e_per_kg"]
    t = m2 * y / 1000
    return dict(flower_t_per_year=t, kwh_per_kg=kwh_per_kg, dga_kgco2e_per_kg=fp,
                threshold_kgco2e_per_kg=P["cannabis.mark_threshold_kgco2e_per_kg"],
                meets_threshold=fp <= P["cannabis.mark_threshold_kgco2e_per_kg"],
                reduction_vs_indoor_low=1 - fp / lo, reduction_vs_indoor_high=1 - fp / hi,
                avoided_mt_if_displacing_indoor_low=t * (lo - fp) / 1e6, avoided_mt_if_displacing_indoor_high=t * (hi - fp) / 1e6)


def workforce(P, A, renew_gw):
    fte = {
        "data-centre operations": A["facility_mw"] / 1000 * P["workforce.facility_fte_per_gw"],
        "food: greenhouses, RAS, processing": A["population"] / 1000 * P["workforce.food_fte_per_1000_residents"],
        "Low Carbon Cannabis": P["cannabis.greenhouse_m2"] / 1000 * P["workforce.cannabis_fte_per_1000_m2"],
        "free EV fleet and charging": A["shared_evs"] / 150 * P["workforce.ev_fleet_fte_per_150_vehicles"],
        "hot water, distillation, drying, river loop": P["workforce.heat_water_fte"],
        "wind, solar, storage, renewable-fuel engines": renew_gw * P["workforce.energy_fte_per_gw_renewable"],
    }
    total = sum(fte.values())
    return dict(fte=fte, total_fte=total, fte_per_gw_facility=total / (A["facility_mw"] / 1000))


def recovery(P, W, A, bed_cost=None):
    bed_cost = P["recovery.bed_cost_usd_month"] if bed_cost is None else bed_cost
    initial = W["total_fte"] * P["workforce.recovery_priority_share"]
    yearly_new = W["total_fte"] * P["workforce.annual_turnover"] * P["workforce.recovery_priority_share"]
    parts = initial                                            # steady-state participants on payroll
    coaches = math.ceil(parts / P["recovery.coach_ratio"])
    beds_emp = parts * P["recovery.beds_per_participant"]
    beds_comm = A["population"] / 1000 * P["recovery.community_beds_per_1000_residents"]
    beds = math.ceil(beds_emp + beds_comm)
    houses = math.ceil(beds / P["recovery.beds_per_house"])
    cost = {
        "peer recovery coaches": coaches * P["recovery.coach_cost_usd"],
        "MOUD-aware random testing": parts * P["recovery.tests_per_year"] * P["recovery.test_cost_usd"],
        "treatment gap funding": parts * P["recovery.treatment_gap_usd_per_participant"],
        "paid return-to-treatment leave": parts * P["recovery.recurrence_rate_per_year"] *
                                          P["recovery.return_to_work_leave_weeks"] / 52 * P["workforce.mean_loaded_wage_usd"],
        "supervised recovery housing (free to residents)": beds * bed_cost * 12,
    }
    return dict(participants=parts, new_participants_per_year=yearly_new, coaches=coaches,
                beds_for_participants=beds_emp, beds_for_community=beds_comm, beds=beds, houses=houses,
                cost_usd=cost, total_usd=sum(cost.values()),
                housing_usd_low=beds * P["recovery.bed_cost_usd_month.low"] * 12,
                housing_usd_high=beds * P["recovery.bed_cost_usd_month.high"] * 12)


def shelter(P, R):
    """Animal shelter and adoption center staffed by a veterinarian and an assistant, with optional volunteering by
    Free From Fentanyl participants (purpose and routine; never a condition of employment or housing)."""
    n = P["shelter.centers"]
    cost = {
        "veterinarian": n * P["shelter.veterinarian_loaded_usd"],
        "veterinary assistant": n * P["shelter.vet_assistant_loaded_usd"],
        "animal care (food, vaccines, spay/neuter, microchips)": n * P["shelter.animals_per_year"] * P["shelter.care_usd_per_animal"],
        "operating overhead": n * P["shelter.operating_overhead_usd"],
        "building (annuity)": n * P["shelter.building_capex_usd"] * crf(P["economics.discount_rate"], P["shelter.life_years"]),
    }
    vols = R["participants"] * P["shelter.volunteer_share_of_participants"]
    hours = vols * P["shelter.volunteer_hours_per_week"] * 52
    return dict(cost_usd=cost, total_usd=sum(cost.values()), capex_usd=n * P["shelter.building_capex_usd"],
                animals_per_year=n * P["shelter.animals_per_year"], volunteers=vols, volunteer_hours_per_year=hours,
                volunteer_fte_equivalent=hours / 2080)


def economics(P, A, R, W, C, port, SH=None, served_twh=None, nodes=None, TH=None):
    r, n = P["economics.discount_rate"], P["economics.life_years"]
    a = crf(r, n)
    it_kw = A["facility_mw"] * 1000 * P["dga.it_share_of_facility"]
    dl = (TH or {}).get("delivered_twh") or A["heat_demand_twh_th"]
    sw_t = (TH or {}).get("seaweed_t_dw", 0.0); mg_t = (TH or {}).get("market_greenhouse_t", 0.0); ms_t = (TH or {}).get("market_seafood_t", 0.0)
    ind_twh = dl.get("food-processing preheat", 0) + dl.get("pulp-mill preheat", 0) + dl.get("lumber kilns", 0)
    rev = {
        "compute lease (IT kW)": it_kw * P["economics.colo_usd_per_kw_month"] * 12 * P["economics.occupancy"],
        "surplus electricity sales": port["export_twh"] * 1e6 * P["dga.grid_sale_usd_per_mwh"],
        "Low Carbon Cannabis wholesale": C["flower_t_per_year"] * 1000 * P["cannabis.wholesale_usd_per_kg"],
        "market greenhouse produce": mg_t * 1000 * P["economics.market_produce_usd_kg"],
        "market seafood": ms_t * 1000 * P["economics.market_seafood_usd_kg"],
        "dried Asparagopsis to farmers (subsidised price)": sw_t * 1000 * P["economics.seaweed_farmer_price_usd_kg"],
        "heat sold to food processors and mills": ind_twh * 1e6 * P["economics.industrial_heat_usd_per_mwh"],
        "discounted farm drying fees": dl.get("farm drying (discounted)", 0) * 1e6 * P["economics.displaced_fuel_usd_per_mwh_th"] * (1 - P["thermal.farm_drying_discount"]),
    }
    dc_capex = A["facility_mw"] * P["economics.dc_capex_usd_per_mw"]
    en_capex = (port["wind_gw"] * 1e6 * P["economics.wind_capex_usd_per_kw"] + port["pv_gw"] * 1e6 * P["economics.pv_capex_usd_per_kw"]
                + port["battery_gwh"] * 1e6 * P["economics.battery_capex_usd_per_kwh"] + P["dga.backup_engine_mw"] * 1e3 * P["economics.engine_capex_usd_per_kw"])
    gh_m2_all = A["food_greenhouse_m2"] + mg_t * 1000 / P["community.greenhouse_yield_kg_m2"] + P["cannabis.greenhouse_m2"]
    sw_m2 = sw_t * th.seaweed_market(P)["m2_per_t"]
    food_capex = gh_m2_all * P["economics.greenhouse_capex_usd_m2"] + (A["seafood_t"] + ms_t) * 1000 * P["economics.ras_capex_usd_per_kg_yr"] \
                 + sw_m2 * P["economics.seaweed_capex_usd_m2"]
    connected = A["households"] * P["thermal.space_heat_connection_rate"]
    dry_twh = dl.get("farm drying (discounted)", 0) + dl.get("lumber kilns", 0) + sw_t * th.seaweed_market(P)["kwh_dry_per_kg"] / 1e6
    cows = P["thermal.dairy_cows_in_catchment"]
    heat_capex = A["households"] * P["economics.dhw_connection_capex_usd"] + connected * P["economics.space_heat_capex_usd_per_household"] \
                 + A["distilled_m3_per_year"] / 365 * P["economics.med_capex_usd_per_m3_day"] \
                 + dry_twh * 1e9 / 2000 * P["economics.dryer_capex_usd_per_kw_th"] \
                 + (dl.get("food-processing preheat", 0) + dl.get("pulp-mill preheat", 0)) * 1e9 / HRS * P["economics.lumber_pulp_hx_capex_usd_per_kw_th"] \
                 + (TH or {}).get("ptes_capex_usd", 0.0) + cows * P["economics.digester_capex_usd_per_cow"] \
                 + (float(nodes.return_pipe_km.sum()) if nodes is not None and "return_pipe_km" in nodes else 0.0) * P["river.return_pipe_capex_usd_per_km"]
    n_hyb = A["population"] * P["community_carbon.free_hybrid_per_person"]
    biogas_mwh = cows * P["thermal.biogas_mwh_ch4_per_cow_yr"]
    cost = {
        "data-centre capital (annuity) + O&M": dc_capex * (a + P["economics.dc_opex_share_of_capex"]),
        "energy portfolio capital (annuity) + O&M": en_capex * (a + P["economics.renewable_om_share"]),
        "renewable fuel + imports": port["fuel_cost_usd"] + port["import_cost_usd"],
        "food, seafood and seaweed capital (annuity)": food_capex * a,
        "free produce + seafood operating cost": A["produce_t"] * 1000 * P["economics.produce_cost_usd_kg"] + A["seafood_t"] * 1000 * P["economics.seafood_cost_usd_kg"],
        "market produce, seafood and seaweed operating cost": mg_t * 1000 * P["economics.produce_cost_usd_kg"] + ms_t * 1000 * P["economics.seafood_cost_usd_kg"] + sw_t * 1000 * P["economics.seaweed_opex_usd_kg"],
        "free hot water + heat network, dryers, digesters, PTES (annuity)": heat_capex * a,
        "chloramine dosing + monitoring, digester leak detection": A["households"] * P["economics.dhw_chloramine_opex_usd_per_household_yr"] + P["economics.digesters"] * P["economics.leak_detection_usd_per_digester_yr"],
        "free biogas (upgrading + delivery)": biogas_mwh * P["economics.biogas_upgrading_usd_per_mwh"] * P["community_carbon.free_biogas_to_residents"],
        "free EVs and hybrids (annuity) + upkeep": A["shared_evs"] * (P["economics.ev_capex_usd"] * crf(r, P["economics.ev_life_years"]) + P["economics.ev_om_usd_yr"])
                                                     + n_hyb * (P["economics.hybrid_capex_usd"] * crf(r, P["economics.hybrid_life_years"]) + P["economics.ev_om_usd_yr"]),
        "renewable-fuel subsidy to residents": A["subsidised_fuel_mgal"] * 1e6 * P["community.fuel_subsidy_usd_per_gal"],
        "Free From Fentanyl + recovery housing": R["total_usd"],
        "Animal shelter and adoption center": SH["total_usd"] if SH else 0.0,
        "payroll (all FTE)": W["total_fte"] * P["workforce.mean_loaded_wage_usd"],
    }
    inkind = {
        "free produce": A["produce_t"] * 1000 * P["economics.produce_value_usd_kg"],
        "free seafood": A["seafood_t"] * 1000 * P["economics.seafood_value_usd_kg"],
        "free household hot water + space heat": (dl.get("free household hot water", 0) + dl.get("space heat (connected buildings)", 0)) / (1 + P["thermal.network_loss"]) * 1e6 * P["economics.heat_value_usd_per_mwh"],
        "free biogas": biogas_mwh * P["economics.heat_value_usd_per_mwh"] * P["community_carbon.free_biogas_to_residents"],
        "free EV charging + shared EV use": A["ev_miles"] / P["community.ice_mpg"] * P["community.gasoline_usd_per_gal"],
    }
    # gas comparator for the same electric service (energy cost only; same data-centre and community costs apply to either)
    L = served_twh if served_twh else A["electricity_total_twh"]; peak_gw = L * 1000 / HRS * 1.10
    gas_cap_cost = peak_gw * P["economics.gas_reserve_margin"] * 1e6 * P["economics.gas_ccgt_capex_usd_per_kw"] * a
    gas_fuel = L / P["stratos.ccgt_hhv_efficiency"] * MMBTU_PER_TWH * P["economics.gas_price_usd_per_mmbtu"]
    gas_energy_cost = gas_cap_cost + gas_fuel + L * 1e6 * P["economics.gas_om_usd_per_mwh"]
    dga_energy_cost = cost["energy portfolio capital (annuity) + O&M"] + cost["renewable fuel + imports"] - rev["surplus electricity sales"]
    other_rev = sum(rev.values()) - rev["compute lease (IT kW)"]
    breakeven = (sum(cost.values()) - other_rev) / (it_kw * 12 * P["economics.occupancy"])
    services = sum(cost[k] for k in cost if k.startswith(("food", "free", "chloramine", "renewable-fuel subsidy", "Free From", "Animal")))
    return dict(revenue_usd=rev, revenue_total=sum(rev.values()), cost_usd=cost, cost_total=sum(cost.values()),
                free_services_cost_usd=services,
                dga_energy_cost_usd=dga_energy_cost, gas_energy_cost_usd=gas_energy_cost,
                dga_energy_usd_per_mwh=dga_energy_cost / (L * 1e6), gas_energy_usd_per_mwh=gas_energy_cost / (L * 1e6),
                breakeven_colo_usd_per_kw_month=breakeven,
                deficit_usd=sum(cost.values()) - sum(rev.values()),
                note_inkind="In-kind value is a social benefit to residents, not revenue; it cannot pay the deficit.",
                revenue_at_high_colo=sum(rev.values()) + it_kw * 12 * P["economics.occupancy"] * (P["economics.colo_usd_per_kw_month_high"] - P["economics.colo_usd_per_kw_month"]),
                margin_after_free_services=sum(rev.values()) - sum(cost.values()),
                inkind_value_usd=inkind, inkind_total=sum(inkind.values()),
                capex_usd=dict(data_centre=dc_capex, energy=en_capex, food=food_capex, heat_water_river=heat_capex),
                note="Screening ledger with author assumptions; not an investment case. Server hardware is tenant-owned and excluded.")


# ----------------------------------------------------------------------------- E. Weather -> capacity factors
def power_curve(v, cut_in=3.0, rated=11.5, cut_out=25.0):
    v = np.asarray(v, float)
    p = np.clip((v ** 3 - cut_in ** 3) / (rated ** 3 - cut_in ** 3), 0, 1)
    p[(v < cut_in) | (v >= cut_out)] = 0.0
    return p


def wind_cf_from_era5(df, hub=120.0, losses=0.12, beta=1.0):
    v100 = df["wind_speed_100m"].to_numpy(float) * beta; v10 = np.maximum(df["wind_speed_10m"].to_numpy(float), 0.5)
    alpha = np.clip(np.log(np.maximum(v100 / beta, 0.5) / v10) / np.log(10.0), 0.05, 0.40)
    vh = v100 * (hub / 100.0) ** alpha
    return power_curve(vh) * (1 - losses)


def pv_cf_from_era5(df, derate=0.84, gamma=-0.0035):
    ghi = np.clip(df["shortwave_radiation"].to_numpy(float), 0, None)
    tc = df["temperature_2m"].to_numpy(float) + 0.03 * ghi
    return np.clip(ghi / 1000.0 * 1.10 * derate * (1 + gamma * (tc - 25.0)), 0, 1)


def _drop_feb29(df):
    t = pd.to_datetime(df["time_utc"])
    return df.loc[~((t.dt.month == 2) & (t.dt.day == 29))].reset_index(drop=True)


def load_weather(nodes, sites, y0, y1):
    def rd(name):
        import re
        f = HERE / f"dga_era5_{re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')}.csv.gz"
        if not f.exists():
            return None
        df = pd.read_csv(f); t = pd.to_datetime(df["time_utc"])
        df = df[(t.dt.year >= y0) & (t.dt.year <= y1)]
        df = _drop_feb29(df); num = df.columns.drop("time_utc")
        df[num] = df[num].apply(pd.to_numeric, errors="coerce").interpolate(limit=6).ffill().bfill()
        return df
    W = {s: rd(s) for s in sites.wind_site}; N = {c: rd(c) for c in nodes.community}
    missing = [k for k, v in {**W, **N}.items() if v is None]
    if missing:
        return None, missing
    lens = {len(v) for v in {**W, **N}.values()}
    if len(lens) != 1:
        return None, [f"unequal series lengths {sorted(lens)}"]
    return dict(wind=W, nodes=N, time=pd.to_datetime(next(iter(N.values()))["time_utc"]).to_numpy()), []


# ----------------------------------------------------------------------------- F. Hourly heat cascade + river per node
def _usgs_daily(site, param, days):
    f = HERE / f"dga_usgs_{site}_{param}.csv"
    if not f.exists():
        return None
    d = pd.read_csv(f); d["date"] = pd.to_datetime(d["date"])
    v = pd.to_numeric(d["value"], errors="coerce"); v.index = d["date"]
    v = v[~v.index.duplicated()].sort_index()
    return v.reindex(days)


def _doy_clim(series_list, days):
    """Day-of-year climatology (31-day smoothed) built from whichever records exist."""
    s = pd.concat([x.dropna() for x in series_list if x is not None and x.notna().any()])
    if s.empty:
        return None
    clim = s.groupby(s.index.dayofyear).mean().reindex(range(1, 367)).interpolate(limit_direction="both")
    clim = pd.concat([clim.iloc[-15:], clim, clim.iloc[:15]]).rolling(31, center=True).mean().iloc[15:-15]
    clim.index = range(1, 367)
    return pd.Series(clim.reindex(days.dayofyear).to_numpy(), index=days)


def _first_series(sites, days, kind, system, P):
    """First candidate gauge with data. kind 'flow' -> daily mean discharge (m3/s); 'temp' -> daily maximum, else
    daily mean + diel offset. Returns (series, gauge, metric)."""
    for site in sites:
        if kind == "flow":
            v = _usgs_daily(site, "00060", days)
            if v is not None and v.notna().sum() > 365:
                return v * 0.0283168, site, "daily mean flow"
        else:
            mx = HERE / f"dga_usgs_{site}_00010max.csv"
            if mx.exists() and os.environ.get("DGA_RIVER_FALLBACK") != "1":   # v2.5: =1 reproduces the mean+offset bound
                d = pd.read_csv(mx); d["date"] = pd.to_datetime(d["date"])
                v = pd.to_numeric(d["value"], errors="coerce"); v.index = d["date"]
                v = v[~v.index.duplicated()].sort_index().reindex(days)
                if v.notna().sum() > 30:
                    return v, site, "daily maximum (USGS 00001)"
    if kind == "temp":
        off = P["river.diel_offset_yakima_c"] if system == "Yakima" else P["river.diel_offset_columbia_c"]
        for site in sites:
            v = _usgs_daily(site, "00010", days)
            if v is not None and v.notna().sum() > 30:
                return v + off, site, f"daily mean + {off} C (no daily-maximum file)"
    return None, None, "none"


def _increment(rule, t):
    return 34.0 / (t + 9.0) if rule == "34/(T+9)" else 28.0 / (t + 7.0)


def load_river(P, nodes, wx, A=None):
    """Segments in discharge order (dga_river_map.json). For each day and segment:
    upstream DGA warming dT_up = (heat discharged upstream)/(rho cp Q)  [carried fully mixed, no atmospheric loss];
    allowance = rho cp Q * min(0.25 * min(increment(T+dT_up), crit - T - dT_up), crit - T - dT_up), shared by MW;
    zero when T + dT_up >= crit (central case; Table 602 0.3 C single-source allowance as a sensitivity switch).
    Each node is assumed to discharge min(allowance, its mean residual heat) when propagating heat downstream."""
    mp = HERE / "dga_river_map.json"
    if not mp.exists():
        return None, "dga_river_map.json missing", {}
    cfg = json.loads(mp.read_text()); segs = cfg["segments"]
    t = pd.DatetimeIndex(wx["time"]); days = pd.DatetimeIndex(t.normalize().unique()); hour_day = t.normalize()
    mw = nodes.set_index("community").facility_mw; pop = nodes.set_index("community").population_2020
    rc = P["river.rho_cp_mj_per_m3_k"]; mix = P["river.chronic_mixing_flow_share"]
    if A is not None:
        loop_use = A["heat_from_loop_twh"] * 1e6 / HRS
        resid = {c: mw[c] * P["dga.facility_load_factor"] * P["dga.liquid_heat_capture_fraction"] - loop_use * pop[c] / pop.sum() for c in mw.index}
    else:
        resid = {c: mw[c] * P["dga.facility_load_factor"] * P["dga.liquid_heat_capture_fraction"] for c in mw.index}
    carried = {}           # system -> upstream DGA heat (MW, daily array)
    inflow = {}            # segment name -> heat entering from another system
    out, diag = {}, {}
    for sg in segs:
        q, qsite, _ = _first_series(sg["flow"], days, "flow", sg["system"], P)
        tw, tsite, metric = _first_series(sg["temp"], days, "temp", sg["system"], P)
        if q is None or tw is None:
            continue
        q_obs = int(q.notna().sum()); n_obs = int(tw.notna().sum())
        q = q.interpolate(limit=10, limit_direction="both").fillna(q.median()).to_numpy()
        tw = tw.interpolate(limit=5, limit_area="inside")
        tw = tw.fillna(_doy_clim([tw], days)).fillna(sg["criterion_c"] + 1).to_numpy()
        crit = sg["criterion_c"]
        up = carried.get(sg["system"], np.zeros(len(days))) + inflow.get(sg["name"], np.zeros(len(days)))
        dt_up = up / (rc * q)
        teff = tw + dt_up
        head = np.maximum(crit - teff, 0.0)
        allow = rc * q * np.minimum(mix * np.minimum(_increment(sg["increment"], teff), head), head)
        if P.get("river.warm_allowance_enabled", 0):
            allow = np.where(teff >= crit, rc * q * P["river.cumulative_allowance_c"] * P["river.dga_share_of_cumulative"], allow)
        allow = np.where(teff >= crit, allow if P.get("river.warm_allowance_enabled", 0) else 0.0, allow)
        mws = mw[sg["nodes"]].sum(); disch = np.zeros(len(days))
        for c in sg["nodes"]:
            a_c = allow * mw[c] / mws
            out[c] = pd.Series(a_c, index=days).reindex(hour_day).to_numpy()
            disch += np.minimum(a_c, resid[c])
        carried[sg["system"]] = up + disch
        if sg.get("outflow_to"):
            inflow[sg["outflow_to"]] = inflow.get(sg["outflow_to"], np.zeros(len(days))) + carried[sg["system"]]
        diag[sg["name"]] = dict(system=sg["system"], nodes=sg["nodes"], flow_site=qsite, temp_site=tsite, temp_metric=metric,
                                criterion_c=crit, increment=sg["increment"], rule=sg["rule"],
                                temp_days_observed=n_obs, flow_days_observed=q_obs, days=len(days), temp_observed_share=n_obs / len(days),
                                mean_flow_m3s=float(q.mean()), p10_flow_m3s=float(np.percentile(q, 10)),
                                days_at_or_above_criterion_per_year=float((tw >= crit).sum() / (len(days) / 365)),
                                days_closed_by_upstream_dga_per_year=float(((tw < crit) & (teff >= crit)).sum() / (len(days) / 365)),
                                mean_upstream_dga_warming_c=float(dt_up.mean()), max_upstream_dga_warming_c=float(dt_up.max()),
                                mean_allowance_mw=float(allow.mean()),
                                summer_allowance_mw=float(allow[days.month.isin([7, 8, 9])].mean()),
                                facility_mw=float(mws))
    return (out or None), f"{len(out)} of 18 nodes have river limits (discharge-order march)", diag


# ----------------------------------------------------------------------------- G. Hourly electric dispatch
def dispatch(P, load_mw, wind_cf, pv_cf, wind_gw, pv_gw, batt_gwh, years, biogas_mwh_e_yr, flex_mw=None):
    T = len(load_mw); wind = wind_cf * wind_gw * 1000; pv = pv_cf * pv_gw * 1000
    cap = batt_gwh * 1000; pmax = cap / P["dga.battery_hours"]; eta = math.sqrt(P["dga.battery_rte"])
    eng = P["dga.backup_engine_mw"]; eff = P["dga.engine_efficiency"]
    hvo_cap = P["dga.hvo_ml_per_year_cap"] * 1e6 * P["dga.hvo_mj_per_l"] / 3600 * eff        # MWh_e per yr
    b100_cap = P["dga.b100_ml_per_year_cap"] * 1e6 * P["dga.b100_mj_per_l"] / 3600 * eff
    imp_cap, exp_cap = P["dga.grid_import_cap_mw"], P["dga.grid_export_cap_mw"]
    soc = 0.5 * cap
    if flex_mw is None:
        flex_mw = P.get("dga.flex_compute_share", 0.0) * P.get("_facility_mw_avg", 0.0)
    out = {k: np.zeros(T) for k in ("ch", "dis", "bio", "b100", "hvo", "imp", "exp", "curt", "flex", "uns")}
    y_prev = None
    for h in range(T):
        y = years[h]
        if y != y_prev:
            rem_bio, rem_b100, rem_hvo, y_prev = biogas_mwh_e_yr, b100_cap, hvo_cap, y
        net = wind[h] + pv[h] - load_mw[h]
        if net >= 0:
            c = min(net, pmax, (cap - soc) / eta); soc += c * eta; out["ch"][h] = c; net -= c
            e = min(net, exp_cap); out["exp"][h] = e; out["curt"][h] = net - e
        else:
            need = -net
            d = min(need, pmax, soc * eta); soc -= d / eta; out["dis"][h] = d; need -= d
            room = eng
            g = min(need, room, rem_bio); out["bio"][h] = g; need -= g; room -= g; rem_bio -= g      # local biogas first
            i = min(need, imp_cap); out["imp"][h] = i; need -= i                                     # then firm imports
            g = min(need, room, rem_b100); out["b100"][h] = g; need -= g; room -= g; rem_b100 -= g   # then stored liquid fuels
            g = min(need, room, rem_hvo); out["hvo"][h] = g; need -= g; room -= g; rem_hvo -= g
            fx = min(need, flex_mw); out["flex"][h] = fx; out["uns"][h] = need - fx
    out["wind"], out["pv"], out["load"] = wind, pv, load_mw
    return out


def summarise_dispatch(P, d, years, wind_gw, pv_gw, batt_gwh):
    ny = len(np.unique(years)); tw = lambda x: x.sum() / 1e6 / ny
    eff = P["dga.engine_efficiency"]
    fuel_mj = {k: d[k].sum() / ny * 3600 / eff for k in ("bio", "b100", "hvo")}      # MJ fuel per yr (MWh_e*3600/eff)
    co2 = {
        "wind (lifecycle)": tw(d["wind"] - 0) * 1e9 * P["dga.wind_lifecycle_g_per_kwh"] / 1e12,
        "solar PV (lifecycle)": tw(d["pv"]) * 1e9 * P["dga.pv_lifecycle_g_per_kwh"] / 1e12,
        "batteries (embodied, annualised)": batt_gwh * 1e6 * P["dga.battery_kgco2e_per_kwh_cap"] / P["dga.battery_life_years"] / 1e9,
        "grid imports": tw(d["imp"]) * 1e9 * P["dga.grid_import_kg_per_kwh"] / 1e9,
        "biogas engines": fuel_mj["bio"] * P["dga.biogas_gco2e_per_mj"] / 1e12,
        "B100 engines": fuel_mj["b100"] * P["dga.b100_gco2e_per_mj"] / 1e12,
        "HVO engines": fuel_mj["hvo"] * P["dga.hvo_gco2e_per_mj"] / 1e12,
    }
    per_year_uns = pd.Series(d["uns"]).groupby(years).sum() / 1000
    per_year_flex = pd.Series(d["flex"]).groupby(years).sum()
    fac_mwh_yr = P.get("_facility_mw_avg", 1.0) * 8760
    fuel_cost = fuel_mj["hvo"] / P["dga.hvo_mj_per_l"] * P["economics.hvo_usd_per_l"] + fuel_mj["b100"] / P["dga.b100_mj_per_l"] * P["economics.b100_usd_per_l"]
    return dict(wind_gw=wind_gw, pv_gw=pv_gw, battery_gwh=batt_gwh, years=ny,
                load_twh=tw(d["load"]), wind_twh=tw(d["wind"]), pv_twh=tw(d["pv"]),
                wind_cf=float(d["wind"].mean() / (wind_gw * 1000)) if wind_gw else 0.0,
                pv_cf=float(d["pv"].mean() / (pv_gw * 1000)) if pv_gw else 0.0,
                import_twh=tw(d["imp"]), export_twh=tw(d["exp"]), curtail_twh=tw(d["curt"]),
                biogas_twh_e=tw(d["bio"]), b100_twh_e=tw(d["b100"]), hvo_twh_e=tw(d["hvo"]),
                hvo_ml=fuel_mj["hvo"] / P["dga.hvo_mj_per_l"] / 1e6, b100_ml=fuel_mj["b100"] / P["dga.b100_mj_per_l"] / 1e6,
                unserved_twh_total=d["uns"].sum() / 1e6, unserved_gwh_worst_year=float(per_year_uns.max()),
                flex_twh=tw(d["flex"]), flex_hours_per_year=float((d["flex"] > 0).sum() / ny),
                flex_share_mean=float(per_year_flex.mean() / fac_mwh_yr), flex_share_worst_year=float(per_year_flex.max() / fac_mwh_yr),
                flex_worst_year=int(per_year_flex.idxmax()), max_flex_mw=float(d["flex"].max()),
                max_unserved_mw=float(d["uns"].max()), import_share=tw(d["imp"]) / tw(d["load"]),
                carbon_mt=co2, carbon_total_mt=sum(co2.values()),
                kg_co2e_per_mwh=sum(co2.values()) * 1e9 / (tw(d["load"]) * 1e6),
                fuel_cost_usd=fuel_cost, import_cost_usd=tw(d["imp"]) * 1e6 * P["economics.import_usd_per_mwh"])


def size_portfolio(P, load, wcf, pcf, years, bio_mwh, grid=None):
    grid = grid or dict(wind=[3, 4, 5, 6, 7], pv=[2, 4, 6, 8, 10, 12, 14, 16], batt=[4, 8, 16, 24, 32, 48])
    a = crf(P["economics.discount_rate"], P["economics.life_years"]); best = None; tried = []
    for w in grid["wind"]:
        for s in grid["pv"]:
            for b in grid["batt"]:
                d = dispatch(P, load, wcf, pcf, w, s, b, years, bio_mwh)
                r = summarise_dispatch(P, d, years, w, s, b)
                cost = (w * 1e6 * P["economics.wind_capex_usd_per_kw"] + s * 1e6 * P["economics.pv_capex_usd_per_kw"]
                        + b * 1e6 * P["economics.battery_capex_usd_per_kwh"]) * (a + P["economics.renewable_om_share"]) \
                    + r["fuel_cost_usd"] + r["import_cost_usd"] - r["export_twh"] * 1e6 * P["dga.grid_sale_usd_per_mwh"] \
                    + r["flex_twh"] * 1e6 * P["dga.flex_cost_usd_per_mwh"]
                ok = r["unserved_twh_total"] < 1e-6 and r["import_share"] <= 0.15 and r["flex_share_worst_year"] <= P["dga.flex_max_annual_share"]
                tried.append(dict(wind_gw=w, pv_gw=s, battery_gwh=b, annual_cost_usd=cost, ok=ok, flex_share_worst_year=r["flex_share_worst_year"],
                                  unserved_twh=r["unserved_twh_total"], import_share=r["import_share"], carbon_mt=r["carbon_total_mt"]))
                key = (0 if ok else 1, cost if ok else r["unserved_twh_total"])
                if best is None or key < best[0]:
                    best = (key, (w, s, b), r, d)
    return best, pd.DataFrame(tried)


# ----------------------------------------------------------------------------- H. Pre-dispatch screening (used only until data arrive)
def screening_portfolio(P, A):
    """Annual energy balance used ONLY while hourly data are pending; replaced by size_portfolio()."""
    L = A["electricity_total_twh"]; out = {}
    for lab, imp, fuel in (("low", 0.05, 0.01), ("central", 0.10, 0.03), ("high", 0.15, 0.05)):
        ren = L * (1 - imp - fuel) * 1.10                                   # 10% curtail/storage loss
        wind_twh, pv_twh = 0.65 * ren, 0.35 * ren
        wind_gw = wind_twh * 1000 / (P["dga.screening_wind_cf"] * HRS); pv_gw = pv_twh * 1000 / (P["dga.screening_pv_cf"] * HRS)
        batt = 2.0 * L * 1000 / HRS                                         # GWh = 2 h of mean load (GW)
        fuel_mj = L * fuel * 1e9 * 3.6 / P["dga.engine_efficiency"]
        co2 = (wind_twh * P["dga.wind_lifecycle_g_per_kwh"] + pv_twh * P["dga.pv_lifecycle_g_per_kwh"]) / 1000 \
            + batt * 1e6 * P["dga.battery_kgco2e_per_kwh_cap"] / P["dga.battery_life_years"] / 1e9 \
            + L * imp * P["dga.grid_import_kg_per_kwh"] + fuel_mj * P["dga.hvo_gco2e_per_mj"] / 1e12
        out[lab] = dict(import_share=imp, fuel_share=fuel, wind_gw=wind_gw, pv_gw=pv_gw, battery_gwh=batt,
                        wind_twh=wind_twh, pv_twh=pv_twh, export_twh=0.0, carbon_total_mt=co2,
                        kg_co2e_per_mwh=co2 * 1e9 / (L * 1e6),
                        fuel_cost_usd=fuel_mj / P["dga.hvo_mj_per_l"] * P["economics.hvo_usd_per_l"], import_cost_usd=L * imp * 1e6 * P["economics.import_usd_per_mwh"])
    return out


# ----------------------------------------------------------------------------- main
def gas_matched(P, twh):
    return {f"Stratos-type gas serving DGA's {twh:.2f} TWh | {k}": gas_ledger(P, twh, eff, leak)
            for k, eff, leak in (("CCGT 57%, 1% CH4", P["stratos.ccgt_hhv_efficiency"], P["stratos.ch4_leak_fraction"]),
                                 ("CCGT 57%, 2.3% CH4", P["stratos.ccgt_hhv_efficiency"], P["stratos.ch4_leak_fraction_high"]),
                                 ("recip 44%, 1% CH4", P["stratos.recip_engine_hhv_efficiency"], P["stratos.ch4_leak_fraction"]))}


def architecture_decomposition(P, A, port, hp_twh, heat_twh=None):
    """Controlled 2x2 comparison at identical service: the same facility electricity (IT workload, same PUE) PLUS the
    same 2.05 TWh_th of heat services.  Central campuses supply that heat from gas boilers/kilns (they have no heat
    customers); distributed nodes supply it from the computing loop plus heat-pump electricity.  Electricity supply is
    either Stratos-type gas (CCGT 57%, 1% CH4) or DGA's dispatched renewable portfolio at its hourly intensity."""
    fac = A["facility_twh"]; heat = heat_twh if heat_twh is not None else A["heat_total_twh_th"]
    gas_kg = gas_ledger(P, 1.0, P["stratos.ccgt_hhv_efficiency"], P["stratos.ch4_leak_fraction"])["kg_co2e_per_mwh"]
    ren_kg = port["kg_co2e_per_mwh"]
    boiler = gas_ledger(P, heat, P["decomposition.boiler_efficiency"], P["stratos.ch4_leak_fraction"])["total_mt_co2e"]
    cop = P["decomposition.central_hp_cop"]; hp_central = heat / cop
    cells = {
        "central + gas power": fac * gas_kg / 1000 + boiler,
        "central + renewable power": fac * ren_kg / 1000 + boiler,
        "central + gas power, heat pumps": (fac + hp_central) * gas_kg / 1000,
        "central + renewable power, heat pumps": (fac + hp_central) * ren_kg / 1000,
        "distributed + gas power": (fac + hp_twh) * gas_kg / 1000,
        "distributed + renewable power": (fac + hp_twh) * ren_kg / 1000,
    }
    hp_sens = {f"COP {c}": (heat / c - hp_twh) * ren_kg / 1000 for c in (2.5, 3.0, 3.5)}
    return dict(cells_mt=cells, boiler_mt=boiler, heat_twh_th=heat, hp_twh=hp_twh, central_hp_twh=hp_central, central_hp_cop=cop,
                gas_kg_per_mwh=gas_kg, ren_kg_per_mwh=ren_kg,
                fuel_effect_mt=cells["central + gas power"] - cells["central + renewable power"],
                architecture_effect_gas_mt=cells["central + gas power"] - cells["distributed + gas power"],
                architecture_effect_ren_mt=cells["central + renewable power"] - cells["distributed + renewable power"],
                architecture_effect_vs_hp_ren_mt=cells["central + renewable power, heat pumps"] - cells["distributed + renewable power"],
                architecture_effect_vs_hp_gas_mt=cells["central + gas power, heat pumps"] - cells["distributed + gas power"],
                architecture_effect_vs_hp_ren_by_cop=hp_sens,
                note=("Service = facility electricity + the same heat services. Central campuses supply that heat either from "
                      "gas boilers or from electric heat pumps; distributed nodes from the server loop plus heat-pump boost. "
                      "Community electric loads (RAS, EVs, lighting) and EV tailpipe savings are excluded."))


def reconcile_headline(P, port, served):
    """The headline gap is purely a power-source effect at equal electricity: served x (gas - DGA intensity).
    Waste-heat reuse lies outside that boundary (no heat services are credited in the headline)."""
    gas_kg = gas_ledger(P, 1.0, P["stratos.ccgt_hhv_efficiency"], P["stratos.ch4_leak_fraction"])["kg_co2e_per_mwh"]
    return dict(served_twh=served, gas_kg_per_mwh=gas_kg, dga_kg_per_mwh=port["kg_co2e_per_mwh"],
                gap_mt=served * (gas_kg - port["kg_co2e_per_mwh"]) / 1000)


def fuel_evidence(P, d, port, ny):
    """HVO volumes against U.S./West Coast capacity, storage for the worst 30 days, and CI sensitivity."""
    hvo = d["hvo"]; eff = P["dga.engine_efficiency"]; mj_l = P["dga.hvo_mj_per_l"]
    l_per_mwh = 3600 / eff / mj_l
    s = pd.Series(hvo * l_per_mwh)
    win = int(P["fuels.storage_days"] * 24)
    worst_30d_ml = float(s.rolling(win).sum().max() / 1e6)
    per_year = s.groupby(np.arange(len(s)) // 8760).sum() / 1e6
    mean_mgal = port["hvo_ml"] / 3.785
    base_ci = P["dga.hvo_gco2e_per_mj"]; fuel_mj = port["hvo_ml"] * 1e6 * mj_l
    ci = {k: port["carbon_total_mt"] + fuel_mj * (P[f"fuels.{k}"] - base_ci) / 1e12 for k in ("hvo_ci_tallow", "hvo_ci_ca_average", "hvo_ci_soy")}
    return dict(mean_ml=port["hvo_ml"], worst_year_ml=float(per_year.max()), worst_30d_ml=worst_30d_ml,
                mean_mgal=mean_mgal, share_us_capacity=mean_mgal / P["fuels.us_rd_capacity_mgal_2026"],
                share_padd5_capacity=mean_mgal / P["fuels.padd5_rd_capacity_mgal_2026"],
                dga_carbon_mt_by_hvo_ci={k.replace("hvo_ci_", ""): v for k, v in ci.items()},
                fuel_cost_usd=port["fuel_cost_usd"])


def deliverability_screen(P, nodes, sites, wx, d, wcf_by_site, weights, w_gw, pv_gw, pcf_by_node, pv_w):
    """Two-zone screen (not a power flow): West = Lower Columbia, Metro Columbia, Gorge; East = Yakima Basin, Tri-Cities.
    Batteries, engines and imports are assumed sited with load. Reports the hourly east-to-west transfer needed."""
    east_nodes = nodes.region.isin(["Yakima Basin", "Tri-Cities"]).to_numpy()
    east_share_load = nodes.facility_mw[east_nodes].sum() / nodes.facility_mw.sum()
    west_sites = {"Lower Columbia ridge", "Columbia Gorge west"}
    w_west = sum(wcf_by_site[s] * weights[s] for s in sites.wind_site if s in west_sites) * w_gw * 1000
    w_east = sum(wcf_by_site[s] * weights[s] for s in sites.wind_site if s not in west_sites) * w_gw * 1000
    pv_east = sum(pcf_by_node[c] * w for c, w, e in zip(nodes.community, pv_w, east_nodes) if e) * pv_gw * 1000
    pv_west = sum(pcf_by_node[c] * w for c, w, e in zip(nodes.community, pv_w, east_nodes) if not e) * pv_gw * 1000
    firm = d["dis"] + d["bio"] + d["b100"] + d["hvo"] + d["imp"]
    west_load = d["load"] * (1 - east_share_load)
    need = np.maximum(west_load - w_west - pv_west - firm * (1 - east_share_load), 0.0)
    avail = np.maximum(w_east + pv_east + firm * east_share_load - d["load"] * east_share_load, 0.0)
    flow = np.minimum(need, avail)
    return dict(west_load_share=1 - east_share_load, east_wind_share=float(w_east.sum() / (w_east.sum() + w_west.sum())),
                transfer_mean_mw=float(flow.mean()), transfer_p99_mw=float(np.percentile(flow, 99)), transfer_max_mw=float(flow.max()),
                hours_over_1000_mw=int((flow > 1000).sum()), hours_over_2000_mw=int((flow > 2000).sum()),
                note="Screening only: no power flow, losses, N-1 or existing path ratings; batteries, engines and imports assumed sited with load.")


def bpa_validation(wcf, times):
    """Compares the calibrated ERA5 fleet with BPA balancing-authority wind (capacity proxy: rolling 30-day 99.5th pct)."""
    files = sorted(HERE.glob("dga_bpa_wind_load_*.csv.gz"))
    if not files:
        return dict(status="BPA files not present - run: python fetch_validation_data.py, or python bpa_tidy.py on saved BPA workbooks")
    b = pd.concat([pd.read_csv(f, index_col=0, parse_dates=True) for f in files]).sort_index()
    if "bpa_wind_mw" not in b:
        return dict(status="BPA files present but no wind column parsed")
    w = b["bpa_wind_mw"].clip(lower=0)
    w = w[~w.index.duplicated()]
    cap = w.rolling("30D", min_periods=24 * 10).quantile(0.995).replace(0, np.nan)
    bcf = (w / cap).clip(0, 1)
    e = pd.Series(wcf, index=pd.DatetimeIndex(times)).tz_localize("UTC").tz_convert("America/Los_Angeles").tz_localize(None)
    e = e[~e.index.duplicated()]
    j = pd.concat([e.rename("era5"), bcf.rename("bpa")], axis=1, join="inner").dropna()
    if len(j) < 24 * 60:
        return dict(status=f"too little overlap ({len(j)} h)")
    mo = j.resample("ME").mean()
    di = j.groupby(j.index.hour).mean()
    lo_e = (j["era5"] < 0.05).astype(int); lo_b = (j["bpa"] < 0.05).astype(int)
    return dict(status="ok", hours=int(len(j)), r_hourly=float(j.corr().iloc[0, 1]), r_daily=float(j.resample("D").mean().corr().iloc[0, 1]),
                r_monthly=float(mo.corr().iloc[0, 1]), r_diurnal=float(di.corr().iloc[0, 1]),
                calm_share_era5=float(lo_e.mean()), calm_share_bpa=float(lo_b.mean()),
                note="BPA capacity is approximated by a rolling 30-day 99.5th percentile; BPA's fleet location differs from the DGA wind areas.")


def _bpa_profile(times, target_cf):
    files = sorted(HERE.glob("dga_bpa_wind_load_*.csv.gz"))
    if not files:
        return None
    b = pd.concat([pd.read_csv(f, index_col=0, parse_dates=True) for f in files]).sort_index()
    if "bpa_wind_mw" not in b:
        return None
    w = b["bpa_wind_mw"].clip(lower=0); w = w[~w.index.duplicated()]
    cap = w.rolling("30D", min_periods=240).quantile(0.995).replace(0, np.nan)
    cf = (w / cap).clip(0, 1)
    idx = pd.DatetimeIndex(times).tz_localize("UTC").tz_convert("America/Los_Angeles").tz_localize(None)
    s = cf.reindex(idx, method="nearest", tolerance=pd.Timedelta("2h"))
    if s.notna().mean() < 0.8:
        return None
    s = s.interpolate(limit=6).fillna(s.mean()).to_numpy()
    return bounded_rescale(s, target_cf)


def bounded_rescale(s, target_cf, cap=1.0, tol=1e-10):
    """v2.5: scale a capacity-factor profile to a target mean without exceeding nameplate (cap). Plain multiplication
    (v2.4) pushed 3.3% of hours above 100%; here min(m*s, cap) is solved for the multiplier m by bisection."""
    s = np.clip(np.asarray(s, float), 0.0, cap)
    if s.mean() >= target_cf:
        return s * target_cf / s.mean()
    if (s > 0).mean() * cap < target_cf:
        raise ValueError("target mean not reachable under the cap")
    lo, hi = target_cf / s.mean(), cap / s[s > 0].min()
    while hi - lo > tol * hi:
        m = (lo + hi) / 2
        lo, hi = (m, hi) if np.minimum(m * s, cap).mean() < target_cf else (lo, m)
    return np.minimum(hi * s, cap)


def _wtk_profile(sites, weights, times):
    import re as _re
    per = {}
    for s_ in sites.wind_site:
        fs = sorted(HERE.glob(f"dga_wtk_{_re.sub(r'[^a-z0-9]+', '_', s_.lower()).strip('_')}_*.csv.gz"))
        if not fs:
            return None
        df = pd.concat([pd.read_csv(f) for f in fs])
        t = pd.to_datetime(dict(year=df.Year, month=df.Month, day=df.Day, hour=df.Hour))
        col = next(c for c in df.columns if "wind speed at 100m" in c.lower() or c.lower().startswith("windspeed_100m"))
        per[s_] = pd.Series(df[col].to_numpy(float), index=t)
    idx = pd.DatetimeIndex(times)
    common = idx[idx.isin(per[sites.wind_site.iloc[0]].index)]
    if len(common) < 8760:
        return None
    cf = sum(pd.Series(power_curve(per[s_].reindex(common).to_numpy()) * 0.88, index=common) * weights[s_] for s_ in sites.wind_site)
    return cf


def alternative_wind_profiles(P, wx, sites, weights, beta, load, pcf, yrs, bio, central):
    """Wind uncertainty: re-optimise under several plausible profiles (only those whose data exist)."""
    out = {}
    w, s, b = central
    fleet = lambda bb: sum(wind_cf_from_era5(wx["wind"][x], losses=P["dga.wind_losses"], beta=bb) * weights[x] for x in sites.wind_site)
    def solve(lab, wcf_alt, mask=None):
        L, PC, Y = (load, pcf, yrs) if mask is None else (load[mask], pcf[mask], yrs[mask])
        best, tried = size_portfolio(P, L, wcf_alt, PC, Y, bio)
        (ok, _), (ww, ss, bb), r, _ = best
        fixed = summarise_dispatch(P, dispatch(P, L, wcf_alt, PC, w, s, b, Y, bio), Y, w, s, b)
        out[lab] = dict(mean_cf=float(np.mean(wcf_alt)), feasible=(ok == 0), wind_gw=ww, pv_gw=ss, battery_gwh=bb,
                        import_share=r["import_share"], carbon_mt=r["carbon_total_mt"], unserved_twh=r["unserved_twh_total"],
                        annual_cost_usd=float(tried.query("ok").annual_cost_usd.min()) if tried.ok.any() else None,
                        central_portfolio_unserved_gwh=fixed["unserved_twh_total"] * 1000)
    # uniform ERA5 scaling to 24% (beyond the 28% case already reported)
    lo, hi = 0.8, 3.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fleet(mid).mean() < 0.24 else (lo, mid)
    solve("ERA5 scaled to 24% CF", fleet((lo + hi) / 2))
    bp = _bpa_profile(wx["time"], P["dga.wind_target_cf"])
    if bp is not None:
        solve("BPA observed fleet shape, scaled to 32% CF", bp)
    wt = _wtk_profile(sites, weights, wx["time"])
    if wt is not None:
        mask = pd.DatetimeIndex(wx["time"]).isin(wt.index)
        solve(f"NREL WIND Toolkit at the six areas, unscaled ({mask.sum()//8760} yr)", wt.to_numpy(), mask)
        era = fleet(beta)[mask]
        out["NREL WIND Toolkit vs calibrated ERA5 (same hours)"] = dict(wtk_mean_cf=float(wt.mean()), era5_calibrated_mean_cf=float(era.mean()),
                                                                        r_hourly=float(np.corrcoef(wt.to_numpy(), era)[0, 1]))
    return out


# ----------------------------------------------------------------------------- v1.5 community carbon, IT water, net claim
def community_carbon(P, A, TH, port, C, kg_mwh=None):
    """Reduction in the host communities' emissions from DGA's free and discounted services (Mt CO2e/yr):
    counterfactual minus DGA emissions for each service.  Stratos documents no comparable community services -> 0."""
    g = kg_mwh if kg_mwh is not None else port["kg_co2e_per_mwh"]            # DGA electricity intensity, kg/MWh
    leak = P["stratos.ch4_leak_fraction"]; cc = lambda k: P[f"community_carbon.{k}"]
    gas_th = lambda eff: gas_ledger(P, 1.0, eff, leak)["kg_co2e_per_mwh"]       # kg per MWh_th of gas heat at efficiency
    grid = cc("counterfactual_grid_kg_per_kwh") * 1000
    dl = TH["delivered_twh"]; loss = 1 + P["thermal.network_loss"]
    dhw = dl["free household hot water"] / loss; sp = dl["space heat (connected buildings)"] / loss
    it = {}
    it["free hot water (displaces gas/electric water heaters)"] = dhw * (cc("dhw_gas_share") * gas_th(cc("dhw_gas_efficiency")) + (1 - cc("dhw_gas_share")) * grid) / 1000
    it["space heat on the loop (displaces furnaces/electric heat)"] = sp * (cc("space_gas_share") * gas_th(cc("space_gas_efficiency")) + (1 - cc("space_gas_share")) * grid / cc("space_electric_cop")) / 1000
    lit = P["community.greenhouse_light_kwh_m2"] / P["community.greenhouse_yield_kg_m2"]          # kWh/kg
    prod_t = A["produce_t"] + TH["market_greenhouse_t"]
    it["free + market produce (vs imported / gas greenhouse)"] = prod_t * (cc("produce_counterfactual_kg_per_kg") - cc("produce_dga_embodied_kg_per_kg") - lit * g / 1000) / 1e6
    sea_t = A["seafood_t"] + TH["market_seafood_t"]
    it["free + market seafood (vs U.S. supply mix)"] = sea_t * (cc("seafood_counterfactual_kg_per_kg") - cc("seafood_dga_feed_kg_per_kg") - P["community.ras_elec_kwh_per_kg"] * g / 1000) / 1e6
    sw = TH["seaweed"]; head = TH["seaweed_t_dw"] * 1000 / sw["kg_dw_per_head_yr"]
    ench4 = lambda red: head * P["thermal.enteric_ch4_kg_head_yr"] * red * P["stratos.ch4_gwp100"] / 1e9
    it["Asparagopsis cattle supplement (enteric CH4)"] = ench4(P["thermal.enteric_reduction"]) - TH["seaweed_t_dw"] * 1000 * P["thermal.seaweed_elec_kwh_per_kg_dw"] * g / 1e12
    cows = P["thermal.dairy_cows_in_catchment"]; ch4_prod_t = cows * P["thermal.biogas_mwh_ch4_per_cow_yr"] / 13.9   # 13.9 MWh/t CH4
    it["manure digesters with leak detection (storage CH4)"] = (cows * P["thermal.manure_ch4_kg_cow_yr"] * P["thermal.digester_capture"] / 1000
                                                               - ch4_prod_t * P["thermal.digester_leak_fraction"]) * P["stratos.ch4_gwp100"] / 1e6
    it["free biogas to residents (displaces fossil gas)"] = cows * P["thermal.biogas_mwh_ch4_per_cow_yr"] * gas_th(1.0) / 1e9 * P["community_carbon.free_biogas_to_residents"]
    it["discounted farm drying (displaces propane/gas kilns)"] = dl["farm drying (discounted)"] * gas_th(cc("drying_gas_efficiency")) / 1000
    it["lumber kilns (fossil share)"] = dl["lumber kilns"] * cc("lumber_fossil_share") * gas_th(cc("drying_gas_efficiency")) / 1000
    it["food-processing preheat (displaces gas boilers)"] = dl["food-processing preheat"] * gas_th(cc("food_processing_boiler_efficiency")) / 1000
    it["pulp-mill preheat (fossil share)"] = dl["pulp-mill preheat"] * cc("pulp_fossil_share") * gas_th(cc("food_processing_boiler_efficiency")) / 1000
    ev_mwh = A["electricity_twh"]["free EV charging"] * 1e6
    it["free EVs + free charging (net of charging emissions)"] = (A["ev_miles"] / P["community.ice_mpg"] * P["community.gasoline_kgco2_per_gal"] * cc("gasoline_wtw_factor") - ev_mwh * g) / 1e9
    hyb_gal = A["population"] * cc("free_hybrid_per_person") * cc("hybrid_gal_per_year")
    mj_gal = 3.785 * P["dga.hvo_mj_per_l"]
    it["free hybrids + subsidised renewable fuel"] = (hyb_gal + A["subsidised_fuel_mgal"] * 1e6) * mj_gal * (cc("fossil_diesel_gco2e_per_mj") - P["dga.hvo_gco2e_per_mj"]) / 1e12
    it["Low Carbon Cannabis (vs U.S. indoor, low end)"] = C["avoided_mt_if_displacing_indoor_low"]
    tot = sum(it.values())
    sens = {f"enteric reduction {int(100*r)}%": tot - it["Asparagopsis cattle supplement (enteric CH4)"] + ench4(r)
            for r in (P["thermal.enteric_reduction_low"], P["thermal.enteric_reduction_high"])}
    return dict(items_mt=it, total_mt=tot, stratos_total_mt=0.0, cattle_head_treated=head, sensitivity_total_mt=sens,
                excluding_seaweed_mt=tot - it["Asparagopsis cattle supplement (enteric CH4)"],
                note=("Avoided emissions under GHG Protocol guidance are reported separately from DGA's own inventory. "
                      "Stratos's application documents no heat reuse, food, vehicle or fuel programme, so its community "
                      "reduction is entered as zero."))


def it_water(P, A, port, rej, S, served_twh, rej16=None):
    """v1.6 water accounting, two separate quantities:
    (a) freshwater drawn from supply (wells, springs, utilities) and consumed to run the IT;
    (b) river water evaporated in-stream by heat rejected through closed in-river exchangers (no withdrawal; the
        Columbia and Yakima flow to the Pacific; heat reaching the ocean evaporates seawater, not freshwater)."""
    w = lambda k: P[f"water.{k}"]; gpm = w("gal_per_m3")
    loop = A["facility_twh"] * 1e6 * w("dga_loop_makeup_m3_per_mwh")
    pv = port["pv_twh"] * 1e6 * w("pv_gal_per_mwh") / gpm
    supply = loop + pv
    river_evap = rej16["river_fresh_evap_m3"] if rej16 else 0.0
    k75 = "7.5 GW generation (application) | CCGT 57% HHV | 1% CH4"
    gen75 = S["cases"][k75]["electric_twh"]
    claim = lambda twh: twh * 1e6 * w("stratos_gal_per_mwh_claim") / gpm
    tower = lambda twh: twh * 1e6 * w("ngcc_tower_gal_per_mwh") / gpm
    fac = A["facility_twh"]
    col_flow_m3_yr = 7500.0 * 3.1536e7          # Columbia mean flow at the mouth, ~7,500 m3/s
    return dict(dga_m3=supply, dga_supply_freshwater_m3=supply, dga_river_evap_m3=river_evap,
                dga_river_evap_share_of_columbia_flow=river_evap / col_flow_m3_yr,
                dga_withdrawal_m3=supply, dga_l_per_mwh_it=supply / fac / 1e6 * 1000,
                dga_total_incl_river_m3=supply + river_evap,
                dga_dry_cooler_m3=supply, dga_river_loop_m3=supply + river_evap,
                stratos_same_service_claim_m3=claim(fac), stratos_same_service_tower_m3=tower(fac),
                stratos_75gw_claim_m3=claim(gen75), stratos_75gw_tower_m3=tower(gen75), stratos_75gw_twh=gen75,
                stratos_l_per_mwh_claim=w("stratos_gal_per_mwh_claim") / gpm * 1000,
                reduction_vs_same_service_claim=1 - supply / claim(fac),
                reduction_incl_river_vs_75gw=1 - (supply + river_evap) / claim(gen75),
                note=("(a) Freshwater from supply: DGA sealed-loop make-up + PV cleaning; Stratos the developer's 2 gal/MWh from a "
                      "Great Salt Lake-basin water right. (b) River water evaporated in-stream by DGA's in-river exchangers (no withdrawal), "
                      "only the part dissipated before the river reaches the Pacific. Food-production water is not IT water."))


def net_claim(P, A, port, CC, S):
    """End-user label test: IT inventory minus community reductions."""
    it_mt = A["facility_twh"] * port["kg_co2e_per_mwh"] / 1e3
    gas_kg = gas_ledger(P, 1.0, P["stratos.ccgt_hhv_efficiency"], P["stratos.ch4_leak_fraction"])["kg_co2e_per_mwh"]
    k75 = "7.5 GW generation (application) | CCGT 57% HHV | 1% CH4"
    st75 = S["cases"][k75]["total_mt_co2e"]
    net = it_mt - CC["total_mt"]
    return dict(dga_it_mt=it_mt, dga_it_kg_per_mwh=port["kg_co2e_per_mwh"], stratos_same_service_it_mt=A["facility_twh"] * gas_kg / 1e3,
                stratos_75gw_mt=st75, community_reduction_mt=CC["total_mt"], dga_net_mt=net,
                dga_net_kg_per_mwh_it=net * 1e9 / (A["it_twh"] * 1e6) / 1000,
                net_excluding_seaweed_mt=it_mt - CC["excluding_seaweed_mt"],
                carbon_reducing=net < 0, carbon_reducing_without_seaweed=(it_mt - CC["excluding_seaweed_mt"]) < 0,
                stratos_net_mt=st75, advantage_vs_stratos_75gw_mt=st75 - net,
                note="Net = DGA IT inventory minus audited community reductions; the mark may be shown only if net <= 0 and the basis is disclosed.")


def run(write=True):
    t0 = time.time(); P = load_params(); nodes = load_nodes()
    sites = pd.read_csv(HERE / "dga_wind_sites.csv"); y0, y1 = P["years"]
    A = dga_annual(P, nodes); S = stratos_cases(P)
    P["_facility_mw_avg"] = A["facility_mw"] * P["dga.facility_load_factor"]
    matched = {f"Stratos-type gas serving DGA's {A['electricity_total_twh']:.2f} TWh | {k}":
               gas_ledger(P, A["electricity_total_twh"], eff, leak)
               for k, eff, leak in (("CCGT 57%, 1% CH4", P["stratos.ccgt_hhv_efficiency"], P["stratos.ch4_leak_fraction"]),
                                    ("CCGT 57%, 2.3% CH4", P["stratos.ccgt_hhv_efficiency"], P["stratos.ch4_leak_fraction_high"]),
                                    ("recip 44%, 1% CH4", P["stratos.recip_engine_hhv_efficiency"], P["stratos.ch4_leak_fraction"]))}
    res = dict(version=VERSION, status={}, parameters_file="dga_parameters.json", dga_annual=A, stratos=S,
               matched_gas=matched, river_mw_per_1000_m3s=river_table(P))
    wx, missing = load_weather(nodes, sites, y0, y1)
    if wx is None:
        res["status"]["hourly"] = "PENDING_DATA"; res["status"]["missing"] = missing[:30]
        port = screening_portfolio(P, A)["central"]; res["dga_portfolio_screening"] = screening_portfolio(P, A)
        res["status"]["portfolio_basis"] = "pre-dispatch annual screening (replace with hourly run)"
        renew_gw = port["wind_gw"] + port["pv_gw"]
    else:
        yrs = pd.DatetimeIndex(wx["time"]).year.to_numpy()
        weights = sites.set_index("wind_site").max_gw / sites.max_gw.sum()
        fleet = lambda b: sum(wind_cf_from_era5(wx["wind"][s], losses=P["dga.wind_losses"], beta=b) * weights[s] for s in sites.wind_site)
        def calibrate(target):
            lo, hi = 0.8, 3.0
            for _ in range(40):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if fleet(mid).mean() < target else (lo, mid)
            return (lo + hi) / 2
        raw_cf = float(fleet(1.0).mean()); beta = calibrate(P["dga.wind_target_cf"]); beta_lo = calibrate(P["dga.wind_target_cf_low"])
        wcf = fleet(beta); wcf_lo = fleet(beta_lo)
        res["wind_calibration"] = dict(raw_era5_fleet_cf=raw_cf, target_cf=P["dga.wind_target_cf"], speed_scale=beta,
                                       low_target_cf=P["dga.wind_target_cf_low"], low_speed_scale=beta_lo,
                                       site_raw_cf={s: float(wind_cf_from_era5(wx["wind"][s], losses=P["dga.wind_losses"]).mean()) for s in sites.wind_site},
                                       site_mean_v100_ms={s: float(wx["wind"][s]["wind_speed_100m"].mean()) for s in sites.wind_site})
        east = nodes.region.isin(["Yakima Basin", "Tri-Cities"]).to_numpy()
        pw = np.where(east, 0.70 / nodes.facility_mw[east].sum(), 0.30 / nodes.facility_mw[~east].sum()) * nodes.facility_mw
        pcf = sum(pv_cf_from_era5(wx["nodes"][c], P["dga.pv_dc_ac_derate"], P["dga.pv_temp_coeff_per_c"]) * w for c, w in zip(nodes.community, pw))
        river, rnote, rdiag = load_river(P, nodes, wx, A); res["status"]["river"] = rnote; res["river_reaches"] = rdiag
        TH = th.size_heat_network(P, A, nodes, wx); REJ = th.rejection(P, TH, river, nodes)
        order = tuple(P["rejection.central_order"])
        REJ16 = th.rejection_v16(P, TH, river, nodes, order)
        REJ_SC = {}
        for lab, od, over in (("dry coolers only (v1.5)", ("drycooler",), 1.0), ("empty dryers -> dry coolers", ("dryers", "drycooler"), 1.0),
                              ("empty dryers -> in-river HX -> dry coolers (central)", ("dryers", "river", "drycooler"), 1.0),
                              ("in-river HX -> empty dryers -> dry coolers", ("river", "dryers", "drycooler"), 1.0),
                              ("dryers oversized x5 -> in-river HX -> dry coolers", ("dryers", "river", "drycooler"), 5.0)):
            P5 = dict(P); P5["rejection.dryer_oversize"] = over
            x = th.rejection_v16(P5, TH, river, nodes, od); x.pop("by_node"); REJ_SC[lab] = x
        T = len(yrs); flat = lambda twh: np.full(T, twh * 1e6 / HRS)
        mg = TH["market_greenhouse_t"] / max(P["thermal.market_greenhouse_cap_t"] * P["thermal.cap_multiplier"], 1e-9)
        ms = TH["market_seafood_t"] / max(P["thermal.market_seafood_cap_t"] * P["thermal.cap_multiplier"], 1e-9)
        swf = TH["seaweed_t_dw"] / max(TH["seaweed"]["t_dw_cap"], 1e-9)
        E_ = A["electricity_twh"]
        el = (E_["data-centre facilities"] + E_["RAS seafood (free)"] + E_["RAS seafood (market)"] * ms + E_["greenhouse lighting (free produce)"]
              + E_["greenhouse lighting (market produce)"] * mg + E_["Asparagopsis pumping/aeration"] * swf + E_["Low Carbon Cannabis greenhouses"])
        dump_h = np.repeat(TH["dump_daily_mwh"] / 24.0, 24)[:T]
        if len(dump_h) < T: dump_h = np.pad(dump_h, (0, T - len(dump_h)), mode="edge")
        fans = dump_h * (REJ16["fan_twh"] / max(REJ16["dryers_twh"] + REJ16["river_twh"] + REJ16["drycooler_twh"], 1e-9))
        hour_local = (pd.DatetimeIndex(wx["time"]).hour.to_numpy() - 8) % 24
        ev = np.where((hour_local >= 10) & (hour_local < 16), 1.0, 0.25); ev = ev / ev.mean() * E_["free EV charging"] * 1e6 / HRS
        load = flat(el) + fans + ev
        H = dict(hp_elec_mw=np.zeros(T), fan_twh_per_yr=float(fans.sum() / 1e6 / (T / HRS)))
        bio_mwh_e = A["biogas_twh_th"] * 1e6 * P["dga.engine_efficiency"]
        best, tried = size_portfolio(P, load, wcf, pcf, yrs, bio_mwh_e)
        _, (w, s, b), port, d = best
        res["dga_dispatch"] = port; res["status"]["hourly"] = f"RUN {y0}-{y1}, {T} h"
        res["status"]["portfolio_basis"] = ("least-cost grid search: zero unserved firm energy, <=15% imports, and paused compute <= "
                                            f"{100*P['dga.flex_max_annual_share']:.0f}% of facility energy in every year")
        res["dga_no_flex"] = {k: v for k, v in summarise_dispatch(P, dispatch(P, load, wcf, pcf, w, s, b, yrs, bio_mwh_e, flex_mw=0.0), yrs, w, s, b).items() if k != "carbon_mt"}
        res["heat_network"] = {k: v for k, v in TH.items() if k not in ("days", "dump_daily_mwh", "dump_by_node", "nodes")}
        res["heat_rejection"] = REJ
        res["heat_rejection_v16"] = {k: v for k, v in REJ16.items() if k != "by_node"}; res["heat_rejection_scenarios"] = REJ_SC
        res["heat_cascade_hourly"] = dict(service_fraction={k: 1.0 for k in TH["delivered_twh"]}, river_twh_per_yr=REJ["river_capable_twh"],
                                          air_twh_per_yr=TH["dumped_twh"], river_share_of_residual=0.0, pump_twh_per_yr=0.0,
                                          fan_twh_per_yr=H["fan_twh_per_yr"], loop_flow_mean_m3s=0.0, loop_flow_p99_m3s=0.0, loop_flow_max_m3s=0.0)
        # equal service: the gas comparator is charged exactly the electricity DGA dispatches
        served = port["load_twh"]; matched = gas_matched(P, served); res["matched_gas"] = matched
        res["service_basis"] = dict(dispatched_twh=served, planning_upper_bound_twh=A["electricity_total_twh"],
                                    note="Planning value assumed all residual heat to dry coolers; the hourly dispatch is used for every comparison.")
        # lower-wind case re-optimised rather than only re-run
        best_lo, tried_lo = size_portfolio(P, load, wcf_lo, pcf, yrs, bio_mwh_e)
        (okflag, _), (wl, sl, bl), port_lo, _ = best_lo
        res["dga_low_wind_reoptimised"] = dict(feasible=(okflag == 0), wind_gw=wl, pv_gw=sl, battery_gwh=bl,
                                               **{k: port_lo[k] for k in ("unserved_twh_total", "import_share", "carbon_total_mt", "kg_co2e_per_mwh",
                                                                           "hvo_ml", "flex_share_worst_year", "export_twh", "curtail_twh")},
                                               feasible_portfolios=int(tried_lo.ok.sum()), annual_cost_usd=float(tried_lo.query("ok").annual_cost_usd.min()) if tried_lo.ok.any() else None,
                                               central_annual_cost_usd=float(tried.query("ok").annual_cost_usd.min()) if tried.ok.any() else None)
        res["architecture_decomposition"] = architecture_decomposition(P, A, port, 0.0, TH["delivered_total_twh"])
        res["headline_reconciliation"] = reconcile_headline(P, port, served)
        res["fuel_evidence"] = fuel_evidence(P, d, port, len(np.unique(yrs)))
        wcf_by_site = {s_: wind_cf_from_era5(wx["wind"][s_], losses=P["dga.wind_losses"], beta=beta) for s_ in sites.wind_site}
        pcf_by_node = {c: pv_cf_from_era5(wx["nodes"][c], P["dga.pv_dc_ac_derate"], P["dga.pv_temp_coeff_per_c"]) for c in nodes.community}
        res["deliverability_screen"] = deliverability_screen(P, nodes, sites, wx, d, wcf_by_site, weights, w, s, pcf_by_node, pw)
        res["bpa_validation"] = bpa_validation(wcf, wx["time"])
        res["wind_profiles"] = alternative_wind_profiles(P, wx, sites, weights, beta, load, pcf, yrs, bio_mwh_e, (w, s, b))
        sens = {}
        for lab, mod in (("wind calibrated to 28% CF", dict(wl=True)), ("imports halved", dict(imp=0.5)), ("fuel caps halved", dict(fuel=0.5))):
            P2 = dict(P)
            if "imp" in mod: P2["dga.grid_import_cap_mw"] *= mod["imp"]
            if "fuel" in mod: P2["dga.hvo_ml_per_year_cap"] *= mod["fuel"]; P2["dga.b100_ml_per_year_cap"] *= mod["fuel"]
            dd = dispatch(P2, load, wcf_lo if mod.get("wl") else wcf, pcf, w, s, b, yrs, bio_mwh_e)
            sens[lab] = summarise_dispatch(P2, dd, yrs, w, s, b)
        P3 = dict(P); P3["thermal.cap_multiplier"] = 2.0
        A3 = dga_annual(P3, nodes); TH3 = th.size_heat_network(P3, A3, nodes, wx)
        res["heat_sensitivity"] = {"market caps x2": dict(delivered_twh=TH3["delivered_total_twh"], utilisation_of_recoverable=TH3["utilisation_of_recoverable"],
                                                           ptes_twh=TH3["ptes_twh"], binding=TH3["binding"], seaweed_t_dw=TH3["seaweed_t_dw"],
                                                           community_reduction_mt=community_carbon(P3, A3, TH3, port, cannabis(P3, port["kg_co2e_per_mwh"] / 1000))["total_mt"])}
        res["dga_dispatch_sensitivity"] = {k: {kk: v[kk] for kk in ("unserved_twh_total", "unserved_gwh_worst_year", "max_unserved_mw", "import_share", "carbon_total_mt", "flex_share_worst_year", "flex_hours_per_year")} for k, v in sens.items()}
        renew_gw = w + s
        if write:
            tried.to_csv(HERE / "dga_portfolio_search.csv", index=False)
            TH["nodes"].to_csv(HERE / "dga_node_heat_use.csv", index=False)
            REJ16["by_node"].to_csv(HERE / "dga_node_rejection.csv", index=False)
            pd.DataFrame({k: v for k, v in d.items()}, index=pd.DatetimeIndex(wx["time"])).astype("float32").to_csv(
                HERE / "dga_hourly_dispatch_central.csv.gz", compression="gzip")
    grid_factor = port["kg_co2e_per_mwh"] / 1000
    C = cannabis(P, grid_factor); W = workforce(P, A, renew_gw); R = recovery(P, W, A)
    SH = shelter(P, R)
    served = res.get("service_basis", {}).get("dispatched_twh", A["electricity_total_twh"])
    THr = locals().get("TH")
    E = economics(P, A, R, W, C, port, SH, served_twh=served, nodes=nodes, TH=THr)
    res.update(cannabis=C, workforce=W, recovery=R, shelter=SH, economics=E)
    if THr is not None:
        CC = community_carbon(P, A, THr, port, C); res["community_carbon"] = CC
        res["it_water"] = it_water(P, A, port, REJ, S, served, REJ16)
        res["net_claim"] = net_claim(P, A, port, CC, S)
    # headline comparison at equal electric service
    matched = res["matched_gas"]; g = matched[next(iter(matched))]
    res["headline"] = dict(dga_service_twh=served, dga_carbon_mt=port["carbon_total_mt"],
                           dga_kg_per_mwh=port["kg_co2e_per_mwh"], stratos_type_gas_same_service_mt=g["total_mt_co2e"],
                           ratio_dga_to_gas=port["carbon_total_mt"] / g["total_mt_co2e"],
                           ev_tailpipe_avoided_mt=A["ev_tailpipe_co2_avoided_mt"],
                           basis=res["status"]["portfolio_basis"])
    res["runtime_s"] = round(time.time() - t0, 1)
    if write:
        (HERE / "dga_results.json").write_text(json.dumps(res, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
        (HERE / "dga_results_summary.md").write_text(summary_md(res))
    return res


def summary_md(r):
    A, h, S = r["dga_annual"], r["headline"], r["stratos"]["cases"]
    k75 = "7.5 GW generation (application) | CCGT 57% HHV | 1% CH4"; k9 = "9 GW full build (reported) | CCGT 57% HHV | 1% CH4"
    L = [f"# {r['version']} results summary", "", f"Hourly status: **{r['status']['hourly']}**  |  portfolio basis: {h['basis']}", "",
         f"- DGA network: {A['population']:,.0f} residents, {A['facility_mw']:,.2f} MW facility, {A['facility_twh']:.2f} TWh/yr facility, {A['electricity_total_twh']:.2f} TWh/yr total service",
         f"- DGA carbon: {h['dga_carbon_mt']:.3f} Mt CO2e/yr ({h['dga_kg_per_mwh']:.0f} kg/MWh)",
         f"- Stratos-type gas at the same service: {h['stratos_type_gas_same_service_mt']:.2f} Mt CO2e/yr (ratio DGA/gas {h['ratio_dga_to_gas']:.3f})",
         f"- Stratos 7.5 GW absolute: {S[k75]['total_mt_co2e']:.2f} Mt CO2e/yr; 9 GW: {S[k9]['total_mt_co2e']:.2f} Mt; gas {S[k9]['gas_bcf_per_day']:.2f} bcf/d",
         f"- Heat: recoverable {A['recoverable_liquid_heat_twh']:.2f} TWh, cascade {A['heat_total_twh_th']:.2f} TWh delivered, residual {A['residual_heat_for_river_or_air_twh']:.2f} TWh",
         f"- Food: {A['produce_t']:,.0f} t produce + {A['seafood_t']:,.0f} t seafood free per year",
         f"- Jobs: {r['workforce']['total_fte']:,.0f} FTE; Free From Fentanyl participants {r['recovery']['participants']:,.0f}; recovery beds {r['recovery']['beds']:,} in {r['recovery']['houses']} houses; programme ${r['recovery']['total_usd']/1e6:,.1f}M/yr",
         f"- Animal shelter + adoption center: ${r['shelter']['total_usd']/1e6:,.2f}M/yr; {r['shelter']['volunteer_hours_per_year']:,.0f} volunteer h/yr",
         f"- Low Carbon Cannabis: {r['cannabis']['dga_kgco2e_per_kg']:.0f} kg CO2e/kg vs 2,283-5,184 indoor U.S.",
         f"- Economics (screening): revenue ${r['economics']['revenue_total']/1e9:.2f}B, cost incl. free services ${r['economics']['cost_total']/1e9:.2f}B, margin ${r['economics']['margin_after_free_services']/1e9:.2f}B/yr"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    r = run()
    print(summary_md(r))
