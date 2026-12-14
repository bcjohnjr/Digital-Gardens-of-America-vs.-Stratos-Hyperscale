#!/usr/bin/env python3
"""bpa_tidy.py -- converts BPA balancing-authority wind/load workbooks (5-minute data) into hourly files the model reads.

Handles every BPA layout 2010-2025:
  * 2010: January-June and July-December side by side in one sheet, repeated column names ('Month', 'DateTime', ...)
  * 2011-2021: one block per half-year sheet, 'Date/Time' column
  * 2022-2025: 'Date/Time' (Pacific local) plus 'Date/Time (UTC)' and extra forecast columns
Each block is located by its date column; the wind column is 'TOTAL WIND GENERATION IN BPA CONTROL AREA' (not the
basepoint/base-schedule forecasts) and the load column is 'TOTAL BPA CONTROL AREA LOAD'. Timestamps are Pacific local
time, as the model expects. Output: dga_bpa_wind_load_<year>.csv.gz (hourly means of bpa_wind_mw, bpa_load_mw).

    python bpa_tidy.py [folder with the raw workbooks]   (default: validation_data/bpa_raw)
"""
import re, sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
EXCLUDE = ("basepoint", "base point", "base schedule", "forecast")


def blocks(sh):
    """Yield (time, wind, load) Series for every date-led block in one sheet."""
    hdr = None
    for i in range(min(60, len(sh))):
        cells = [str(x).strip().lower() for x in sh.iloc[i].tolist()]
        if any(c in ("date/time", "datetime", "date") for c in cells) and any("wind" in c for c in cells):
            hdr = i; break
    if hdr is None:
        return
    names = [str(x).strip() for x in sh.iloc[hdr].tolist()]
    low = [n.lower() for n in names]
    dcols = [j for j, n in enumerate(low) if n in ("date/time", "datetime", "date")]
    for k, j in enumerate(dcols):
        end = dcols[k + 1] if k + 1 < len(dcols) else len(names)
        span = range(j + 1, end)
        w = next((c for c in span if "wind" in low[c] and "generation" in low[c] and "bpa" in low[c] and not any(x in low[c] for x in EXCLUDE)), None)
        ld = next((c for c in span if "load" in low[c] and "bpa" in low[c] and not any(x in low[c] for x in EXCLUDE)), None)
        if w is None and ld is None:
            continue
        body = sh.iloc[hdr + 1:]
        t = pd.to_datetime(body.iloc[:, j], errors="coerce", format="mixed")
        yield (t,
               pd.to_numeric(body.iloc[:, w], errors="coerce") if w is not None else None,
               pd.to_numeric(body.iloc[:, ld], errors="coerce") if ld is not None else None)


def tidy_file(path):
    sheets = pd.read_excel(path, sheet_name=None, header=None)
    frames = []
    for sh in sheets.values():
        for t, w, ld in blocks(sh):
            df = pd.DataFrame({"bpa_wind_mw": w.to_numpy() if w is not None else float("nan"),
                               "bpa_load_mw": ld.to_numpy() if ld is not None else float("nan")}, index=pd.DatetimeIndex(t))
            frames.append(df[df.index.notna()])
    if not frames:
        return None
    df = pd.concat(frames).sort_index()
    df = df[~df.index.duplicated()]
    df.index.name = "time_pacific_local"
    return df.resample("1h").mean()


def run(raw=None, out=HERE):
    raw = Path(raw) if raw else HERE / "validation_data" / "bpa_raw"
    files = sorted(p for p in raw.glob("*") if re.search(r"(windgen|totalwindload).*\.xlsx?$", p.name, re.I))
    allh = []
    for p in files:
        h = tidy_file(p)
        n = 0 if h is None else int(h.bpa_wind_mw.notna().sum())
        print(f"{p.name}: {n} hourly wind values")
        if h is not None:
            allh.append(h)
    if not allh:
        sys.exit("no BPA workbooks parsed")
    allh = pd.concat(allh).sort_index(); allh = allh[~allh.index.duplicated()]
    written = []
    for y, g in allh.groupby(allh.index.year):
        f = Path(out) / f"dga_bpa_wind_load_{y}.csv.gz"; g.to_csv(f, compression="gzip"); written.append(f)
    print(f"wrote {len(written)} yearly files")
    return allh


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else None)
