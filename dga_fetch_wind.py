#!/usr/bin/env python3
"""
dga_fetch_wind.py  --  Digital Gardens of America vs. Stratos Hyperscale
Downloads every external time series the hourly model needs.  Run it once on a machine with
internet access, then run dga_model.py.  All files are written FLAT into the current folder.

  Version 1.4 - the referee's data requests in one command (about 10-20 minutes):
      py dga_fetch_wind.py --only v14
  which runs: BPA wind/load 2010-2025; USGS daily-MAXIMUM water temperature and daily flow for every gauge in
  dga_river_map.json plus every temperature gauge found on the lower Columbia and Yakima mainstems.
  Optional, site-level wind (NREL WIND Toolkit, 2 km, 2007-2014; free key from https://developer.nrel.gov/signup/):
      py dga_fetch_wind.py --only wtk --nrel-key YOUR_KEY --nrel-email you@example.com
  Windows:  py -m pip install numpy pandas requests matplotlib xlrd openpyxl
            py dga_fetch_wind.py
  python3 dga_fetch_wind.py                 # everything, 2010-2025
  python3 dga_fetch_wind.py --years 2015 2025
  python3 dga_fetch_wind.py --only era5      # era5 | bpa | usgs

Sources (all public, no key needed):
  1. ERA5 reanalysis via the Open-Meteo historical archive API: hourly 100 m and 10 m wind speed,
     100 m wind direction, 2 m air temperature and global horizontal irradiance at
       - the 18 Digital Gardens of America nodes            (dga_communities.csv)
       - 6 candidate utility-scale wind resource points     (dga_wind_sites.csv)
     Open-Meteo: https://open-meteo.com/en/docs/historical-weather-api  (CC BY 4.0; cite Hersbach et al. 2020
     for ERA5 and Zippenfeld, Open-Meteo.com, for the API).
  2. Bonneville Power Administration Balancing Authority 5-minute wind generation and total load
     (transmission.bpa.gov/Business/Operations/Wind/), used to check that ERA5-derived Pacific Northwest
     wind output has the right seasonal and hourly shape.  Not used as an input to the DGA wind fleet.
  3. USGS daily discharge (00060) and water temperature (00010) for the Columbia, Cowlitz, Lewis and
     Yakima rivers, used for the river heat-rejection limits (WAC 173-201A).  Stations are discovered
     automatically inside a box around each node; HINT_STATIONS are tried as well.

Outputs (flat):
  dga_era5_<site_key>.csv.gz       hourly UTC, one per node / wind site
  dga_bpa_wind_load_<year>.csv.gz  hourly means of BPA BA wind (MW) and load (MW)
  dga_usgs_<site_no>_<param>.csv   daily values
  dga_usgs_stations.json           which station serves which node
  dga_fetch_log.json               every request, status and row count (send this back if anything fails)
"""
import argparse, datetime as dt, gzip, io, json, math, re, sys, time
from pathlib import Path

try:
    import requests
    import pandas as pd
except ImportError:
    sys.exit("Please install the requirements first:  pip install -r requirements.txt")

HERE = Path(__file__).resolve().parent      # always the folder this script sits in
LOG = {"started_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "requests": []}
UA = {"User-Agent": "DGA-vs-Stratos research script (jonathan@cloudwashlaundry.com)"}

ERA5_VARS = ["wind_speed_100m", "wind_speed_10m", "wind_direction_100m", "temperature_2m", "shortwave_radiation"]
OPEN_METEO = "https://archive-api.open-meteo.com/v1/archive"

BPA_INDEX = "https://transmission.bpa.gov/Business/Operations/Wind/"
# Hints only: auto-discovery below finds what is actually active.  Unknown/retired IDs are skipped harmlessly.
HINT_STATIONS = {
    "Columbia River at The Dalles, OR": "14105700",
    "Columbia River at Vancouver, WA": "14144700",
    "Columbia River below Bonneville Dam": "14128870",
    "Columbia River below Priest Rapids Dam": "12472800",
    "Cowlitz River at Castle Rock, WA": "14243000",
    "Yakima River at Kiona, WA": "12510500",
}
USGS_DV_LEGACY = "https://waterservices.usgs.gov/nwis/dv/"
USGS_SITE_LEGACY = "https://waterservices.usgs.gov/nwis/site/"
USGS_OGC = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items"


def log(kind, url, status, rows=None, note=""):
    LOG["requests"].append(dict(kind=kind, url=url[:400], status=status, rows=rows, note=note[:300]))
    print(f"[{kind}] {status} rows={rows} {note[:120]}")


class DailyLimit(Exception):
    pass


def get(url, params=None, tries=4, timeout=120):
    for k in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 429:
                msg = r.text.lower()
                if "daily" in msg:
                    raise DailyLimit(r.text[:200])
                wait = 330 if "hourly" in msg else 65          # Open-Meteo minutely / hourly free-tier limits
                print(f"  rate limit reached - waiting {wait} s ({r.text[:80]})"); time.sleep(wait); continue
            return r
        except requests.RequestException as e:
            if k == tries - 1:
                raise
            time.sleep(5 * (k + 1))
    return r


def key(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


# ------------------------------------------------------------------ 1. ERA5 (Open-Meteo)
def fetch_era5(points, y0, y1):
    """Resumable: each site-year is cached as dga_era5_part_<site>_<year>.csv.gz; the site file is written only when
    every year is present.  If the free daily quota runs out, just run the script again tomorrow - it resumes."""
    for i, (name, lat, lon) in enumerate(points, 1):
        out = HERE / f"dga_era5_{key(name)}.csv.gz"
        if out.exists():
            log("era5", name, "skip-exists"); continue
        print(f"ERA5 {i}/{len(points)}: {name}")
        parts = []
        for y in range(y0, y1 + 1):
            part = HERE / f"dga_era5_part_{key(name)}_{y}.csv.gz"
            if not part.exists():
                p = dict(latitude=lat, longitude=lon, start_date=f"{y}-01-01", end_date=f"{y}-12-31",
                         hourly=",".join(ERA5_VARS), wind_speed_unit="ms", timezone="UTC", models="era5")
                r = get(OPEN_METEO, p)
                if r.status_code != 200:
                    log("era5", r.url, r.status_code, note=r.text); continue
                df = pd.DataFrame(r.json()["hourly"]).rename(columns={"time": "time_utc"})
                df.to_csv(part, index=False, compression="gzip"); log("era5", f"{name} {y}", 200, len(df))
                time.sleep(2.0)      # gentle on the free tier
            parts.append(part)
        if len(parts) == y1 - y0 + 1:
            df = pd.concat([pd.read_csv(p) for p in parts], ignore_index=True)
            df.insert(0, "lat", lat); df.insert(1, "lon", lon)
            df.to_csv(out, index=False, compression="gzip")
            for p in parts:
                p.unlink()
        else:
            print(f"  {name}: {len(parts)} of {y1 - y0 + 1} years so far - run the script again to finish")


# ------------------------------------------------------------------ 2. BPA balancing-authority wind and load
BPA_FILES = "https://transmission.bpa.gov/Business/Operations/Wind/OPITabularReports/"


def bpa_urls(y):
    if y >= 2022:
        return [BPA_FILES + f"WindGenTotalLoadYTD_{y}.xlsx"]
    if y >= 2011:
        return [BPA_FILES + f"WindGenTotalLoadYTD_{y}.xls"]
    return [BPA_FILES + f"TotalWindLoad_5Min_{y % 100:02d}.xls"]


def fetch_bpa(y0, y1):
    for y in range(y0, y1 + 1):
        out = HERE / f"dga_bpa_wind_load_{y}.csv.gz"
        if out.exists():
            log("bpa", str(y), "skip-exists"); continue
        frames = []
        for url in bpa_urls(y):
            rr = get(url, timeout=300)
            if rr.status_code != 200:
                log("bpa", url, rr.status_code); continue
            try:
                sheets = pd.read_excel(io.BytesIO(rr.content), sheet_name=None, header=None)
            except Exception as e:  # noqa: BLE001
                log("bpa", url, "parse-error", note=str(e)); continue
            for sh in sheets.values():
                df = tidy_bpa(sh)
                if df is not None and len(df):
                    frames.append(df)
            log("bpa", url, 200, sum(len(f) for f in frames))
        if frames:
            df = pd.concat(frames)
            df = df[~df.index.duplicated()].sort_index()
            df.to_csv(out, compression="gzip")


def tidy_bpa(sh):
    """BPA workbooks have a few title rows, then a header row containing 'Date/Time'."""
    hdr = None
    for i in range(min(40, len(sh))):
        row = " ".join(str(x) for x in sh.iloc[i].tolist()).lower()
        if "date" in row and ("wind" in row or "load" in row):
            hdr = i; break
    if hdr is None:
        return None
    df = sh.iloc[hdr + 1:].copy(); df.columns = [str(c).strip() for c in sh.iloc[hdr]]
    tcol = next((c for c in df.columns if "date" in c.lower()), None)
    bad = ("forecast", "basepoint", "base point", "solar", "hydro", "thermal", "fed", "reserve")
    wcol = next((c for c in df.columns if "wind" in c.lower() and "gen" in c.lower() and not any(x in c.lower() for x in bad)), None)
    lcol = next((c for c in df.columns if "load" in c.lower() and not any(x in c.lower() for x in bad)), None)
    if tcol is None or (wcol is None and lcol is None):
        return None
    t = pd.to_datetime(df[tcol], errors="coerce")
    out = pd.DataFrame(index=t)
    if wcol: out["bpa_wind_mw"] = pd.to_numeric(df[wcol], errors="coerce").to_numpy()
    if lcol: out["bpa_load_mw"] = pd.to_numeric(df[lcol], errors="coerce").to_numpy()
    out = out[out.index.notna()]
    # BPA timestamps are Pacific local time; keep them local and say so in the column name of the index
    out.index.name = "time_pacific_local"
    return out.resample("1h").mean()


# ------------------------------------------------------------------ 3. USGS river discharge and temperature
def discover_usgs(nodes, pad=0.35):
    found = {}
    for name, lat, lon in nodes:
        bbox = f"{lon - pad:.3f},{lat - pad:.3f},{lon + pad:.3f},{lat + pad:.3f}"
        p = dict(format="rdb", bBox=bbox, siteType="ST", hasDataTypeCd="dv", parameterCd="00060,00010", siteStatus="all")
        try:
            r = get(USGS_SITE_LEGACY, p)
            ok = r.status_code == 200
        except Exception as e:  # noqa: BLE001
            ok, r = False, None; log("usgs-site", name, "error", note=str(e))
        sites = []
        if ok:
            for line in r.text.splitlines():
                if line.startswith(("#", "agency_cd", "5s")):
                    continue
                f = line.split("\t")
                if len(f) > 2 and f[0] == "USGS":
                    sites.append((f[1], f[2]))
        big = [s for s in sites if re.search(r"columbia|cowlitz|lewis|yakima|snake", s[1], re.I)]
        found[name] = big[:8]
        log("usgs-site", name, r.status_code if r is not None else "error", len(big))
        time.sleep(0.5)
    return found


def fetch_usgs_dv(site, param, y0, y1, stat="00003"):
    """stat 00003 = daily mean (used for discharge); 00001 = daily maximum (used for temperature, WA 1-DMax)."""
    out = HERE / (f"dga_usgs_{site}_{param}max.csv" if stat == "00001" else f"dga_usgs_{site}_{param}.csv")
    if out.exists():
        return pd.read_csv(out)
    p = dict(format="json", sites=site, parameterCd=param, startDT=f"{y0}-01-01", endDT=f"{y1}-12-31", statCd=stat)
    try:
        r = get(USGS_DV_LEGACY, p)
        if r.status_code == 200:
            ts = r.json()["value"]["timeSeries"]
            rows = [(v["dateTime"][:10], v["value"]) for t in ts for v in t["values"][0]["value"]]
            if rows:
                df = pd.DataFrame(rows, columns=["date", "value"])
                df.to_csv(out, index=False); log("usgs-dv", f"{site} {param}", 200, len(df)); return df
        log("usgs-dv", f"{site} {param}", r.status_code, 0, "legacy service empty; trying OGC API")
    except Exception as e:  # noqa: BLE001
        log("usgs-dv", f"{site} {param}", "error", note=str(e))
    # Fallback: new USGS Water Data OGC API (the legacy NWIS services are being retired)
    try:
        p = dict(monitoring_location_id=f"USGS-{site}", parameter_code=param, statistic_id=stat,
                 time=f"{y0}-01-01/{y1}-12-31", limit=50000, f="json")
        r = get(USGS_OGC, p)
        if r.status_code == 200:
            feats = r.json().get("features", [])
            rows = [(f["properties"]["time"][:10], f["properties"]["value"]) for f in feats]
            if rows:
                df = pd.DataFrame(rows, columns=["date", "value"])
                df.to_csv(out, index=False); log("usgs-ogc", f"{site} {param}", 200, len(df)); return df
        log("usgs-ogc", f"{site} {param}", r.status_code, 0)
    except Exception as e:  # noqa: BLE001
        log("usgs-ogc", f"{site} {param}", "error", note=str(e))
    return None


def fetch_usgs(nodes, y0, y1):
    found = discover_usgs(nodes)
    hints = [(v, k) for k, v in HINT_STATIONS.items()]
    mapping = {}
    for name, cands in found.items():
        mapping[name] = {}
        for site, sname in cands + hints:
            for param in ("00060", "00010"):
                if param in mapping[name]:
                    continue
                df = fetch_usgs_dv(site, param, y0, y1)
                if df is not None and len(df) > 365:
                    mapping[name][param] = dict(site=site, station=sname, n_days=int(len(df)))
            if len(mapping[name]) == 2:
                break
    (HERE / "dga_usgs_stations.json").write_text(json.dumps(mapping, indent=1))


# Mainstem search boxes (lon_min, lat_min, lon_max, lat_max): lower Columbia mouth-to-Priest Rapids, and Yakima mainstem
MAINSTEM_BOXES = {"Columbia lower": (-123.4, 45.45, -121.0, 46.3), "Columbia mid": (-121.0, 45.55, -119.0, 46.7),
                  "Yakima": (-120.9, 46.15, -119.2, 47.2)}


def _map_sites(kind):
    cfg = json.loads((HERE / "dga_river_map.json").read_text())
    out = set()
    for n, r in cfg.items():
        if n.startswith("_"):
            continue
        for k in (kind if isinstance(kind, tuple) else (kind,)):
            v = r.get(k)
            out.update(v if isinstance(v, list) else ([v] if v else []))
    return sorted(out)


def discover_mainstem_temp_sites():
    found = {}
    for name, (x0, y0_, x1, y1_) in MAINSTEM_BOXES.items():
        p = dict(format="rdb", bBox=f"{x0},{y0_},{x1},{y1_}", siteType="ST", hasDataTypeCd="dv", parameterCd="00010", siteStatus="all")
        try:
            r = get(USGS_SITE_LEGACY, p)
        except Exception as e:  # noqa: BLE001
            log("usgs-site", name, "error", note=str(e)); continue
        for line in r.text.splitlines():
            f = line.split("\t")
            if len(f) > 2 and f[0] == "USGS" and re.search(r"columbia|yakima", f[2], re.I):
                found[f[1]] = f[2]
        log("usgs-site", name, r.status_code, len(found))
    (HERE / "dga_usgs_temp_sites_found.json").write_text(json.dumps(found, indent=1))
    return sorted(found)


def fetch_usgs_max(y0, y1):
    """Daily-maximum water temperature (USGS statistic 00001) for every temperature gauge in dga_river_map.json and
    every mainstem gauge discovered; daily mean flow for every flow gauge in the map."""
    sites = sorted(set(_map_sites(("temp", "temp_fallback"))) | set(discover_mainstem_temp_sites()))
    rows = []
    for site in sites:
        df = fetch_usgs_dv(site, "00010", y0, y1, stat="00001")
        n = 0 if df is None else int(pd.to_numeric(df["value"], errors="coerce").notna().sum())
        rows.append(dict(site=site, param="00010 daily max", days=n)); print(f"  daily-max temperature {site}: {n} days")
    for site in _map_sites("flow"):
        df = fetch_usgs_dv(site, "00060", y0, y1)
        n = 0 if df is None else int(pd.to_numeric(df["value"], errors="coerce").notna().sum())
        rows.append(dict(site=site, param="00060 daily mean", days=n)); print(f"  daily flow {site}: {n} days")
    pd.DataFrame(rows).to_csv(HERE / "dga_usgs_coverage.csv", index=False)


WTK_URL = "https://developer.nrel.gov/api/wind-toolkit/v2/wind/wtk-download.csv"


def fetch_wtk(key, email, years=range(2007, 2015)):
    """NREL WIND Toolkit (2 km, hourly) at the six candidate wind areas: an independent, higher-resolution check of the
    ERA5 calibration. Free API key required."""
    ws = pd.read_csv(HERE / "dga_wind_sites.csv")
    for _, s in ws.iterrows():
        for y in years:
            out = HERE / f"dga_wtk_{key_name(s.wind_site)}_{y}.csv.gz"
            if out.exists():
                continue
            p = dict(api_key=key, email=email, wkt=f"POINT({s.lon} {s.lat})", names=str(y), interval="60", utc="true",
                     leap_day="false", attributes="windspeed_100m,winddirection_100m,temperature_100m")
            r = get(WTK_URL, p, timeout=300)
            if r.status_code != 200 or "Year" not in r.text[:2000]:
                log("wtk", f"{s.wind_site} {y}", r.status_code, note=r.text[:200]); continue
            lines = r.text.splitlines()
            hdr = next(i for i, l in enumerate(lines) if l.startswith("Year"))
            df = pd.read_csv(io.StringIO("\n".join(lines[hdr:])))
            df.to_csv(out, index=False, compression="gzip"); log("wtk", f"{s.wind_site} {y}", 200, len(df))
            time.sleep(2.0)


def key_name(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", nargs=2, type=int, default=[2010, 2025])
    ap.add_argument("--only", choices=["era5", "bpa", "usgs", "usgsmax", "v14", "wtk"])
    ap.add_argument("--nrel-key"); ap.add_argument("--nrel-email")
    a = ap.parse_args(); y0, y1 = a.years
    comm = pd.read_csv(HERE / "dga_communities.csv"); ws = pd.read_csv(HERE / "dga_wind_sites.csv")
    nodes = list(zip(comm.community, comm.lat, comm.lon))
    wind_pts = list(zip(ws.wind_site, ws.lat, ws.lon))
    try:
        if a.only in (None, "era5"):
            try:
                fetch_era5(wind_pts + nodes, y0, y1)
            except DailyLimit as e:
                log("era5", "open-meteo", "daily-limit", note=str(e))
                print("\nOpen-Meteo's free daily quota is used up. Everything downloaded so far is saved.\n"
                      "Run the same command again tomorrow; it resumes where it stopped. Continuing with BPA and USGS now.\n")
        if a.only == "wtk":
            if not (a.nrel_key and a.nrel_email):
                sys.exit("WIND Toolkit needs --nrel-key and --nrel-email (free key: https://developer.nrel.gov/signup/)")
            fetch_wtk(a.nrel_key, a.nrel_email)
        if a.only in (None, "bpa", "v14"):
            fetch_bpa(y0, y1)
        if a.only in (None, "usgs"):
            fetch_usgs(nodes, y0, y1)
        if a.only in (None, "usgs", "usgsmax", "v14"):
            fetch_usgs_max(y0, y1)
    finally:
        LOG["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        (HERE / "dga_fetch_log.json").write_text(json.dumps(LOG, indent=1))
        bad = [r for r in LOG["requests"] if r["status"] not in (200, "skip-exists")]
        print(f"\nDone. {len(LOG['requests'])} requests, {len(bad)} not OK -> see dga_fetch_log.json")


if __name__ == "__main__":
    main()
