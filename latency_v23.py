#!/usr/bin/env python3
"""latency_v23.py -- network latency and content-delivery time by user location for the three architectures.

For each user city:
  Stratos-type campus : terrestrial single-mode fibre to Box Elder County, Utah.
  Digital Gardens     : terrestrial fibre to the nearest of the 18 nodes, in single-mode fibre (SMF) or with
                        hollow-core fibre (HCF) on the DGA-built part of the route (within `hcf_reach_km`).
  Orbital             : direct terminal (user dish -> satellite -> optical path -> compute satellite and back), via a
                        ground gateway (terrestrial fibre to the gateway first), or a distant compute satellite.
                        Orbital values do not vary by city: the geometry is assumed, not measured.
Round-trip time (RTT) = propagation floor + a common overhead applied equally to all.
Time to first token (TTFT) = RTT + prefill; full response = TTFT + decode. Prefill and decode use the same hardware
and model everywhere, so architectures differ only in the network terms. An agentic task repeats the RTT per call.

Outputs latency_v23.csv. Propagation floors, not measured Internet paths (routing, congestion, queueing excluded).
"""
import json, math
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent


def load(name):
    raw = json.loads((HERE / name).read_text())
    return {k: (v["v"] if isinstance(v, dict) and "v" in v else v) for k, v in raw.items()}


def gc_km(a, b):
    (la1, lo1), (la2, lo2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2); dp = p2 - p1; dl = math.radians(lo2 - lo1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def terrestrial_rtt_ms(route_km, P, hcf_km=0.0):
    hcf_km = min(hcf_km, route_km)
    return 2 * ((route_km - hcf_km) * P["smf_us_per_km"] + hcf_km * P["hcf_us_per_km"]) / 1000


def space_rtt(P, isl_round_trip_km):
    """Up and down ground-space legs (slant range) plus the optical round trip to the compute satellite.
    (v2.1 counted four ground-space legs for a direct terminal; corrected to two in v2.2.)"""
    return (2 * P["orbit_altitude_km"] * P["slant_factor"] + isl_round_trip_km) / P["c_km_per_ms"]


def run(write=True):
    P = load("latency_v23_parameters.json")
    nodes = pd.read_csv(HERE / "dga_communities.csv")
    stratos = tuple(P["stratos_lat_lon"])
    rows = []
    for city, xy in P["users"].items():
        xy = tuple(xy)
        d_str = gc_km(xy, stratos) * P["route_factor"]
        d_dga = min(gc_km(xy, (r.lat, r.lon)) for r in nodes.itertuples()) * P["route_factor"]
        options = {
            "Stratos-type campus (SMF)": terrestrial_rtt_ms(d_str, P),
            "Digital Gardens (SMF)": terrestrial_rtt_ms(d_dga, P),
            "Digital Gardens (hollow-core fibre)": terrestrial_rtt_ms(d_dga, P, hcf_km=P["hcf_reach_km"]),
            "Orbital, direct terminal": space_rtt(P, P["orbital_isl_round_trip_km"]),
            "Orbital, via ground gateway": space_rtt(P, P["orbital_isl_round_trip_km"]) + terrestrial_rtt_ms(P["gateway_route_km"], P),
            "Orbital, distant compute satellite": space_rtt(P, P["orbital_isl_round_trip_km_far"]),
        }
        for arch, prop in options.items():
            rtt = prop + P["common_overhead_ms"]
            ttft = rtt + 1000 * P["prompt_tokens"] / P["prefill_tokens_per_s"]
            full = ttft + 1000 * P["output_tokens"] / P["decode_tokens_per_s"]
            rows.append(dict(user=city, architecture=arch,
                             route_km=(d_str if arch.startswith("Stratos") else d_dga if arch.startswith("Digital") else float("nan")),
                             propagation_rtt_ms=prop, rtt_ms=rtt, time_to_first_token_ms=ttft, full_response_s=full / 1000,
                             agent_task_network_s=P["agent_calls"] * rtt / 1000))
    df = pd.DataFrame(rows)
    if write:
        df.to_csv(HERE / "latency_v23.csv", index=False)
    return df


if __name__ == "__main__":
    d = run()
    print(d.pivot(index="user", columns="architecture", values="rtt_ms").round(1).to_string())
    print(d.pivot(index="user", columns="architecture", values="full_response_s").round(3).to_string())
