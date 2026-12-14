#!/usr/bin/env python3
"""fetch_validation_data.py -- downloads the two public data sets the ES&T referee asked us to validate against,
then packs them into one zip to send back for analysis.

  1. Bonneville Power Administration (BPA) balancing-authority wind:
       - historical wind generation and total load (5-minute data, published yearly workbooks), 2010-2025
       - installed wind generating capacity (historical record)
     Source page: https://transmission.bpa.gov/Business/Operations/Wind/
     The script reads that page (and its OPITabularReports folder) and downloads every workbook whose name or link
     text says wind generation/load or installed capacity, then falls back to the file-name patterns used by
     the original repository downloader. Raw files are kept unchanged; tidy hourly copies are written as dga_bpa_wind_load_<year>.csv.gz.
  2. USGS daily-maximum water temperature (00010, statistic 00001) and daily mean discharge (00060) for every gauge
     in dga_river_map.json (built-in list if that file is absent), 2010-2025: legacy NWIS service first, then the new
     USGS Water Data OGC API (paged).

Self-contained: needs only Python 3 with requests, pandas, openpyxl and xlrd. Run it from any folder (the repository
root is best, so the tidy files land beside the model):
    py fetch_validation_data.py                # Windows
    python3 fetch_validation_data.py           # macOS / Linux
    py fetch_validation_data.py --skip-usgs    # BPA only (or --skip-bpa)
It resumes: files already downloaded are skipped. Typical run 10-30 minutes depending on the connection.

Output: DGA_validation_data_upload.zip  (raw BPA workbooks, tidy BPA CSVs, USGS CSVs, logs). Send that one file back.
No data are uploaded anywhere by this script; it only downloads from BPA and USGS.
"""
import argparse, datetime as dt, html, json, re, sys, time, zipfile
from pathlib import Path
from urllib.parse import urljoin, urlparse

HERE = Path(__file__).resolve().parent

try:
    import requests
    import pandas as pd
except ImportError:
    sys.exit("Missing packages. Run:  py -m pip install requests pandas openpyxl xlrd")


BPA_FILES = "https://transmission.bpa.gov/Business/Operations/Wind/OPITabularReports/"
USGS_DV_LEGACY = "https://waterservices.usgs.gov/nwis/dv/"
USGS_OGC = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items"
# Gauges from dga_river_map.json (v1.4), used if that file is not beside this script
FLOW_SITES = ["12472800", "12484500", "12508990", "12510500", "14105700", "14128870", "14144700", "14246900"]
TEMP_SITES = ["12472800", "12484500", "12500450", "12507573", "12510500", "12514400", "14105700", "14128870",
              "14144700", "14246900", "453439122223900"]


def bpa_urls(y):
    """File-name patterns used by BPA's yearly wind/load workbooks (fallback when the index page does not list a year)."""
    if y >= 2022:
        return [BPA_FILES + f"WindGenTotalLoadYTD_{y}.xlsx"]
    if y >= 2011:
        return [BPA_FILES + f"WindGenTotalLoadYTD_{y}.xls"]
    return [BPA_FILES + f"TotalWindLoad_5Min_{y % 100:02d}.xls"]


def tidy_bpa(sh):
    """BPA workbooks have a few title rows, then a header row containing 'Date/Time'. Returns hourly means."""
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
    t = pd.to_datetime(df[tcol], errors="coerce", format="mixed")
    out = pd.DataFrame(index=t)
    if wcol: out["bpa_wind_mw"] = pd.to_numeric(df[wcol], errors="coerce").to_numpy()
    if lcol: out["bpa_load_mw"] = pd.to_numeric(df[lcol], errors="coerce").to_numpy()
    out = out[out.index.notna()]
    out.index.name = "time_pacific_local"          # BPA timestamps are Pacific local time
    return out.resample("1h").mean()

BPA_PAGES = ["https://transmission.bpa.gov/Business/Operations/Wind/",
             "https://transmission.bpa.gov/Business/Operations/Wind/OPITabularReports/"]
RAW = HERE / "validation_data" / "bpa_raw"
UA = {"User-Agent": "DGA-vs-Stratos research script (jonathan@cloudwashlaundry.com)"}
LOG = []
YEARS = range(2010, 2026)


def log(kind, target, status, note=""):
    LOG.append(dict(time_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    kind=kind, target=target, status=status, note=note))
    print(f"[{kind}] {status}  {target}  {note}")


def get(url, timeout=300, tries=4):
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=timeout)
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(10 * (i + 1)); continue
            return r
        except requests.RequestException as e:
            if i == tries - 1:
                raise
            print(f"   retry {i + 1} after error: {e}"); time.sleep(10 * (i + 1))
    return r


# ------------------------------------------------------------------------------------------------ BPA
LINK = re.compile(r'<a[^>]+href\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
WANT_FILE = re.compile(r"\.(xlsx?|csv)$", re.I)
WIND_HIST = re.compile(r"(windgen|totalwindload|wind.?gen|wind.?and.?load|totalload)", re.I)
CAPACITY = re.compile(r"(capacit|installed|nameplate|interconnect)", re.I)


def bpa_links(page_html, base):
    """(url, label) for every spreadsheet link that looks like wind history or installed capacity."""
    out = []
    for href, text in LINK.findall(page_html):
        url = urljoin(base, html.unescape(href.strip()))
        label = re.sub(r"<[^>]+>", " ", text); label = html.unescape(re.sub(r"\s+", " ", label)).strip()
        name = Path(urlparse(url).path).name
        if not WANT_FILE.search(name):
            continue
        hay = f"{name} {label}"
        if CAPACITY.search(hay) and re.search(r"wind", hay, re.I):
            out.append((url, "capacity"))
        elif WIND_HIST.search(hay):
            year = re.search(r"(20\d\d)", name) or re.search(r"_(\d\d)\.xls", name)
            y = int(year.group(1)) if year and len(year.group(1)) == 4 else (2000 + int(year.group(1)) if year else None)
            if y is None or y in YEARS:
                out.append((url, "history"))
    return list(dict.fromkeys(out))


def download(url, kind):
    RAW.mkdir(parents=True, exist_ok=True)
    dest = RAW / Path(urlparse(url).path).name
    if dest.exists() and dest.stat().st_size > 0:
        log(f"bpa-{kind}", url, "skip-exists"); return dest
    try:
        r = get(url)
    except Exception as e:  # noqa: BLE001
        log(f"bpa-{kind}", url, "error", str(e)); return None
    if r.status_code != 200 or len(r.content) < 1000:
        log(f"bpa-{kind}", url, r.status_code, f"{len(r.content)} bytes"); return None
    dest.write_bytes(r.content); log(f"bpa-{kind}", url, 200, f"{len(r.content):,} bytes")
    return dest


def tidy_to_csv(paths):
    """Hourly BPA wind/load per year, written as dga_bpa_wind_load_<year>.csv.gz.
    v2.4: parsing uses bpa_tidy.tidy_file, which handles the 2010 workbook's two side-by-side half-year blocks (the cause of
    the v2.3 'cannot assemble with duplicate keys' crash) and the 2022+ layout with a UTC column."""
    import bpa_tidy
    frames = []
    for p in paths:
        try:
            df = bpa_tidy.tidy_file(p)
        except Exception as e:  # noqa: BLE001
            log("bpa-parse", p.name, "parse-error", str(e)); continue
        n = 0 if df is None else int(df["bpa_wind_mw"].notna().sum())
        if n:
            frames.append(df)
        log("bpa-parse", p.name, "ok" if n else "no-wind-columns", f"{n} hourly rows")
    if not frames:
        return []
    allh = pd.concat(frames); allh = allh[~allh.index.duplicated()].sort_index()
    written = []
    for y, g in allh.groupby(allh.index.year):
        if y in YEARS:
            out = HERE / f"dga_bpa_wind_load_{y}.csv.gz"
            g.to_csv(out, compression="gzip"); written.append(out)
    log("bpa-tidy", "dga_bpa_wind_load_<year>.csv.gz", "ok", f"{len(written)} years")
    return written


def fetch_bpa():
    found = []
    for page in BPA_PAGES:
        try:
            r = get(page, timeout=60)
        except Exception as e:  # noqa: BLE001
            log("bpa-index", page, "error", str(e)); continue
        log("bpa-index", page, r.status_code)
        if r.status_code == 200:
            (HERE / "validation_data").mkdir(exist_ok=True)
            (HERE / "validation_data" / f"bpa_index_{len(found)}.html").write_text(r.text, encoding="utf-8", errors="replace")
            found += bpa_links(r.text, page)
    hist = [u for u, k in found if k == "history"]
    cap = [u for u, k in found if k == "capacity"]
    have_years = {int(m.group(1)) for u in hist for m in [re.search(r"(20\d\d)", u)] if m}
    for y in YEARS:                                   # fall back to the known naming patterns for missing years
        if y not in have_years:
            hist += [u for u in bpa_urls(y) if u not in hist]
    byname = lambda urls: list({Path(urlparse(u).path).name: u for u in reversed(urls)}.values())[::-1]   # one URL per file name
    hist, cap = byname(hist), byname(cap)
    print(f"\nBPA: {len(hist)} wind-history files, {len(cap)} installed-capacity files to fetch")
    got = [p for p in (download(u, "history") for u in hist) if p]
    capf = [p for p in (download(u, "capacity") for u in cap) if p]
    if not capf:
        log("bpa-capacity", BPA_PAGES[0], "not-found",
            "no installed-capacity workbook linked; please save BPA's 'installed wind capacity' file (Item 6 on the page) into validation_data/bpa_raw/ and run again")
    tidy_to_csv(list(dict.fromkeys(got)))
    return got, capf


# ------------------------------------------------------------------------------------------------ USGS
def gauges():
    m = HERE / "dga_river_map.json"
    if m.exists():
        try:
            seg = json.loads(m.read_text())["segments"]
            flow = sorted({g for x in seg for g in x.get("flow", [])})
            temp = sorted({g for x in seg for g in x.get("temp", []) + x.get("temp_fallback", [])})
            if flow and temp:
                return flow, temp
        except Exception as e:  # noqa: BLE001
            log("usgs-map", m.name, "parse-error", str(e))
    return FLOW_SITES, TEMP_SITES


def usgs_daily(site, param, stat, y0, y1):
    """Daily values: legacy NWIS JSON first, then the USGS Water Data OGC API (paged). Writes dga_usgs_<site>_<param>[max].csv."""
    out = HERE / (f"dga_usgs_{site}_{param}max.csv" if stat == "00001" else f"dga_usgs_{site}_{param}.csv")
    if out.exists() and out.stat().st_size > 20:
        log("usgs", out.name, "skip-exists"); return len(pd.read_csv(out))
    try:
        r = requests.get(USGS_DV_LEGACY, headers=UA, timeout=180,
                         params=dict(format="json", sites=site, parameterCd=param, statCd=stat, startDT=f"{y0}-01-01", endDT=f"{y1}-12-31"))
        if r.status_code == 200:
            ts = r.json().get("value", {}).get("timeSeries", [])
            rows = [(v["dateTime"][:10], v["value"]) for t in ts for v in t["values"][0]["value"]]
            if rows:
                pd.DataFrame(rows, columns=["date", "value"]).to_csv(out, index=False)
                log("usgs-nwis", f"{site} {param}/{stat}", 200, f"{len(rows)} days"); return len(rows)
        log("usgs-nwis", f"{site} {param}/{stat}", r.status_code, "empty or retired; trying OGC API")
    except Exception as e:  # noqa: BLE001
        log("usgs-nwis", f"{site} {param}/{stat}", "error", str(e))
    rows, url = [], USGS_OGC
    params = dict(monitoring_location_id=f"USGS-{site}", parameter_code=param, statistic_id=stat,
                  time=f"{y0}-01-01/{y1}-12-31", limit=10000, f="json")
    try:
        for _ in range(50):
            r = requests.get(url, headers=UA, timeout=180, params=params)
            if r.status_code != 200:
                log("usgs-ogc", f"{site} {param}/{stat}", r.status_code, r.text[:150]); break
            js = r.json()
            rows += [(f["properties"]["time"][:10], f["properties"]["value"]) for f in js.get("features", [])]
            nxt = next((l["href"] for l in js.get("links", []) if l.get("rel") == "next"), None)
            if not nxt:
                break
            url, params = nxt, None
    except Exception as e:  # noqa: BLE001
        log("usgs-ogc", f"{site} {param}/{stat}", "error", str(e))
    if rows:
        pd.DataFrame(rows, columns=["date", "value"]).drop_duplicates("date").sort_values("date").to_csv(out, index=False)
        log("usgs-ogc", f"{site} {param}/{stat}", 200, f"{len(rows)} days")
    return len(rows)


def fetch_usgs():
    flow, temp = gauges()
    cov = []
    for site in temp:
        cov.append(dict(site=site, param="00010 daily max", days=usgs_daily(site, "00010", "00001", min(YEARS), max(YEARS))))
    for site in flow:
        cov.append(dict(site=site, param="00060 daily mean", days=usgs_daily(site, "00060", "00003", min(YEARS), max(YEARS))))
    pd.DataFrame(cov).to_csv(HERE / "dga_usgs_coverage.csv", index=False)
    log("usgs", "coverage", "done", f"{sum(c['days'] > 0 for c in cov)} of {len(cov)} series with data")


# ------------------------------------------------------------------------------------------------ pack
def pack():
    files = (sorted(RAW.glob("*")) + sorted(HERE.glob("dga_bpa_wind_load_*.csv.gz")) + sorted(HERE.glob("dga_usgs_*.csv"))
             + [p for p in [HERE / "dga_usgs_coverage.csv"] if p.exists()]
             + sorted((HERE / "validation_data").glob("bpa_index_*.html")))
    (HERE / "validation_data" / "fetch_validation_log.json").write_text(json.dumps(LOG, indent=1))
    files.append(HERE / "validation_data" / "fetch_validation_log.json")
    out = HERE / "DGA_validation_data_upload.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in dict.fromkeys(files):
            if f.is_file():
                z.write(f, f.relative_to(HERE).as_posix())
    mb = out.stat().st_size / 1e6
    print(f"\nWrote {out.name} ({mb:,.1f} MB, {len(set(files))} files). Send this file back for the validation run.")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skip-bpa", action="store_true"); ap.add_argument("--skip-usgs", action="store_true")
    a = ap.parse_args()
    for skip, step in ((a.skip_bpa, fetch_bpa), (a.skip_usgs, fetch_usgs)):
        if skip:
            continue
        try:
            step()
        except Exception as e:  # noqa: BLE001  -- keep going so the other source and the zip are still produced
            import traceback
            log(step.__name__, "-", "crashed", f"{type(e).__name__}: {e}"); traceback.print_exc()
    pack()


if __name__ == "__main__":
    main()
