"""v2.4 checks: BPA parsing, wind validation and river-temperature validation reproduce the reported values."""
import json
from pathlib import Path
import pandas as pd
import pytest

HERE = Path(__file__).resolve().parent


def _metric(name):
    m = pd.read_csv(HERE / "validation_wind_v24.csv").set_index("metric")["value"]
    return float(m[name])


def test_bpa_hourly_files_cover_2010_2025():
    files = sorted(HERE.glob("dga_bpa_wind_load_*.csv.gz"))
    assert [f.name[18:22] for f in files] == [str(y) for y in range(2010, 2026)]
    b = pd.concat([pd.read_csv(f, index_col=0, parse_dates=True) for f in files])
    assert b["bpa_wind_mw"].notna().sum() > 140_000
    assert 600 < b["bpa_wind_mw"].mean() < 1400 and b["bpa_wind_mw"].max() < 5000


def test_bpa_tidy_handles_side_by_side_blocks():
    import bpa_tidy
    sh = pd.DataFrame([["title", None, None, None, None, None],
                       ["Month", "DateTime", "TOTAL WIND GENERATION IN BPA CONTROL AREA (MW)", "TOTAL BPA CONTROL AREA LOAD (MW)", "DateTime", "TOTAL WIND GENERATION IN BPA CONTROL AREA (MW)"],
                       [1, "2010-01-01 00:00", 10, 5000, "2010-07-01 00:00", 30],
                       [1, "2010-01-01 00:05", 20, 5100, "2010-07-01 00:05", 50]])
    blocks = list(bpa_tidy.blocks(sh))
    assert len(blocks) == 2
    assert list(blocks[0][1]) == [10, 20] and list(blocks[1][1]) == [30, 50]
    assert blocks[1][2] is None


def test_wind_validation_values():
    assert _metric("hours") > 139_000
    assert _metric("r_hourly") == pytest.approx(0.901, abs=0.002)
    assert _metric("r_month_of_year") == pytest.approx(0.987, abs=0.002)
    assert _metric("calm_share_era5") == pytest.approx(0.217, abs=0.002)
    assert _metric("calm_share_bpa") == pytest.approx(0.300, abs=0.002)
    assert _metric("share_hours_in_calms_ge24h_bpa") > 2 * _metric("share_hours_in_calms_ge24h_era5")


def test_river_offsets_are_conservative():
    T = pd.read_csv(HERE / "validation_river_v24.csv")
    assert len(T) == 5
    assert (T.jas_mean_offset_c < T.model_offset_c).all()
    assert (T.days_ge_crit_model >= T.days_ge_crit_observed).all()


def test_model_uses_daily_maxima_and_bpa_profile():
    r = json.loads((HERE / "dga_results.json").read_text())
    assert all(v["temp_metric"].startswith("daily maximum") for v in r["river_reaches"].values())
    assert r["bpa_validation"]["status"] == "ok"
    bp = r["wind_profiles"]["BPA observed fleet shape, scaled to 32% CF"]
    assert bp["feasible"] and bp["central_portfolio_unserved_gwh"] == pytest.approx(32.4, abs=0.5)
    assert r["headline"]["dga_carbon_mt"] == pytest.approx(1.765, abs=0.001)


def test_bounded_rescale_v25():
    import numpy as np
    import dga_model as M
    s = np.array([0.0, 0.1, 0.5, 0.9, 1.0, 1.0])
    out = M.bounded_rescale(s, 0.6)
    assert out.max() <= 1.0 + 1e-12
    assert out.mean() == pytest.approx(0.6, abs=1e-8)


def test_bpa_profile_never_exceeds_nameplate_v25():
    import dga_model as M
    r = json.loads((HERE / "dga_results.json").read_text())
    P = M.load_params(); nodes = M.load_nodes(); sites = pd.read_csv(HERE / "dga_wind_sites.csv")
    wx, _ = M.load_weather(nodes, sites, *P["years"])
    bp = M._bpa_profile(wx["time"], P["dga.wind_target_cf"])
    assert bp.max() <= 1.0 + 1e-9 and bp.mean() == pytest.approx(0.32, abs=1e-6)


def test_training_water_read_from_model_v25():
    f = pd.read_csv(HERE / "training_footprint_v23.csv")
    r = json.loads((HERE / "dga_results.json").read_text())["it_water"]
    row = f[f.configuration == "single campus, whole fleet, conservative overlap"].iloc[0]
    d = f[f.configuration == "synchronous every step, Spectrum-XGS, SMF, optimistic overlap"].iloc[0]
    days = d.training_days
    assert d.instream_evaporation_m3 == pytest.approx(r["dga_river_evap_m3"] / (365 * 0.85) * days, rel=0.02)
