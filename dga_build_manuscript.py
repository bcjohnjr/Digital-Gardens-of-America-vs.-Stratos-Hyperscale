#!/usr/bin/env python3
"""dga_build_manuscript.py -- fills the manuscript and supplement templates from dga_results.json and builds
DOCX (pandoc) and PDF (LibreOffice).  Re-run after the hourly model so every number updates together.
   python3 dga_build_manuscript.py
"""
import json, os, re, subprocess, sys
import pandas as pd
from pathlib import Path

HERE = Path(os.environ.get("DGA_DIR", Path(__file__).resolve().parent))
R = json.loads((HERE / "dga_results.json").read_text())
PAR = json.loads((HERE / "dga_parameters.json").read_text())
VERSION = R["version"]


def f(x, d=2):
    return f"{x:,.{d}f}"


def tokens():
    A, S, M, H = R["dga_annual"], R["stratos"]["cases"], R["matched_gas"], R["headline"]
    E, W, RC, SH, C = R["economics"], R["workforce"], R["recovery"], R["shelter"], R["cannabis"]
    k = lambda gw, t, c: S[f"{gw} | {t} | {c}"]
    g75, g9 = "7.5 GW generation (application)", "9 GW full build (reported)"
    m = list(M.values())
    pending = R["status"]["hourly"] == "PENDING_DATA"
    if pending:
        scr = R["dga_portfolio_screening"]
        dga_rng = f"{f(scr['low']['carbon_total_mt'])}–{f(scr['high']['carbon_total_mt'])}"
        kg_rng = f"{f(scr['low']['kg_co2e_per_mwh'],0)}–{f(scr['high']['kg_co2e_per_mwh'],0)}"
        port = scr["central"]
        basis = ("an annual energy-balance screen (imports 5–15%, renewable fuel 1–5% of supply); the 2010–2025 hourly "
                 "dispatch is coded and tested but awaits the ERA5/USGS download")
    else:
        d = R["dga_dispatch"]; port = d
        dga_rng = f"hourly dispatch, {d['years']} weather years"; kg_rng = "hourly"
        H = dict(H)
        basis = f"a {d['years']}-year hourly dispatch (2010–2025) with zero unserved energy and ≤15% imports"
    st75 = k(g75, "CCGT 57% HHV", "1% CH4")
    X = {}
    if not pending:
        d = R["dga_dispatch"]; wc = R["wind_calibration"]; hc = R["heat_cascade_hourly"]; rr = R["river_reaches"]; sv = R["dga_dispatch_sensitivity"]
        import pandas as pd
        rj = R["heat_rejection"]; rshare = rj["river_capable_twh"] / max(rj["dump_twh"], 1e-9)
        hd = pd.read_csv(HERE / "dga_hourly_dispatch_central.csv.gz", index_col=0, parse_dates=True)
        stress = (hd["hvo"] + hd["imp"] + hd["b100"]).rolling(24 * 14).sum(); se = stress.idxmax()
        X = dict(WIND_RAW=f(100 * wc["raw_era5_fleet_cf"], 1), WIND_BETA=f(wc["speed_scale"], 2), WIND_BETA_LO=f(wc["low_speed_scale"], 2),
                 PV_CF=f(100 * d["pv_cf"], 1), IMP_SH=f(100 * d["import_share"], 1), IMP_TWH=f(d["import_twh"]),
                 HVO_ML=f(d["hvo_ml"], 0), B100_ML=f(d["b100_ml"], 0), HVO_MGAL=f(d["hvo_ml"] / 3.785, 0), FUEL_TWH=f(d["hvo_twh_e"] + d["b100_twh_e"] + d["biogas_twh_e"]),
                 EXPORT=f(d["export_twh"]), CURTAIL=f(d["curtail_twh"]), CURTAIL_PCT=f(100 * d["curtail_twh"] / (d["wind_twh"] + d["pv_twh"]), 0),
                 HOURS=f(d["years"] * 8760, 0),
                 S28_UNS=f(sv["wind calibrated to 28% CF"]["unserved_twh_total"] * 1000, 1), S28_FLEX=f(100 * sv["wind calibrated to 28% CF"]["flex_share_worst_year"], 1),
                 SIMP_UNS=f(sv["imports halved"]["unserved_twh_total"] * 1000, 0), SFUEL_UNS=f(sv["fuel caps halved"]["unserved_twh_total"] * 1000, 0),
                 RIVER_TWH=f(hc["river_twh_per_yr"]), AIR_TWH=f(hc["air_twh_per_yr"]), RIVER_PCT=f(100 * hc["river_share_of_residual"], 0),
                 COL_DAYS=f(rr["Columbia below Bonneville"]["days_at_or_above_criterion_per_year"], 0), TRI_DAYS=f(rr["Columbia Tri-Cities"]["days_at_or_above_criterion_per_year"], 0),
                 LYAK_DAYS=f(rr["Yakima lower"]["days_at_or_above_criterion_per_year"], 0),
                 COL_FLOW=f(rr["Columbia Gorge (above Bonneville)"]["mean_flow_m3s"], 0), YAK_FLOW=f(rr["Yakima upper"]["mean_flow_m3s"], 0),
                 COL_PCT=f(100 * rshare, 0), TRI_PCT=f(100 * rshare, 0), YAK_PCT=f(100 * rshare, 0), YAK_AIR=f(rj["dump_twh"] - rj["river_capable_twh"], 2),
                 STRESS_END=f"{se:%d %B %Y}", EN_RATIO=f(E["dga_energy_usd_per_mwh"] / E["gas_energy_usd_per_mwh"], 1))
    else:
        X = {k: "[pending]" for k in ("WIND_RAW WIND_BETA WIND_BETA_LO PV_CF IMP_SH IMP_TWH HVO_ML B100_ML HVO_MGAL FUEL_TWH EXPORT CURTAIL CURTAIL_PCT HOURS "
                                       "S28_UNS S28_FLEX SIMP_UNS SFUEL_UNS RIVER_TWH AIR_TWH RIVER_PCT COL_DAYS TRI_DAYS LYAK_DAYS COL_FLOW YAK_FLOW COL_PCT TRI_PCT YAK_PCT YAK_AIR STRESS_END EN_RATIO").split()}
    T = dict(
        VERSION=VERSION, STATUS=R["status"]["hourly"], BASIS=basis,
        POP=f(A["population"], 0), MW=f(A["facility_mw"], 0), FAC_TWH=f(A["facility_twh"]), SVC_TWH=f(H["dga_service_twh"]), PLAN_TWH=f(A["electricity_total_twh"]),
        IT_GW=f(A["facility_mw"] * PAR["dga"]["it_share_of_facility"]["v"] / 1000), DEFICIT=f(E["deficit_usd"] / 1e9),
        IT_TWH=f(A["it_twh"]),
        DGA_MT=f(H["dga_carbon_mt"]), DGA_RNG=dga_rng, DGA_KG=f(H["dga_kg_per_mwh"], 0), DGA_KG_RNG=kg_rng,
        GAS_SAME=f(m[0]["total_mt_co2e"]), GAS_SAME_HI=f(m[1]["total_mt_co2e"]), GAS_SAME_RECIP=f(m[2]["total_mt_co2e"]),
        RATIO=f(100 * H["ratio_dga_to_gas"], 0), GAS_KG=f(m[0]["kg_co2e_per_mwh"], 0),
        S75=f(st75["total_mt_co2e"]), S75_CO2=f(st75["co2_mt"]), S75_BCF=f(st75["gas_bcf_per_day"]),
        S75_HEAT=f(st75["nonelectric_heat_twh"], 1), S75_TWH=f(st75["electric_twh"], 1),
        S75_AIR=f(st75["nonelectric_heat_twh"] + st75["electric_twh"], 1),
        S75_AIR_GW=f((st75["nonelectric_heat_twh"] + st75["electric_twh"]) / 8.76, 1),
        S75_HI=f(k(g75, "reciprocating 44% HHV", "2.3% CH4")["total_mt_co2e"]),
        S9=f(k(g9, "CCGT 57% HHV", "1% CH4")["total_mt_co2e"]), S9_BCF=f(k(g9, "CCGT 57% HHV", "1% CH4")["gas_bcf_per_day"]),
        S9_HI=f(k(g9, "reciprocating 44% HHV", "2.3% CH4")["total_mt_co2e"]), S9_BCF_HI=f(k(g9, "reciprocating 44% HHV", "2.3% CH4")["gas_bcf_per_day"]),
        S_KG_LO=f(st75["kg_co2e_per_mwh"], 0), S_KG_HI=f(k(g75, "reciprocating 44% HHV", "2.3% CH4")["kg_co2e_per_mwh"], 0),
        REC_HEAT=f(A["recoverable_liquid_heat_twh"]), CASCADE=f(A["heat_total_twh_th"]), CASCADE_PCT=f(100 * A["heat_total_twh_th"] / A["recoverable_liquid_heat_twh"], 0),
        RESID=f(A["residual_heat_for_river_or_air_twh"]), RESID_GW=f(A["residual_heat_for_river_or_air_twh"] / 8.76),
        HP="0.00", FAN=f(A["electricity_twh"]["dry-cooler fans (planning: all residual to air)"]),
        H_GH=f(A["heat_demand_twh_th"]["greenhouses (free produce)"]), H_CN=f(A["heat_demand_twh_th"]["greenhouses (Low Carbon Cannabis)"], 3),
        H_RAS=f(A["heat_demand_twh_th"]["seafood RAS (free)"]), H_MED=f(A["heat_demand_twh_th"]["membrane distillation"]),
        H_DRY=f(A["heat_demand_twh_th"]["farm drying (discounted)"]), H_DHW=f(A["heat_demand_twh_th"]["free household hot water"]),
        PRODUCE=f(A["produce_t"], 0), SEAFOOD=f(A["seafood_t"], 0), GH_HA=f(A["food_greenhouse_m2"] / 1e4, 0),
        DIST=f(A["distilled_m3_per_year"] / 1e6), SHARED_EV=f(A["shared_evs"], 0), RES_EV=f(A["resident_evs_on_free_charging"], 0),
        EV_TWH=f(A["electricity_twh"]["free EV charging"]), EV_MI=f(A["ev_miles"] / 1e6, 0), EV_CO2=f(A["ev_tailpipe_co2_avoided_mt"]),
        BIOGAS=f(A["biogas_twh_th"] * 1000, 0), FUEL_MGAL=f(A["subsidised_fuel_mgal"], 0),
        WIND_GW=f(port["wind_gw"], 1), PV_GW=f(port["pv_gw"], 1), BATT=f(port["battery_gwh"], 1),
        FTE=f(W["total_fte"], 0), FTE_GW=f(W["fte_per_gw_facility"], 0), S_JOBS=f(R["stratos"]["operating_jobs"], 0),
        S_JOBS_GW=f(R["stratos"]["jobs_per_gw_generation"], 0),
        FTE_DC=f(W["fte"]["data-centre operations"], 0), FTE_FOOD=f(W["fte"]["food: greenhouses, RAS, processing"], 0),
        PART=f(RC["participants"], 0), NEWPART=f(RC["new_participants_per_year"], 0), COACH=f(RC["coaches"], 0),
        BEDS=f(RC["beds"], 0), BEDS_P=f(RC["beds_for_participants"], 0), BEDS_C=f(RC["beds_for_community"], 0), HOUSES=f(RC["houses"], 0),
        REC_USD=f(RC["total_usd"] / 1e6, 1), HOUSE_USD=f(RC["cost_usd"]["supervised recovery housing (free to residents)"] / 1e6, 1),
        HOUSE_LO=f(RC["housing_usd_low"] / 1e6, 1), HOUSE_HI=f(RC["housing_usd_high"] / 1e6, 1),
        SH_USD=f(SH["total_usd"] / 1e6, 2), SH_CAPEX=f(SH["capex_usd"] / 1e6, 1), SH_ANIMALS=f(SH["animals_per_year"], 0),
        SH_VOL=f(SH["volunteers"], 0), SH_HRS=f(SH["volunteer_hours_per_year"], 0), SH_FTE=f(SH["volunteer_fte_equivalent"], 0),
        CN_T=f(C["flower_t_per_year"], 0), CN_KG=f(C["dga_kgco2e_per_kg"], 0), CN_RED=f(100 * C["reduction_vs_indoor_low"], 1),
        CN_AV_LO=f(C["avoided_mt_if_displacing_indoor_low"]), CN_AV_HI=f(C["avoided_mt_if_displacing_indoor_high"]),
        REV=f(E["revenue_total"] / 1e9), COST=f(E["cost_total"] / 1e9), MARGIN=f(E["margin_after_free_services"] / 1e9),
        SERV=f(E["free_services_cost_usd"] / 1e9), INKIND=f(E["inkind_total"] / 1e9),
        DGA_EN=f(E["dga_energy_usd_per_mwh"], 0), GAS_EN=f(E["gas_energy_usd_per_mwh"], 0),
        ABATE=f((E["dga_energy_cost_usd"] - E["gas_energy_cost_usd"]) / ((H["stratos_type_gas_same_service_mt"] - H["dga_carbon_mt"]) * 1e6), 0),
        BREAKEVEN=f(E["breakeven_colo_usd_per_kw_month"], 0), REV_HI=f(E["revenue_at_high_colo"] / 1e9),
        CAPEX_DC=f(E["capex_usd"]["data_centre"] / 1e9, 1), CAPEX_EN=f(E["capex_usd"]["energy"] / 1e9, 1),
        RIV4=f(R["river_mw_per_1000_m3s"][0]["mw_th_per_1000_m3s"], 0), RIV12=f(R["river_mw_per_1000_m3s"][2]["mw_th_per_1000_m3s"], 0),
        RIV18=f(R["river_mw_per_1000_m3s"][4]["mw_th_per_1000_m3s"], 0), RIV20=f(R["river_mw_per_1000_m3s"][7]["mw_th_per_1000_m3s"], 0),
        RIV_Q20=f(A["residual_heat_for_river_or_air_twh"] / 8.76 * 1000 / R["river_mw_per_1000_m3s"][7]["mw_th_per_1000_m3s"] * 1000, 0),
    )
    if not pending:
        D = R["architecture_decomposition"]; LW = R["dga_low_wind_reoptimised"]; hc = R["heat_cascade_hourly"]; rr = R["river_reaches"]
        X.update(DEC_CG=f(D["cells_mt"]["central + gas power"]), DEC_DG=f(D["cells_mt"]["distributed + gas power"]),
                 DEC_CR=f(D["cells_mt"]["central + renewable power"]), DEC_DR=f(D["cells_mt"]["distributed + renewable power"]),
                 DEC_FUEL=f(D["fuel_effect_mt"]), DEC_ARCH_G=f(D["architecture_effect_gas_mt"]), DEC_ARCH_R=f(D["architecture_effect_ren_mt"]),
                 DEC_BOILER=f(D["boiler_mt"]),
                 LOW_W=f(LW["wind_gw"], 0), LOW_PV=f(LW["pv_gw"], 0), LOW_B=f(LW["battery_gwh"], 0), LOW_CO2=f(LW["carbon_total_mt"]),
                 LOW_IMP=f(100 * LW["import_share"], 1), LOW_DCOST=f((LW["annual_cost_usd"] - LW["central_annual_cost_usd"]) / 1e6, 0),
                 LOW_HVO=f(LW["hvo_ml"], 0),
                 PUMP=f(hc["pump_twh_per_yr"]), FANS=f(hc["fan_twh_per_yr"]), LOOP_Q=f(hc["loop_flow_mean_m3s"], 0), LOOP_Q99=f(hc["loop_flow_p99_m3s"], 0),
                 TEMP_METRIC=rr["Columbia below Bonneville"]["temp_metric"],
                 OBS_COL=f(100 * rr["Columbia Gorge (above Bonneville)"]["temp_observed_share"], 0), OBS_TRI=f(100 * rr["Columbia Tri-Cities"]["temp_observed_share"], 0),
                 OBS_YAK=f(100 * rr["Yakima upper"]["temp_observed_share"], 0),
                 YAK_DAYS=f(rr["Yakima lower"]["days_at_or_above_criterion_per_year"], 0),
                 SCALED=f(sum(v["days_closed_by_upstream_dga_per_year"] for v in rr.values()), 1),
                 UPMAX=f(max(v["max_upstream_dga_warming_c"] for v in rr.values() if v["system"] == "Columbia"), 2),
                 YUPMAX=f(rr["Yakima lower"]["max_upstream_dga_warming_c"], 2),
                 DEC_CHP_R=f(D["cells_mt"]["central + renewable power, heat pumps"]), DEC_CHP_G=f(D["cells_mt"]["central + gas power, heat pumps"]),
                 DEC_HP_R=f(D["architecture_effect_vs_hp_ren_mt"], 2), DEC_HP_G=f(D["architecture_effect_vs_hp_gas_mt"], 2),
                 DEC_HP_LO=f(min(D["architecture_effect_vs_hp_ren_by_cop"].values()), 2), DEC_HP_HI=f(max(D["architecture_effect_vs_hp_ren_by_cop"].values()), 2),
                 GAP=f(R["headline_reconciliation"]["gap_mt"]),
                 EAST_WIND=f(100 * R["deliverability_screen"]["east_wind_share"], 0), WEST_LOAD=f(100 * R["deliverability_screen"]["west_load_share"], 0),
                 TR_MEAN=f(R["deliverability_screen"]["transfer_mean_mw"], 0), TR_P99=f(R["deliverability_screen"]["transfer_p99_mw"], 0),
                 TR_MAX=f(R["deliverability_screen"]["transfer_max_mw"], 0), TR_HRS=f(R["deliverability_screen"]["hours_over_1000_mw"], 0),
                 HVO_US=f(100 * R["fuel_evidence"]["share_us_capacity"], 1), HVO_P5=f(100 * R["fuel_evidence"]["share_padd5_capacity"], 1),
                 HVO_WORST=f(R["fuel_evidence"]["worst_year_ml"], 0), HVO_30=f(R["fuel_evidence"]["worst_30d_ml"], 0),
                 CI_TALLOW=f(R["fuel_evidence"]["dga_carbon_mt_by_hvo_ci"]["tallow"]), CI_CA=f(R["fuel_evidence"]["dga_carbon_mt_by_hvo_ci"]["ca_average"]),
                 CI_SOY=f(R["fuel_evidence"]["dga_carbon_mt_by_hvo_ci"]["soy"]),
                 W24_PORT=(lambda x: f"{x['wind_gw']} GW wind, {x['pv_gw']} GW solar, {x['battery_gwh']} GWh storage")(R["wind_profiles"]["ERA5 scaled to 24% CF"]),
                 W24_DCOST=f((R["wind_profiles"]["ERA5 scaled to 24% CF"]["annual_cost_usd"] - LW["central_annual_cost_usd"]) / 1e9, 2),
                 W24_FIXED=f(R["wind_profiles"]["ERA5 scaled to 24% CF"]["central_portfolio_unserved_gwh"], 0),
                 BPA=R["bpa_validation"].get("status", ""),
                 BPA_R=(f"hourly r = {R['bpa_validation']['r_hourly']:.2f}, monthly r = {R['bpa_validation']['r_monthly']:.2f}" if R["bpa_validation"].get("status") == "ok" else "not yet available"))
    T.update(X)
    if "net_claim" in R:
        NC, WT, CC, HN, RJ = R["net_claim"], R["it_water"], R["community_carbon"], R["heat_network"], R["heat_rejection"]
        HS = R["heat_sensitivity"]["market caps x2"]; it = CC["items_mt"]; sw = HN["seaweed"]
        T.update(IT_DGA=f(NC["dga_it_mt"]), IT_GAS=f(NC["stratos_same_service_it_mt"]), IT_S75=f(NC["stratos_75gw_mt"]),
                 IT_RED=f(100 * (1 - NC["dga_it_mt"] / NC["stratos_same_service_it_mt"]), 0), IT_X75=f(NC["stratos_75gw_mt"] / NC["dga_it_mt"], 0), IT_RED75=f(100 * (1 - NC["dga_it_mt"] / NC["stratos_75gw_mt"]), 0),
                 W_DGA=f(WT["dga_m3"] / 1e3, 0), W_GAS=f(WT["stratos_same_service_claim_m3"] / 1e3, 0), W_S75=f(WT["stratos_75gw_claim_m3"] / 1e3, 0),
                 W_RED=f(100 * WT["reduction_vs_same_service_claim"], 0), W_RED75=f(100 * (1 - WT["dga_m3"] / WT["stratos_75gw_claim_m3"]), 0),
                 W_TOWER=f(WT["stratos_75gw_tower_m3"] / 1e6, 1), W_TOWER_SS=f(WT["stratos_same_service_tower_m3"] / 1e6, 1),
                 W_RIVER=f(WT["dga_river_evap_m3"] / 1e6, 2), W_RIVER_K=f(WT["dga_river_evap_m3"] / 1e3, 0),
                 W_RIVER_PPM=f(WT["dga_river_evap_share_of_columbia_flow"] * 1e6, 0), W_TOT_X=f(WT["dga_total_incl_river_m3"] / WT["stratos_75gw_claim_m3"], 1), W_LMWH=f(WT["dga_l_per_mwh_it"], 1), W_SLMWH=f(WT["stratos_l_per_mwh_claim"], 1),
                 COMM=f(CC["total_mt"]), COMM_LO=f(min(CC["sensitivity_total_mt"].values())), COMM_HI=f(max(CC["sensitivity_total_mt"].values())),
                 COMM_NOSW=f(CC["excluding_seaweed_mt"]), NET=f(NC["dga_net_mt"]).replace("-", "−"), NET_NOSW=f(NC["net_excluding_seaweed_mt"]).replace("-", "−"), NET_ABS=f(abs(NC["dga_net_mt"])), NET_NOSW_ABS=f(abs(NC["net_excluding_seaweed_mt"])),
                 NET_ADV=f(NC["advantage_vs_stratos_75gw_mt"], 1),
                 C_SW=f(it["Asparagopsis cattle supplement (enteric CH4)"]), C_MAN=f(it["manure digesters with leak detection (storage CH4)"]),
                 C_EV=f(it["free EVs + free charging (net of charging emissions)"]), C_HYB=f(it["free hybrids + subsidised renewable fuel"]),
                 C_SPACE=f(it["space heat on the loop (displaces furnaces/electric heat)"]), C_DHW=f(it["free hot water (displaces gas/electric water heaters)"]),
                 C_FOOD=f(it["free + market produce (vs imported / gas greenhouse)"] + it["free + market seafood (vs U.S. supply mix)"]),
                 C_IND=f(it["food-processing preheat (displaces gas boilers)"] + it["pulp-mill preheat (fossil share)"] + it["lumber kilns (fossil share)"] + it["discounted farm drying (displaces propane/gas kilns)"]),
                 C_BIO=f(it["free biogas to residents (displaces fossil gas)"]), C_CN=f(it["Low Carbon Cannabis (vs U.S. indoor, low end)"]),
                 HEAT_DEL=f(HN["delivered_total_twh"], 1), HEAT_REC=f(HN["recoverable_twh"], 1), HEAT_UTIL=f(100 * HN["utilisation_of_recoverable"], 0),
                 HEAT_ALL=f(100 * HN["utilisation_of_all_facility_heat"], 0), HEAT_DUMP=f(HN["dumped_twh"], 1), PTES=f(HN["ptes_twh"] * 1000, 0),
                 HEAT_X2=f(HS["delivered_twh"], 1), HEAT_X2_PCT=f(100 * HS["utilisation_of_recoverable"], 0), PTES_X2=f(HS["ptes_twh"], 2),
                 COMM_X2=f(HS["community_reduction_mt"]), SW_T=f(HN["seaweed_t_dw"], 0), SW_HEAD=f(CC["cattle_head_treated"], 0),
                 SW_HA=f(HN["seaweed_t_dw"] * sw["m2_per_t"] / 1e4, 0), MG_T=f(HN["market_greenhouse_t"], 0), MS_T=f(HN["market_seafood_t"], 0),
                 FAN_DRY=f(RJ["fan_twh_dry_cooler_only"], 2), V14_CASCADE="12", HYB=f(A["population"] * PAR["community_carbon"]["free_hybrid_per_person"]["v"], 0))
    if "heat_rejection_v16" in R:
        RV = R["heat_rejection_v16"]; nb = pd.read_csv(HERE / "dga_node_rejection.csv").set_index("community")
        yak = nb.loc[["Yakima", "Sunnyside", "Prosser"], "river_evap_m3_yr"].sum()
        T.update(REJ_DRY=f(RV["dryers_twh"], 2), REJ_RIV=f(RV["river_twh"], 2), REJ_DC=f(RV["drycooler_twh"], 2),
                 REJ_OCEAN=f(RV["river_heat_to_ocean_twh"], 2), REJ_OCEAN_PCT=f(100 * RV["river_heat_to_ocean_twh"] / max(RV["river_twh"], 1e-9), 0),
                 DRYER_MW=f(RV["dryer_capacity_mw"], 0), DRYER_NEED=f(RV["dryer_capacity_needed_all_mw"], 0), REJ_FAN=f(RV["fan_twh"], 3),
                 HX_MW=f(RV["river_hx_peak_mw"], 0), HX_HA=f(RV["river_hx_area_m2"] / 1e4, 0), YAK_EVAP=f(yak / 1e3, 0),
                 LOWCOL_DISS=f(100 * nb.loc["Vancouver", "dissipated_before_ocean"], 0), TRI_DISS=f(100 * nb.loc["Kennewick", "dissipated_before_ocean"], 0),
                 YAKN_DISS=f(100 * nb.loc["Yakima", "dissipated_before_ocean"], 0))
        SC = R["heat_rejection_scenarios"]; o5 = SC["dryers oversized x5 -> in-river HX -> dry coolers"]
        T.update(OV5_DRY=f(o5["dryers_twh"], 2), OV5_EVAP=f(o5["river_fresh_evap_m3"] / 1e3, 0))
    if (HERE / "dga_network_results.json").exists():
        NR = json.loads((HERE / "dga_network_results.json").read_text()); sm = pd.DataFrame(NR["simulation"])
        g = lambda m, s, n, c: sm[(sm.model.str.startswith(m)) & (sm.sync.str.startswith(s)) & (sm.network == n)][c].iloc[0]
        T.update(FIB_KM=f(NR["total_route_km"], 0), FIB_PRIM=f(NR["primary_route_km"], 0), FIB_MS=f(NR["max_one_way_ms"], 2), GPUS=f(NR["gpus_total"], 0),
                 RING_TB=f(NR["ring_bottleneck_tbps"], 0),
                 TR_SX=f(100 * g("2T", "synchronous", "Spectrum-XGS", "efficiency_vs_single_campus"), 0),
                 TR_SO=f(100 * g("2T", "synchronous", "off-the-shelf Ethernet", "efficiency_vs_single_campus"), 0),
                 TR_405X=f(100 * g("405B", "synchronous", "Spectrum-XGS", "efficiency_vs_single_campus"), 0),
                 TR_405O=f(100 * g("405B", "synchronous", "off-the-shelf Ethernet", "efficiency_vs_single_campus"), 0),
                 TR_DX=f(100 * g("2T", "DiLoCo outer sync every 10", "Spectrum-XGS", "efficiency_vs_single_campus"), 1),
                 TR_DO=f(100 * g("2T", "DiLoCo outer sync every 10", "off-the-shelf Ethernet", "efficiency_vs_single_campus"), 1),
                 TR_DAYS_D=f(g("2T", "DiLoCo outer sync every 10", "Spectrum-XGS", "training_days"), 1),
                 TR_DAYS_SX=f(g("2T", "synchronous", "Spectrum-XGS", "training_days"), 0), TR_DAYS_SO=f(g("2T", "synchronous", "off-the-shelf Ethernet", "training_days"), 0),
                 TR_WORKERS=f(g("2T", "DiLoCo outer sync every 10", "Spectrum-XGS", "diloco_workers"), 0),
                 TR_MICRO=f(g("2T", "synchronous", "Spectrum-XGS", "tokens_per_gpu_step"), 0))
    return T


def training_table():
    p = HERE / "dga_training_sim.csv"
    if not p.exists():
        return "(run dga_network.py)"
    sm = pd.read_csv(p)
    rows = ["| Reference run | Synchronisation | Network | Compute per step, s | Cross-site all-reduce, s | Efficiency vs one campus | Days |", "|---|---|---|---|---|---|---|"]
    for _, r in sm.iterrows():
        rows.append(f"| {r.model} | {r.sync} | {r.network} | {r.step_compute_s:.3f} | {r.allreduce_s:.3f} | {100*r.efficiency_vs_single_campus:.0f}% | {r.training_days:.1f} |")
    return "\n".join(rows)


def rejection_table():
    SC = R.get("heat_rejection_scenarios", {})
    rows = ["| Rejection order | Dryers run empty, TWh | In-river exchangers, TWh | Dry coolers, TWh | Fans/pumps, TWh | River water evaporated before the Pacific, thousand m3 | River heat reaching the Pacific, TWh |", "|---|---|---|---|---|---|---|"]
    for k, v in SC.items():
        rows.append(f"| {k} | {v['dryers_twh']:.2f} | {v['river_twh']:.2f} | {v['drycooler_twh']:.2f} | {v['fan_twh']:.3f} | {v['river_fresh_evap_m3']/1e3:,.0f} | {v['river_heat_to_ocean_twh']:.2f} |")
    return "\n".join(rows)


def heat_table():
    HN = R["heat_network"]
    rows = ["| Heat use (fed directly from the 60 C loop) | Cap, TWh_th/yr | Sized, TWh_th/yr | Delivered, TWh_th/yr | Limit |", "|---|---|---|---|---|"]
    for k in HN["caps_twh"]:
        rows.append(f"| {k} | {HN['caps_twh'][k]:.3f} | {HN['sized_twh'][k]:.3f} | {HN['delivered_twh'][k]:.3f} | {'market/resource cap' if HN['binding'][k]=='cap' else 'heat supply'} |")
    rows.append(f"| **Total delivered** | | | **{HN['delivered_total_twh']:.2f}** | {100*HN['utilisation_of_recoverable']:.0f}% of recoverable |")
    rows.append(f"| Rejected to dry coolers | | | {HN['dumped_twh']:.2f} | |")
    return "\n".join(rows)


def community_table():
    CC = R["community_carbon"]
    rows = ["| Community service | DGA reduction, Mt CO2e/yr | Stratos |", "|---|---|---|"]
    rows += [f"| {k} | {v:.3f} | 0 |" for k, v in sorted(CC["items_mt"].items(), key=lambda kv: -kv[1])]
    rows.append(f"| **Total** | **{CC['total_mt']:.2f}** | **0** |")
    return "\n".join(rows)


def water_table():
    W = R["it_water"]; fac = R["dga_annual"]["facility_twh"]
    return "\n".join(["| Case | (a) Freshwater drawn from supply, m3/yr | (b) River water evaporated in-stream, m3/yr | Withdrawal from rivers |", "|---|---|---|---|",
        f"| DGA (sealed loop, PV cleaning; dryers, in-river exchangers, dry coolers) | {W['dga_supply_freshwater_m3']:,.0f} | {W['dga_river_evap_m3']:,.0f} | none |",
        f"| Stratos-type gas at DGA's IT load, developer claim 2 gal/MWh | {W['stratos_same_service_claim_m3']:,.0f} | 0 | n/a |",
        f"| Stratos 7.5 GW, developer claim | {W['stratos_75gw_claim_m3']:,.0f} | 0 | n/a |",
        f"| Stratos 7.5 GW if NGCC cooling towers (sensitivity) | {W['stratos_75gw_tower_m3']:,.0f} | 0 | n/a |"])


def param_table():
    rows = ["| Section | Parameter | Value | Basis |", "|---|---|---|---|"]
    for sec, d in PAR.items():
        if not isinstance(d, dict):
            continue
        for k, v in d.items():
            if isinstance(v, dict) and "v" in v:
                basis = ("source: " + v["src"]) if "src" in v else ("assumption" + (": " + v["asm"] if v.get("asm") else ""))
                rows.append(f"| {sec} | {k} | {v['v']} | {basis.replace('|', '/')} |")
    return "\n".join(rows)


def network_table():
    import pandas as pd
    c = pd.read_csv(HERE / "dga_communities.csv")
    rows = ["| Community | Region | Population (2020) | Facility MW | Status | Receiving water |", "|---|---|---|---|---|---|"]
    for _, r in c.iterrows():
        rows.append(f"| {r.community} | {r.region} | {r.population_2020:,} | {r.facility_mw:,.2f} | {r.status} | {r.receiving_water} |")
    rows.append(f"| **Network** | 18 communities | **{c.population_2020.sum():,}** | **{c.facility_mw.sum():,.2f}** | Conceptual | |")
    return "\n".join(rows)


def stratos_table():
    rows = ["| Case | Electric TWh/yr | Gas bcf/day | CO2 Mt | CH4 Mt CO2e | Total Mt CO2e | kg/MWh | Non-electric heat TWh |", "|---|---|---|---|---|---|---|---|"]
    for k, v in {**R["stratos"]["cases"], **R["matched_gas"]}.items():
        rows.append(f"| {k} | {v['electric_twh']:.2f} | {v['gas_bcf_per_day']:.2f} | {v['co2_mt']:.2f} | {v['ch4_mt_co2e']:.2f} | {v['total_mt_co2e']:.2f} | {v['kg_co2e_per_mwh']:.0f} | {v['nonelectric_heat_twh']:.1f} |")
    return "\n".join(rows)


def dga_carbon_table():
    if "dga_dispatch" not in R:
        return "(hourly run pending)"
    c = R["dga_dispatch"]["carbon_mt"]
    rows = ["| DGA source (hourly dispatch, mean 2010-2025) | Mt CO2e/yr |", "|---|---|"]
    rows += [f"| {k} | {v:.3f} |" for k, v in sorted(c.items(), key=lambda kv: -kv[1])]
    rows.append(f"| **Total** | **{sum(c.values()):.3f}** |")
    return "\n".join(rows)


def river_table_sm():
    if "river_reaches" not in R:
        return "(hourly run pending)"
    rows = ["| Segment (discharge order) | Criterion / increment | Flow gauge | Temp. gauge | Metric | Temp. observed | Mean flow m3/s | Days/yr at/above criterion | Days/yr closed by upstream DGA | Max upstream DGA warming (C) | Facility MW |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in R["river_reaches"].items():
        rows.append(f"| {k} | {v['criterion_c']:.1f} C; t = {v['increment']} | {v['flow_site']} | {v['temp_site']} | {v['temp_metric']} | {100*v['temp_observed_share']:.0f}% | {v['mean_flow_m3s']:,.0f} | {v['days_at_or_above_criterion_per_year']:.0f} | {v['days_closed_by_upstream_dga_per_year']:.1f} | {v['max_upstream_dga_warming_c']:.2f} | {v['facility_mw']:,.0f} |")
    return "\n".join(rows)


def decomp_table():
    if "architecture_decomposition" not in R:
        return "(hourly run pending)"
    D = R["architecture_decomposition"]; c = D["cells_mt"]
    return "\n".join(["| | Gas power (CCGT) | DGA renewable portfolio |", "|---|---|---|",
                      f"| Central campus, heat services from gas boilers | {c['central + gas power']:.2f} | {c['central + renewable power']:.2f} |",
                      f"| Central campus, heat services from electric heat pumps (COP {D['central_hp_cop']:.0f}) | {c['central + gas power, heat pumps']:.2f} | {c['central + renewable power, heat pumps']:.2f} |",
                      f"| Distributed, heat services directly from the 60 C server loop (no heat pumps) | {c['distributed + gas power']:.2f} | {c['distributed + renewable power']:.2f} |",
                      f"| **Distribution vs central with boilers** | {D['architecture_effect_gas_mt']:.2f} | {D['architecture_effect_ren_mt']:.2f} |",
                      f"| **Distribution vs central with heat pumps** | {D['architecture_effect_vs_hp_gas_mt']:.2f} | {D['architecture_effect_vs_hp_ren_mt']:.3f} (COP 3.5-2.5: {min(D['architecture_effect_vs_hp_ren_by_cop'].values()):.3f}-{max(D['architecture_effect_vs_hp_ren_by_cop'].values()):.3f}) |",
                      f"| **Power source (central, boilers)** | {D['fuel_effect_mt']:.2f} | |"])


def wind_table():
    if "wind_profiles" not in R:
        return "(hourly run pending)"
    rows = ["| Wind profile | Mean CF | Feasible | Wind GW | Solar GW | Storage GWh | Imports | Mt CO2e/yr | Central portfolio unserved (GWh, 16 yr) |", "|---|---|---|---|---|---|---|---|---|"]
    LW = R["dga_low_wind_reoptimised"]
    rows.append(f"| ERA5 scaled to 32% (central) | 0.32 | yes | {R['dga_dispatch']['wind_gw']} | {R['dga_dispatch']['pv_gw']} | {R['dga_dispatch']['battery_gwh']} | {100*R['dga_dispatch']['import_share']:.1f}% | {R['dga_dispatch']['carbon_total_mt']:.2f} | 0 |")
    rows.append(f"| ERA5 scaled to 28% | 0.28 | {'yes' if LW['feasible'] else 'no'} | {LW['wind_gw']} | {LW['pv_gw']} | {LW['battery_gwh']} | {100*LW['import_share']:.1f}% | {LW['carbon_total_mt']:.2f} | {R['dga_dispatch_sensitivity']['wind calibrated to 28% CF']['unserved_twh_total']*1000:.1f} |")
    for k, v in R["wind_profiles"].items():
        if "feasible" not in v:
            rows.append(f"| {k} | WTK {v['wtk_mean_cf']:.2f} vs ERA5 {v['era5_calibrated_mean_cf']:.2f} | hourly r = {v['r_hourly']:.2f} | | | | | | |"); continue
        rows.append(f"| {k} | {v['mean_cf']:.2f} | {'yes' if v['feasible'] else 'no'} | {v['wind_gw']} | {v['pv_gw']} | {v['battery_gwh']} | {100*v['import_share']:.1f}% | {v['carbon_mt']:.2f} | {v['central_portfolio_unserved_gwh']:.0f} |")
    if not any("BPA" in k for k in R["wind_profiles"]):
        rows.append("| BPA observed shape | pending download (`--only v14`) | | | | | | | |")
    if not any("Toolkit" in k for k in R["wind_profiles"]):
        rows.append("| NREL WIND Toolkit (site-level) | pending download (`--only wtk`) | | | | | | | |")
    return "\n".join(rows)


def budget_table():
    E = R["economics"]
    rows = ["| Line | US$ million/yr |", "|---|---|"]
    rows += [f"| Revenue: {k} | {v/1e6:,.1f} |" for k, v in E["revenue_usd"].items()]
    rows += [f"| Cost: {k} | {v/1e6:,.1f} |" for k, v in E["cost_usd"].items()]
    rows += [f"| In-kind value: {k} | {v/1e6:,.1f} |" for k, v in E["inkind_value_usd"].items()]
    rows += [f"| Recovery programme: {k} | {v/1e6:,.2f} |" for k, v in R["recovery"]["cost_usd"].items()]
    rows += [f"| Animal shelter: {k} | {v/1e6:,.3f} |" for k, v in R["shelter"]["cost_usd"].items()]
    return "\n".join(rows)


def renumber_refs(txt):
    """Science style: references numbered in order of first citation; uncited entries dropped."""
    if "## References and Notes" not in txt:
        return txt
    body, rest = txt.split("## References and Notes", 1)
    m = re.search(r"\n\*\*Acknowledgments", rest)
    refblock, tail = (rest[:m.start()], rest[m.start():]) if m else (rest, "")
    refs = {int(n): t for n, t in re.findall(r"^(\d+)\. (.+)$", refblock, flags=re.M)}
    order = []
    def expand(g):
        out = []
        for part in re.split(r",\s*", g):
            if re.fullmatch(r"\d+[–-]\d+", part):
                a, b2 = map(int, re.split(r"[–-]", part)); out += list(range(a, b2 + 1))
            elif part.strip().isdigit():
                out.append(int(part))
        return out
    for g in re.findall(r"\(\*([0-9,–\- ]+)\*\)", body):
        for n in expand(g):
            if n not in order:
                order.append(n)
    new = {old: i + 1 for i, old in enumerate(order)}
    def compress(nums):
        nums = sorted(set(nums)); out = []; i = 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            out.append(f"{nums[i]}–{nums[j]}" if j - i >= 2 else ", ".join(str(x) for x in nums[i:j + 1])); i = j + 1
        return ", ".join(out)
    body = re.sub(r"\(\*([0-9,–\- ]+)\*\)", lambda mm: "(*" + compress([new[n] for n in expand(mm.group(1))]) + "*)", body)
    missing = [n for n in order if n not in refs]
    if missing:
        sys.exit(f"cited but not listed: {missing}")
    reflist = "\n".join(f"{new[o]}. {refs[o]}" for o in order)
    return body + "## References and Notes\n\n" + reflist + "\n" + tail


def fill(src, dst, T):
    txt = (HERE / src).read_text()
    txt = txt.replace("{{PARAM_TABLE}}", param_table()).replace("{{NETWORK_TABLE}}", network_table())
    txt = txt.replace("{{STRATOS_TABLE}}", stratos_table() + "\n\n" + dga_carbon_table())
    txt = txt.replace("{{RIVER_TABLE}}", river_table_sm()).replace("{{DECOMP_TABLE}}", decomp_table()).replace("{{WIND_TABLE}}", wind_table()).replace("{{BUDGET_TABLE}}", budget_table())
    if "net_claim" in R:
        txt = txt.replace("{{TRAINING_TABLE}}", training_table()).replace("{{REJECTION_TABLE}}", rejection_table())
        txt = txt.replace("{{HEAT_TABLE}}", heat_table()).replace("{{COMMUNITY_TABLE}}", community_table()).replace("{{WATER_TABLE}}", water_table())
    missing = sorted(set(re.findall(r"\{\{([A-Z0-9_]+)\}\}", txt)) - set(T))
    if missing:
        sys.exit(f"unknown tokens in {src}: {missing}")
    txt = re.sub(r"\{\{([A-Z0-9_]+)\}\}", lambda m: T[m.group(1)], txt)
    if src == "manuscript_template.md":
        txt = renumber_refs(txt)
    (HERE / dst).write_text(txt)
    return dst


def build(md, stem):
    ref = HERE / "dga_reference.docx"
    cmd = ["pandoc", str(HERE / md), "-o", str(HERE / f"{stem}.docx"), "--resource-path", str(HERE)]
    if ref.exists():
        cmd += ["--reference-doc", str(ref)]
    subprocess.run(cmd, check=True, cwd=HERE)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(HERE), str(HERE / f"{stem}.docx")],
                   check=True, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    T = tokens(); v = VERSION.replace("DGA-STRATOS-", "")
    for src, stem in (("manuscript_template.md", f"DGA_Stratos_{v}_Science_Research_Article"),
                      ("supplement_template.md", f"DGA_Stratos_{v}_Supplementary_Materials"),
                      ("cover_letter_template.md", f"DGA_Stratos_{v}_Cover_Letter")):
        if (HERE / src).exists():
            build(fill(src, f"{stem}.md", T), stem); print("built", stem)
