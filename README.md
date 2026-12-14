# DGA / Stratos / Starmind v2.5
Extract all files directly into the repository root.

**v2.5 (final corrections):** BPA profile capped at nameplate, training water read from the model, river-temperature fallback bound (`DGA_RIVER_FALLBACK=1 python dga_model.py`, saved as `dga_results_river_fallback_v25.json`), and wind capacity-factor sensitivity table. See CHANGELOG_v2.5.md.

**v2.4 (validation against observations):** `python bpa_tidy.py validation_data/bpa_raw` converts BPA wind workbooks to hourly files (`dga_bpa_wind_load_<year>.csv.gz`, included). `python dga_model.py` then uses them and the USGS daily-maximum temperature files (`dga_usgs_<site>_00010max.csv`, included), followed by `python run_v19.py`, `python training_v23.py` and `python latency_v23.py`. `python validation_v24.py` writes the wind and river validation tables and Figure S11. To download the data yourself, run `fetch_validation_data.bat` (Windows) or `python fetch_validation_data.py`. Tests: `python -m pytest -q test_v24.py`. See CHANGELOG_v2.4.md.

**v2.3 (frontier training, latency, training-campaign footprint, memory and backbone bounds):** run `python dga_network.py`, `python run_v19.py`, `python training_v23.py`, `python latency_v23.py`, then `python figures_v23.py` (Figures 4 and 5). New tests: `python -m pytest -q test_v23.py`. See CHANGELOG_v2.3.md. If your Python blocks sibling imports (PYTHONSAFEPATH), prefix commands with `PYTHONPATH=.`. Install dependencies with `python -m pip install -r requirements.txt`.

Run `python run_v19.py` for the current matched four-year carbon and cost comparison, timber-storage and optional specialty crop/honey screens and figures. `headline_v19.csv` is the canonical combined cost/carbon table. Illustrative throughput is 1000 tokens/GPU-s; the MLPerf-derived 160-token alternative rescales the absolute intensities by 6.25. Earlier files remain for reproducibility. Do not mix the historical carbon scenarios with current cost scenarios.

Run `python -m pytest -q test_lifecycle_model.py test_community_ledger.py test_timber_v19.py test_specialty_crops_v19.py` (32 checks). Original terrestrial model: `python -m pytest -q test_dga_model.py` (17 checks; these tests are written for pytest, so `unittest` discovers none); full original weather reproduction: `python dga_model.py`, `python dga_network.py`, then `python run_v19.py`. The full weather solve was previously verified in v1.7; not repeated for v1.9. See logs.

Verify the distributed snapshot before running using `sha256sum -c SHA256SUMS.txt`. Running scripts can rewrite output files and figures. The current carbon ledger keeps avoided emissions separate from product footprint. Permanent wood storage is a conditional, end-of-life levelized scenario; agricultural timber and optional specialty-crop credits are not added to the headline. No unimplemented comparator credit is assigned. No independently verified certification is claimed. No remote publication or DOI is asserted.

See README_THREE_ARCHITECTURES.md for history, CHANGELOG_v1.9.md and REFEREE_RESPONSE_v1.9.md for revisions, and revised_supplement_v1.9.md for methods.
