# Digital Gardens of America vs. Stratos Hyperscale — model and manuscript (v1.6)

Repository: https://github.com/bcjohnjr/Digital-Gardens-of-America-vs.-Stratos-Hyperscale
Author: Jonathan Karl Bily, Cloud Wash Laundry Corporation (jonathan@cloudwashlaundry.com)
Target journal: *Science* (AAAS), Research Article. The journal uses a subscription model with no article processing charge.

All files sit flat in one folder, with no sub-directories.

## Run order
```
pip install -r requirements.txt
python3 dga_fetch_wind.py                 # first time only: ERA5 weather, BPA, USGS (all 2010-2025)
python3 dga_fetch_wind.py --only v14      # v1.4 additions: BPA wind/load, USGS daily-MAXIMUM temperature, downstream flows
python3 dga_fetch_wind.py --only wtk --nrel-key KEY --nrel-email EMAIL   # optional: NREL WIND Toolkit at the six wind areas
python3 dga_model.py                      # about 12 minutes: daily heat LP (18 nodes, twice), dispatch, portfolio searches, river march
python3 dga_network.py                    # fibre backbone + Spectrum-XGS training simulation (seconds)
python3 dga_map.py                        # system map (Fig. 1)
python3 dga_figures.py                    # Figures 1-4 (composites) and supplementary panels
python3 dga_build_manuscript.py           # refills every number in the article, supplement and cover letter (needs pandoc + LibreOffice)
python3 test_dga_model.py                 # 17 tests (synthetic weather is used only to exercise the code)
```
**Data status in this release.** The included ERA5 and USGS files let the model run completely. Each input that is still missing has a stated fallback, and the outputs label it:
* no USGS daily-maximum temperature files -> daily mean + diel offset (0.5 C Columbia, 1.5 C Yakima);
* no BPA files -> no wind-shape validation and no BPA wind profile;
* no NREL WIND Toolkit files -> no site-level wind check.

`PENDING_DATA` appears only if the ERA5 weather files are absent; the model never makes up weather. The weather record omits the four leap days (96 hours), giving 140,160 hours.

## What changed in v1.6
* Heat rejection follows the order: dryers run empty, then closed in-river liquid-to-liquid exchangers (no withdrawal) within WAC limits, then dry coolers.
* Water is reported as two separate quantities: (a) freshwater drawn from supply and (b) river water evaporated in-stream. River evaporation follows each node's heat downstream to the Pacific.
* New: system map, fibre backbone and Spectrum-XGS frontier-training simulation.

## What changed in v1.5
* No heat pumps anywhere in DGA. Warm-water liquid cooling supplies 60 C directly to every use.
* Heat uses are sized by a daily linear program (scipy/HiGHS) to maximize delivered heat within documented market caps. The uses are: hot water (chloraminated), space heat, free and market greenhouses, free and market seafood, Asparagopsis raceways and drying (cattle supplement), discounted farm drying, lumber kilns, food-processing and pulp-mill preheat, manure digesters with leak detection, membrane distillation, and seasonal pit storage.
* New outcome ledgers compare DGA with Stratos on IT carbon, IT water consumption and host-community emissions (`community_carbon`, `it_water` and `net_claim` in dga_results.json).

## Files
| File | Role |
|---|---|
| dga_communities.csv | 18-node network from digitalgardens.us (Longview row inferred from network totals - please confirm) |
| dga_wind_sites.csv | candidate wind resource points (screening only) |
| dga_parameters.json | every input number; `src` = sourced, `asm` = author assumption |
| dga_fetch_wind.py | data download (Open-Meteo ERA5, BPA, USGS) |
| dga_model.py | model (power dispatch, river rules, community carbon ledger, IT water, net claim) |
| dga_thermal.py | v1.5 heat-use design: daily linear programme sizing every heat use and pit storage, no heat pumps |
| dga_node_heat_use.csv | heat delivered and rejected at each node |
| dga_node_rejection.csv | v1.6: rejection by path (empty dryers, in-river exchangers, dry coolers) and river evaporation by node |
| dga_network.py | v1.6: dedicated-fibre backbone, latency matrix, Spectrum-XGS vs off-the-shelf Ethernet training simulation |
| dga_map.py | v1.6: schematic system map (rivers, nodes, wind areas, fibre routes) |
| dga_fibre_routes.csv, dga_latency_matrix_ms.csv, dga_training_sim.csv, dga_network_results.json | network outputs |
| dga_figures.py / dga_build_manuscript.py | figures / documents |
| *_template.md | manuscript, supplement and cover-letter templates with {{TOKENS}} |
| LICENSE | MIT licence for the code (data keep their own terms) |
| dga_river_map.json | which USGS gauges set each node's river limit (hand-checked) |
| dga_era5_*.csv.gz, dga_usgs_*.csv, dga_fetch_log.json | downloaded weather and river data (2010-2025) |
| Low_Carbon_Cannabis_Certification_Mark.png, Digital_Gardens_and_Farms_Certification_Mark.png | certification marks supplied by the author |
| test_dga_model.py | tests |

## Licence
Choose the code licence (MIT suggested) and data licence before you make the repository public. ERA5 via Open-Meteo is CC BY 4.0. BPA and USGS data are U.S. federal public data.
