"""DGA v1.5 heat-use design: sinks sized to maximise delivered heat, no heat pumps.

Every heat service is fed directly from the ~60 C warm-water server loop.  For each of the 18 nodes a daily linear
programme (scipy linprog / HiGHS) chooses the size of each elastic sink (market greenhouses, market seafood,
Asparagopsis raceways + drying) and of a seasonal pit thermal energy store (PTES), subject to documented market and
resource caps, so that delivered heat is maximised while no sink is oversized (each sized sink must receive at least
`thermal.elastic_min_annual_service` of its annual demand).  Must-serve services (free hot water, free food, space heat
for connected buildings, distillation, digesters) are met every day or drawn from a penalised biogas back-up boiler.
Heat not used is rejected through dry coolers (no water) or, in the alternative design, to the river return loop.
"""
import json
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy import sparse

EAST_YAK = ("Yakima", "Sunnyside", "Prosser")
TRI = ("Richland", "Kennewick", "Pasco")
COWLITZ = ("Kelso", "Longview", "Woodland", "Kalama")


def daily_temperature(wx, community):
    s = pd.Series(wx["nodes"][community]["temperature_2m"].to_numpy(float), index=pd.DatetimeIndex(wx["time"]))
    return s.resample("D").mean().dropna()


def _norm(x):
    x = np.asarray(x, float)
    return x / x.mean() if x.mean() > 0 else np.ones_like(x)


def shapes(days, tmean):
    hdd = np.maximum(18.0 - tmean, 0.0); h = _norm(hdd)
    m = days.month.to_numpy()
    farm = _norm(np.select([m == 5, m == 6, m == 7, m == 8, m == 9, m == 10], [0.08, 0.12, 0.14, 0.26, 0.26, 0.14], 0.0) + 1e-9)
    return {
        "free household hot water": _norm(0.85 + 0.15 * h), "space heat (connected buildings)": h,
        "greenhouses (free produce)": _norm(0.25 + 0.75 * h), "greenhouses (market produce)": _norm(0.25 + 0.75 * h),
        "greenhouses (Low Carbon Cannabis)": _norm(0.5 + 0.5 * h),
        "seafood RAS (free)": _norm(0.7 + 0.3 * h), "seafood RAS (market)": _norm(0.7 + 0.3 * h),
        "Asparagopsis raceways + drying": _norm(0.4 + 0.6 * h),
        "farm drying (discounted)": farm, "lumber kilns": np.ones(len(h)), "food-processing preheat": np.ones(len(h)),
        "pulp-mill preheat": _norm(0.85 + 0.15 * h), "manure digesters": _norm(0.8 + 0.2 * h),
        "membrane distillation": np.ones(len(h)),
    }


MUST = ("free household hot water", "space heat (connected buildings)", "greenhouses (free produce)",
        "greenhouses (Low Carbon Cannabis)", "seafood RAS (free)", "manure digesters", "membrane distillation")
ELASTIC_MARKET = ("greenhouses (market produce)", "seafood RAS (market)", "Asparagopsis raceways + drying")
ELASTIC_LOCAL = ("farm drying (discounted)", "lumber kilns", "food-processing preheat", "pulp-mill preheat")


def seaweed_market(P):
    """Dried Asparagopsis the regional confined-cattle market can use (t DW/yr) and its heat per kg."""
    head = (P["thermal.confined_cattle_wa"] + P["thermal.confined_cattle_or_id"]) * P["thermal.seaweed_adoption"]
    kg_head = P["thermal.cattle_dmi_kg_day"] * 365 * P["thermal.seaweed_dose_fraction_of_intake"]
    t_dw = head * kg_head / 1000 * P["thermal.cap_multiplier"]
    prod = P["thermal.seaweed_productivity_g_dw_m2_day"] * 365 / 1000            # kg DW / m2 / yr
    raceway = P["thermal.seaweed_raceway_heat_kwh_m2_yr"] / prod                  # kWh/kg DW
    water = P["thermal.seaweed_moisture_fraction"] / (1 - P["thermal.seaweed_moisture_fraction"])
    dry = water * P["thermal.dryer_kwh_th_per_t_water"] / 1000                    # kWh/kg DW
    return dict(head_treated_cap=head, kg_dw_per_head_yr=kg_head, t_dw_cap=t_dw, kwh_raceway_per_kg=raceway,
                kwh_dry_per_kg=dry, kwh_per_kg=raceway + dry, m2_per_t=1000 / prod)


def caps_twh(P, A):
    """Network-wide annual heat demand (TWh_th) of each sink at its cap."""
    pop, hh = A["population"], A["households"]; loss = 1 + P["thermal.network_loss"]; cm = P["thermal.cap_multiplier"]
    gh = P["thermal.greenhouse_heat_kwh_m2"]
    sw = seaweed_market(P)
    c = {
        "free household hot water": pop * P["thermal.dhw_kwh_th_per_person"] * loss / 1e9,
        "space heat (connected buildings)": hh * P["thermal.space_heat_connection_rate"] * P["thermal.space_heat_mwh_per_household"]
        * (1 + P["thermal.nonresidential_space_heat_ratio"]) * loss / 1e6,
        "greenhouses (free produce)": A["food_greenhouse_m2"] * gh / 1e9,
        "greenhouses (market produce)": P["thermal.market_greenhouse_cap_t"] * cm * 1000 / P["community.greenhouse_yield_kg_m2"] * gh / 1e9,
        "greenhouses (Low Carbon Cannabis)": P["cannabis.greenhouse_m2"] * P["cannabis.heat_kwh_m2_yr"] / 1e9,
        "seafood RAS (free)": A["seafood_t"] * 1000 * P["thermal.ras_heat_kwh_per_kg"] / 1e9,
        "seafood RAS (market)": P["thermal.market_seafood_cap_t"] * cm * 1000 * P["thermal.ras_heat_kwh_per_kg"] / 1e9,
        "Asparagopsis raceways + drying": sw["t_dw_cap"] * 1000 * sw["kwh_per_kg"] / 1e9,
        "farm drying (discounted)": P["thermal.farm_drying_twh"] * cm,
        "lumber kilns": P["thermal.lumber_kiln_twh"] * cm,
        "food-processing preheat": P["thermal.food_processing_twh"] * cm,
        "pulp-mill preheat": P["thermal.pulp_preheat_twh"] * cm,
        "manure digesters": P["thermal.dairy_cows_in_catchment"] * P["thermal.biogas_mwh_ch4_per_cow_yr"] * P["thermal.digester_heat_share_of_biogas"] / 1e6,
        "membrane distillation": pop * P["community.distilled_l_per_person_day"] * 365 / 1000 * P["thermal.membrane_distillation_kwh_m3"] / 1e9,
    }
    return c


def node_share(k, nodes, A):
    """Fraction of a sink's network cap located at each node (by facility MW within the host region)."""
    mw = nodes.set_index("community").facility_mw
    def within(names, w=1.0):
        s = mw[mw.index.isin(names)]; return (s / s.sum() * w).reindex(mw.index).fillna(0.0)
    if k == "farm drying (discounted)":
        return within(EAST_YAK, 0.7) + within(TRI, 0.3)
    if k == "food-processing preheat":
        return within(TRI, 0.6) + within(EAST_YAK, 0.4)
    if k == "lumber kilns":
        return within(COWLITZ)
    if k == "pulp-mill preheat":
        return within(("Longview",), 0.7) + within(("Camas",), 0.3)
    if k == "manure digesters":
        return within(EAST_YAK)
    return mw / mw.sum()       # population-proportional (facility MW is 4.6 kW/resident at every node)


def node_lp(P, supply, dem, kinds, ptes_on=True, weights=None):
    """Daily LP at one node.  supply: (D,) MWh_th/day.  dem: {k: (D,) MWh/day at cap}.  kinds: {k: 'must'|'elastic'}.
    Returns sizes (fraction of cap), served series, store and dump series."""
    D = len(supply); K = list(dem); nk = len(K)
    lam = 1 - (1 - P["thermal.ptes_annual_loss_fraction"]) ** (1 / 365)
    eta = P["thermal.ptes_charge_efficiency"]
    ptes_usd_mwh = P["thermal.ptes_eur_per_m3"] * P["thermal.usd_per_eur"] / P["thermal.ptes_kwh_per_m3"] * 1000
    r = P["economics.discount_rate"]; n = P["thermal.ptes_life_years"]
    ann = ptes_usd_mwh * r * (1 + r) ** n / ((1 + r) ** n - 1)
    kappa = ann / P["economics.heat_value_usd_per_mwh"] * D / 365     # MWh served that one MWh of store must earn over D days
    # variable layout: x_k,t (nk*D) | c_t | u_t | e_t | r_t | b_t (backup) | s_k (nk) | E
    ix = lambda k, t=0: k * D + t
    oc, ou, oe, orr, ob = nk * D, nk * D + D, nk * D + 2 * D, nk * D + 3 * D, nk * D + 4 * D
    os_, oE = nk * D + 5 * D, nk * D + 5 * D + nk
    N = oE + 1
    w = weights or {k: 1.0 for k in K}
    cvec = np.zeros(N)
    for j, k in enumerate(K):
        cvec[ix(j):ix(j) + D] = -w[k]
    cvec[ob:ob + D] = 50.0           # back-up boiler heavily penalised
    cvec[oE] = kappa if ptes_on else 0.0
    cvec[oc:oc + D] = 1e-4           # tiny cost on cycling
    rows, cols, vals, beq = [], [], [], []
    rr = 0
    # balance: sum_k x + c + r - u - b = supply
    t = np.arange(D)
    for j in range(nk):
        rows += list(rr + t); cols += list(ix(j) + t); vals += [1.0] * D
    rows += list(rr + t); cols += list(oc + t); vals += [1.0] * D
    rows += list(rr + t); cols += list(orr + t); vals += [1.0] * D
    rows += list(rr + t); cols += list(ou + t); vals += [-1.0] * D
    rows += list(rr + t); cols += list(ob + t); vals += [-1.0] * D
    beq += list(supply); rr += D
    # store: e_t - (1-lam) e_{t-1} - eta c_t + u_t = 0 (cyclic)
    prev = np.roll(t, 1)
    rows += list(rr + t); cols += list(oe + t); vals += [1.0] * D
    rows += list(rr + t); cols += list(oe + prev); vals += [-(1 - lam)] * D
    rows += list(rr + t); cols += list(oc + t); vals += [-eta] * D
    rows += list(rr + t); cols += list(ou + t); vals += [1.0] * D
    beq += [0.0] * D; rr += D
    # must-serve: x_k,t = s_k * f_k,t  with s_k fixed = 1 (cap) -> x = dem
    for j, k in enumerate(K):
        if kinds[k] == "must":
            rows += list(rr + t); cols += list(ix(j) + t); vals += [1.0] * D
            beq += list(dem[k]); rr += D
    Aeq = sparse.csr_matrix((vals, (rows, cols)), shape=(rr, N))
    rows, cols, vals, bub = [], [], [], []
    ru = 0
    # elastic: x_k,t - s_k dem_k,t <= 0 ; annual: rho s_k sum dem - sum x <= 0 ; e_t - E <= 0
    rho = P["thermal.elastic_min_annual_service"]
    for j, k in enumerate(K):
        if kinds[k] != "elastic":
            continue
        rows += list(ru + t); cols += list(ix(j) + t); vals += [1.0] * D
        rows += list(ru + t); cols += [os_ + j] * D; vals += list(-dem[k]); bub += [0.0] * D; ru += D
        rows += [ru] * D; cols += list(ix(j) + t); vals += [-1.0] * D
        rows += [ru]; cols += [os_ + j]; vals += [rho * dem[k].sum()]; bub += [0.0]; ru += 1
    rows += list(ru + t); cols += list(oe + t); vals += [1.0] * D
    rows += list(ru + t); cols += [oE] * D; vals += [-1.0] * D; bub += [0.0] * D; ru += D
    Aub = sparse.csr_matrix((vals, (rows, cols)), shape=(ru, N))
    bounds = [(0, None)] * N
    for j, k in enumerate(K):
        bounds[os_ + j] = (0, 1.0) if kinds[k] == "elastic" else (0, 0)
    if not ptes_on:
        bounds[oE] = (0, 0)
    res = linprog(cvec, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs")
    if res.status != 0:
        raise RuntimeError(f"heat LP failed: {res.message}")
    x = res.x
    served = {k: x[ix(j):ix(j) + D] for j, k in enumerate(K)}
    size = {k: (1.0 if kinds[k] == "must" else float(x[os_ + j])) for j, k in enumerate(K)}
    return dict(size=size, served=served, charge=x[oc:oc + D], discharge=x[ou:ou + D], store=x[oe:oe + D],
                dump=x[orr:orr + D], backup=x[ob:ob + D], ptes_mwh=float(x[oE]))


def size_heat_network(P, A, nodes, wx, credit_weights=None, ptes_on=None):
    """Two passes: (1) must-serve + location-bound sinks at each node; (2) the network caps of market sinks are
    distributed in proportion to each node's remaining surplus, then each node LP sizes everything jointly."""
    ptes_on = bool(P["thermal.ptes_enabled"]) if ptes_on is None else ptes_on
    caps = caps_twh(P, A)
    supply_mw = nodes.set_index("community").facility_mw * P["dga.facility_load_factor"] * P["dga.liquid_heat_capture_fraction"]
    days = None; tm = {}
    for c in nodes.community:
        s = daily_temperature(wx, c); tm[c] = s.to_numpy(); days = s.index
    D = len(days); yrs = D / 365.0
    kinds = {k: ("must" if k in MUST else "elastic") for k in caps}
    weights = credit_weights or {k: 1.0 for k in caps}

    def dem_at(c, keys, extra_share=None):
        sh = shapes(days, tm[c]); out = {}
        for k in keys:
            share = extra_share[k][c] if (extra_share and k in extra_share) else node_share(k, nodes, A)[c]
            if share <= 0:
                continue
            out[k] = caps[k] * 1e6 / 365 * share * sh[k]          # MWh/day at cap
        return out

    first = list(MUST) + list(ELASTIC_LOCAL)
    surplus = {}
    for c in nodes.community:
        sup = np.full(D, supply_mw[c] * 24.0)
        d1 = dem_at(c, first)
        surplus[c] = max(float(sup.sum() - sum(v.sum() for v in d1.values())), 0.0)   # annual screening surplus
    tot = sum(surplus.values()) or 1.0
    mshare = {k: {c: surplus[c] / tot for c in nodes.community} for k in ELASTIC_MARKET}
    rows = []; agg = {k: np.zeros(D) for k in caps}; dump = np.zeros(D); dump_by = {}; backup = np.zeros(D); dry_by = {}
    sw0 = seaweed_market(P); dry_share_sw = sw0["kwh_dry_per_kg"] / sw0["kwh_per_kg"]
    ptes_total = 0.0; sizes = {k: 0.0 for k in caps}
    for c in nodes.community:
        sup = np.full(D, supply_mw[c] * 24.0)
        d = dem_at(c, list(caps), mshare)
        sol = node_lp(P, sup, d, kinds, ptes_on, weights)
        for k in d:
            agg[k] += sol["served"][k]
            sizes[k] += sol["size"][k] * d[k].sum()
        dump += sol["dump"]; dump_by[c] = sol["dump"]; backup += sol["backup"]; ptes_total += sol["ptes_mwh"]
        dry_by[c] = sum(sol["served"][k] for k in ("farm drying (discounted)", "lumber kilns") if k in sol["served"]) \
                    + (sol["served"]["Asparagopsis raceways + drying"] * dry_share_sw if "Asparagopsis raceways + drying" in sol["served"] else 0.0)
        rows.append(dict(community=c, supply_twh_per_yr=sup.sum() / 1e6 / yrs, delivered_twh_per_yr=sum(sol["served"][k].sum() for k in d) / 1e6 / yrs,
                         dumped_twh_per_yr=sol["dump"].sum() / 1e6 / yrs, ptes_gwh=sol["ptes_mwh"] / 1e3,
                         utilisation=1 - sol["dump"].sum() / sup.sum()))
    recov = float(supply_mw.sum()) * 24 * D
    delivered = {k: agg[k].sum() / 1e6 / yrs for k in caps}
    sized = {k: sizes[k] / 1e6 / yrs for k in caps}
    cap_y = {k: caps[k] for k in caps}
    binding = {k: ("cap" if sized[k] >= 0.995 * cap_y[k] else "heat-limited") for k in caps}
    fac_heat = A["facility_twh"]
    return dict(days=days, caps_twh=cap_y, sized_twh=sized, delivered_twh=delivered, delivered_total_twh=sum(delivered.values()),
                recoverable_twh=recov / 1e6 / yrs, utilisation_of_recoverable=sum(delivered.values()) / (recov / 1e6 / yrs),
                utilisation_of_all_facility_heat=sum(delivered.values()) / fac_heat,
                dumped_twh=dump.sum() / 1e6 / yrs, dump_daily_mwh=dump, dump_by_node=dump_by, drying_by_node=dry_by, tmean_by_node=tm, backup_twh=backup.sum() / 1e6 / yrs,
                ptes_twh=ptes_total / 1e6, ptes_m3=ptes_total * 1000 / P["thermal.ptes_kwh_per_m3"],
                ptes_capex_usd=ptes_total * P["thermal.ptes_eur_per_m3"] * P["thermal.usd_per_eur"] / P["thermal.ptes_kwh_per_m3"] * 1000,
                binding=binding, nodes=pd.DataFrame(rows), ptes_on=ptes_on, seaweed=seaweed_market(P),
                seaweed_t_dw=sized["Asparagopsis raceways + drying"] * 1e9 / 1000 / seaweed_market(P)["kwh_per_kg"],
                market_greenhouse_t=sized["greenhouses (market produce)"] / max(caps["greenhouses (market produce)"], 1e-12) * P["thermal.market_greenhouse_cap_t"] * P["thermal.cap_multiplier"],
                market_seafood_t=sized["seafood RAS (market)"] / max(caps["seafood RAS (market)"], 1e-12) * P["thermal.market_seafood_cap_t"] * P["thermal.cap_multiplier"])


def rejection(P, TH, river_hourly, nodes):
    """Where the heat the sinks cannot use goes.  Central: dry coolers (no water).  Alternative: river loop first."""
    days = TH["days"]; D = len(days); yrs = D / 365.0
    river_mwh = 0.0
    for c, dmp in TH["dump_by_node"].items():
        lim = river_hourly.get(c) if river_hourly else None
        if lim is None:
            continue
        ld = pd.Series(np.asarray(lim, float)).groupby(np.arange(len(lim)) // 24).mean().to_numpy()[:D] * 24
        river_mwh += np.minimum(dmp, ld).sum()
    river_twh = river_mwh / 1e6 / yrs
    evap_m3 = river_twh * 1e9 * 3.6 * P["water.river_forced_evap_fraction"] / P["water.latent_mj_per_kg"] / 1000
    return dict(dump_twh=TH["dumped_twh"], river_capable_twh=river_twh, river_forced_evap_m3_per_yr=evap_m3,
                fan_twh_dry_cooler_only=TH["dumped_twh"] * P["thermal.fan_kwh_per_kwh_th"],
                fan_twh_river_first=(TH["dumped_twh"] - river_twh) * P["thermal.fan_kwh_per_kwh_th"])


# ----------------------------------------------------------------------------- v1.6 rejection: empty dryers, in-river HX
def forced_evap_share(P, twater_c):
    """Share of excess heat that leaves a water surface as latent heat (Edinger-type linearised surface exchange)."""
    T = np.clip(np.asarray(twater_c, float), 0.5, 26.0)
    es = 6.112 * np.exp(17.67 * T / (T + 243.5)); dedt = es * 17.67 * 243.5 / (T + 243.5) ** 2      # mb/K
    u = P["rejection.wind_ms"]; fu = 9.2 + 0.46 * u ** 2                                               # W m-2 mb-1
    evap, cond = fu * dedt, fu * P["rejection.psychrometric_mb_per_k"]
    rad = 4 * 0.97 * 5.67e-8 * (T + 273.15) ** 3
    return evap / (evap + cond + rad), evap + cond + rad                                               # share, K (W m-2 K-1)


def rejection_v16(P, TH, river_hourly, nodes, order=("dryers", "river", "drycooler")):
    """Daily rejection of the heat the uses cannot take, in a chosen order.
    dryers  : installed dryers run empty (hot dry air, no water) up to idle capacity;
    river   : closed in-river liquid-to-liquid exchangers (no withdrawal) within the WAC 173-201A daily allowance;
    drycooler: dry coolers (no water).
    River heat is followed downstream: the share dissipated before the Pacific = 1 - exp(-t_travel / tau),
    tau = rho*c*h/K; of that, the latent share evaporates river (fresh) water.  Heat reaching the ocean evaporates seawater."""
    days = TH["days"]; D = len(days); yrs = D / 365.0
    seg = json.loads(json.dumps(P["rejection.segments"]))
    node_seg = {n: s for s, v in seg.items() for n in v["nodes"]}
    out = dict(dryers_twh=0.0, river_twh=0.0, drycooler_twh=0.0, fan_twh=0.0, river_fresh_evap_m3=0.0, river_heat_to_ocean_twh=0.0,
               dryer_capacity_mw=0.0, dryer_capacity_needed_all_mw=0.0, river_hx_peak_mw=0.0, by_node=[])
    for c, dmp in TH["dump_by_node"].items():
        dmp = np.asarray(dmp, float); dry = np.asarray(TH["drying_by_node"].get(c, np.zeros(D)), float)
        cap_dry = dry.max() / 24.0 * P["rejection.dryer_oversize"] if dry.max() > 0 else 0.0            # MW installed
        idle = np.maximum(cap_dry * 24.0 - dry, 0.0)
        lim = river_hourly.get(c) if river_hourly else None
        rlim = (pd.Series(np.asarray(lim, float)).groupby(np.arange(len(lim)) // 24).mean().to_numpy()[:D] * 24) if lim is not None else np.zeros(D)
        if len(rlim) < D: rlim = np.pad(rlim, (0, D - len(rlim)))
        rem = dmp.copy(); take = {}
        for o in order:
            capd = {"dryers": idle, "river": rlim, "drycooler": np.full(D, np.inf)}[o]
            x = np.minimum(rem, capd); take[o] = x; rem = rem - x
        s = seg[node_seg[c]] if c in node_seg else None
        tw = pd.Series(TH["tmean_by_node"][c]).rolling(30, min_periods=1).mean().to_numpy()           # water-temperature proxy
        tw = np.clip(tw + (s["water_offset_c"] if s else 0.0), 0.5, 26.0)
        share, K = forced_evap_share(P, tw)
        if s:
            tau_d = 4.18e6 * s["depth_m"] / K / 86400.0
            diss = 1 - np.exp(-s["travel_days_to_ocean"] / tau_d)
        else:
            diss = np.ones(D)
        rq = take.get("river", np.zeros(D))
        evap = (rq * 3.6e3 * diss * share / P["water.latent_mj_per_kg"] / 1000).sum()                  # MWh->MJ (3600), kg->m3
        out["dryers_twh"] += take.get("dryers", np.zeros(D)).sum(); out["river_twh"] += rq.sum()
        out["drycooler_twh"] += take.get("drycooler", np.zeros(D)).sum()
        out["fan_twh"] += (take.get("dryers", 0) * P["rejection.dryer_fan_kwh_per_kwh"] + rq * P["rejection.river_hx_pump_kwh_per_kwh"]
                           + take.get("drycooler", 0) * P["thermal.fan_kwh_per_kwh_th"]).sum()
        out["river_fresh_evap_m3"] += evap; out["river_heat_to_ocean_twh"] += (rq * (1 - diss)).sum()
        out["dryer_capacity_mw"] += cap_dry; out["dryer_capacity_needed_all_mw"] += dmp.max() / 24.0
        out["river_hx_peak_mw"] += rq.max() / 24.0
        out["by_node"].append(dict(community=c, dump_twh=dmp.sum() / 1e6 / yrs, dryers_twh=take.get("dryers", np.zeros(D)).sum() / 1e6 / yrs,
                                   river_twh=rq.sum() / 1e6 / yrs, drycooler_twh=take.get("drycooler", np.zeros(D)).sum() / 1e6 / yrs,
                                   dryer_mw=cap_dry, river_evap_m3_yr=evap / yrs,
                                   dissipated_before_ocean=float((rq * diss).sum() / rq.sum()) if rq.sum() > 0 else 0.0,
                                   latent_share=float((rq * share).sum() / rq.sum()) if rq.sum() > 0 else 0.0))
    for k in ("dryers_twh", "river_twh", "drycooler_twh", "fan_twh", "river_heat_to_ocean_twh"):
        out[k] /= 1e6 * yrs
    out["river_fresh_evap_m3"] /= yrs
    out["river_hx_area_m2"] = out["river_hx_peak_mw"] * 1e6 / (P["rejection.river_hx_u_w_m2k"] * P["rejection.river_hx_lmtd_k"])
    out["order"] = list(order)
    out["by_node"] = pd.DataFrame(out["by_node"])
    return out
