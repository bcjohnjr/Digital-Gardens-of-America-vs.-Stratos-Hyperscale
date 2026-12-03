# Three-architecture comparison — history through v1.9

Run in a flat directory: `python lifecycle_model.py`, `python lifecycle_figures.py`, `python -m unittest test_lifecycle_model test_community_ledger`. Requires the supplied terrestrial model results and requirements.txt. New outputs: community_ledger_v17.json, credit_sensitivity_v17.csv, orbital_sensitivity_v17.csv, benchmark_v17.csv. Product footprint is not netted with community credits. Historical v1.6 `net_claim` in dga_results.json and original code is preserved for backward reproducibility only; use the v1.7 consequential ledger instead.

For the full original weather reproduction run `python dga_model.py`, `python dga_network.py`, then the three commands above. Original weather data and source code remain intact. The original model's full weather optimization is long-running. No remote commit or DOI has been minted. See release notes for actual verification status.

Verification in v1.7: 20 comparative tests and 17 terrestrial tests passed. A full 16-year weather solve on a separate flat copy exactly reproduced all substantive fields in dga_results.json (runtime only differed). See terrestrial_full_rerun_verification.json and logs.

## V1.8
Run `python cost_v18.py` and `python cost_v18_figures.py` for the uniform four-year cost ledger. The cost outputs supersede earlier variable-life financial cases for the headline comparison. Read the V1.8 supplement for existing revenue credits, salmon margin sensitivities and the medical cannabis regulatory distinction. Proposed certification designs are not evidence of certification.

## V1.9
Use `python run_v19.py` and the canonical `headline_v19.csv`. Four-year lives in all carbon and cost cases; thresholds, conditional timber construction/storage, optional specialty crops and honey. The 32 comparative tests passed. No new remote commit, DOI, verified carbon-removal credit or contracted sales is claimed.
