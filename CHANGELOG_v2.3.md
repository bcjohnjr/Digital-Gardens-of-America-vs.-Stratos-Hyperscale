# v2.3 — response to the v2.2 referee report (13 December 2026)

Run order: `python dga_network.py`, `python run_v19.py`, `python training_v23.py`, `python latency_v23.py`,
`python figures_v23.py`; tests: `python -m pytest -q test_v23.py test_dga_model.py test_lifecycle_model.py
test_community_ledger.py test_timber_v19.py test_specialty_crops_v19.py` (60 tests). Prefix `PYTHONPATH=.` if your
Python blocks sibling imports. The v2.2 scripts and outputs are replaced. `headline_v19.csv` is unchanged byte for byte.

## Changes
1. **Training footprint accounting (4A).** `training_footprint_v23.csv` is labelled a *proportional inventory
   estimate*: energy-driven terms scale from the 85%-scheduled annual inventory to full-time use; it is not a
   re-dispatch of the renewable portfolio at continuous load. New `total_kt_co2e_upper_bound` supplies the extra
   full-time energy (17.6% above the scheduled inventory) at the model's matched-gas intensity (350 kg/MWh).
   DGA training carbon: 667-961 kt (central), 963-1,387 kt (upper bound); Stratos-type campus 2,643 kt.
2. **Costs split (4A).** `energy_cost_usd_billion` (MWh x levelized $/MWh: DGA 147.2, gas 54.2) scales with full-time
   operation; `fixed_cost_usd_billion` (capital, O&M, network, program) accrues per calendar day.
3. **Useful heat is demand-limited (4A).** The modelled delivered heat (9.93 TWh/yr; the hourly cascade serves every
   heat use in full) accrues per day of the campaign and no longer scales with compute: 2.77-3.98 TWh for DGA campaigns.
4. **Orbital water (4A).** `onboard_operational_water_m3` = 0; lifecycle freshwater (manufacture, propellant
   production, ground segment) is stated as not inventoried rather than zero.
5. **Memory sensitivity (4B).** The 6 B/param central case is specified: BF16 weights and gradients resident per
   replica; FP32 master weights and Adam moments fully sharded across data-parallel replicas (ZeRO-style distributed
   optimizer); ~2 B/param for buffers. `memory_sensitivity_v23.csv` adds 12 and 16 B/param (16 = unsharded
   mixed-precision Adam): replicas of 2,518 / 5,035 / 6,714 GPUs, 16 / 15 / 13 sites, 98.4% / 96.9% / 95.5% of the
   fleet; DGA conservative-overlap training 124.6 / 123.8 / 124.7 days; orbital DiLoCo (0.2 Tb/s links) 109 / 168 / 208 days.
6. **Orbital whole-replica accounting and injection limit (4D).** Only whole replicas count (satellites rounded down
   within the fleet). Orbital gradient sync is now limited by the slower of the idealized mesh bisection and each
   satellite's own laser injection capacity (links x link rate) -- the orbital analogue of the per-GPU NIC limit applied
   on the ground. With Starlink-class links (3 x 0.2 Tb/s) synchronous orbital training rises from 284 to 503 days;
   DiLoCo stays at 109 days; 1-Tb/s links give 139 days and 10-Tb/s links match the campus. Orbital training-campaign
   carbon is 0.44-2.03 Mt CO2e and cost $17.4-80.3 billion. Rows remain optimistic engineering bounds, not a routed
   simulation.
7. **Backbone bounds (5).** `backbone_bounds_v23.csv`: bill of quantities (982 km, 20 routes, 160 lit pairs, 10,240
   wavelengths, 20,480 coherent 800G transceivers, 6 inline amplifier huts) and break-even thresholds instead of
   invented prices: each 1% of DGA cost premium = $297 M/yr of extra backbone cost (premium reaches 15% at +$1.26 B/yr,
   20% at +$2.74 B/yr); each 1% of DGA carbon intensity = 21.4 kt CO2e/yr; erasing the advantage over gas would take
   6.17 Mt CO2e/yr. The existing allowance is $137 M/yr.
8. **Tests.** 3 new tests (memory monotonicity; orbital whole replicas, demand-limited heat, cost split and orbital
   water; backbone bounds). 60 pass.

## Still outstanding (need data this environment cannot download)
* **BPA wind validation** — transmission.bpa.gov is unreachable from the build environment. Needed: BPA historical
  wind generation (5-minute, 2007 onward) and installed capacity, to check the 1.7728 wind-speed calibration
  (ERA5 capacity factor 9.16% -> 32%).
* **River-temperature validation** — USGS daily-maximum water temperature (waterservices.usgs.gov) is likewise
  unreachable; the reach-specific thermal limits remain unvalidated against observed daily maxima.
