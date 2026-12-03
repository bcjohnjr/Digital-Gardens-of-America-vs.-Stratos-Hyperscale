# DGA / Stratos / Starmind v1.9
Extract all files directly into the repository root. Install dependencies with `python -m pip install -r requirements.txt`.

Run `python run_v19.py` for the current matched four-year carbon and cost comparison, timber-storage and optional specialty crop/honey screens and figures. `headline_v19.csv` is the canonical combined cost/carbon table. Illustrative throughput is 1000 tokens/GPU-s; the MLPerf-derived 160-token alternative rescales the absolute intensities by 6.25. Earlier files remain for reproducibility. Do not mix the historical carbon scenarios with current cost scenarios.

Run `python -m unittest test_lifecycle_model test_community_ledger test_timber_v19 test_specialty_crops_v19` (32 checks). Original terrestrial model: `python -m unittest test_dga_model`; full original weather reproduction: `python dga_model.py`, `python dga_network.py`, then `python run_v19.py`. The full weather solve was previously verified in v1.7; not repeated for v1.9. See logs.

Verify the distributed snapshot before running using `sha256sum -c SHA256SUMS.txt`. Running scripts can rewrite output files and figures. The current carbon ledger keeps avoided emissions separate from product footprint. Permanent wood storage is a conditional, end-of-life levelized scenario; agricultural timber and optional specialty-crop credits are not added to the headline. No unimplemented comparator credit is assigned. No independently verified certification is claimed. No remote publication or DOI is asserted.

See README_THREE_ARCHITECTURES.md for history, CHANGELOG_v1.9.md and REFEREE_RESPONSE_v1.9.md for revisions, and revised_supplement_v1.9.md for methods.
