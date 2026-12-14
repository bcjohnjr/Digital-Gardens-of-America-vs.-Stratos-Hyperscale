# CHANGELOG v2.5: final technical corrections (referee report on v2.4)

## Corrections
1. **BPA wind profile capped at nameplate.** `dga_model._bpa_profile` now calls the new `bounded_rescale()`.
   - The function solves mean(min(m·s, 1)) = 0.32 for the multiplier m by bisection.
   - v2.4 multiplied the shape directly, which put 3.3% of hours above 100% (maximum 106%).
   - Effect: the re-optimized portfolio is unchanged (6 GW wind, 8 GW PV, 16 GWh storage).

   | | v2.4 (uncapped) | v2.5 (capped) |
   |---|---|---|
   | Portfolio cost | +12.1% | +12.0% ($3.254 → $3.644 billion/yr) |
   | DGA premium over Stratos | 12.09% | 12.08% (central 10.77%) |
   | Supply carbon | +2.9% | +2.8% (1.765 → 1.815 Mt/yr; 22.2% of gas) |
   | Central portfolio unserved on the BPA shape | 33.1 GWh | 32.4 GWh |

2. **Training water read from the model output.** `training_v23.footprints()` now reads DGA supply water and in-stream evaporation from `dga_results.json` (`it_water`). The hard-coded 1,475,000 m³/yr in `training_v23_parameters.json` is now only a fallback.
   - Campaign evaporation rises about 5%, for example 475,423 → 499,246 m³ (optimistic Spectrum-XGS case).
3. **River-temperature fallback bound.** Setting `DGA_RIVER_FALLBACK=1` re-runs the model with daily mean + diel offset on every reach and the same flow gauges. The result is `dga_results_river_fallback_v25.json`, with log `model_run_river_fallback_v25.log`.

   | | Fallback | Daily maxima |
   |---|---|---|
   | River heat rejection | 4.49 TWh/yr | 4.63 TWh/yr |
   | Dry coolers | 1.71 TWh/yr | 1.57 TWh/yr |
   | In-stream evaporation | 1.475 million m³/yr | 1.549 million m³/yr |
   | Headline | 1.765 Mt/yr | 1.765 Mt/yr |

   Observation coverage by reach is 8.1–99.7% (SI Table S33).
4. **Wind capacity-factor sensitivity on one basis.** `validation_v24.py` now writes `validation_wind_cf_sensitivity_v25.csv`, which covers ERA5 32%, BPA shape (capped), ERA5 28% and ERA5 24%.
   - At 24%: portfolio cost +21.5%, premium 13.1%, carbon 22.9% of gas.

## Manuscript and SI
- **Introduction:** new paragraph positioning the study against peer-reviewed environmental assessments:
  - Siddik et al. 2021, Environ. Res. Lett.
  - Xiao et al. 2025, Nat. Sustain.
  - Li et al. 2025, Commun. ACM

  References were renumbered (old 4–27 → 7–30), and SI "main ref." numbers were updated.
- **Methods:** now distinguishes validated wind timing from the 24-assumed 32% yield, and reports the 24% case, river coverage and the fallback bound.
- **Abstract:** adds the 55–64% training-emission reduction under the gas upper bound.
- **SI:**
  - S14 rewritten for the capped rescaling.
  - New Tables S32 (wind cases) and S33 (river coverage and fallback bound).
  - Tables S13 and S26 updated.

## Tests
`test_v24.py` gains three checks (bounded rescale, BPA profile ≤ 100%, training water from the model). 68 tests pass.
