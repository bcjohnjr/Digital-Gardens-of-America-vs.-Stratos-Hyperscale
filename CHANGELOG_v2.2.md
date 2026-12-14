# v2.2 — response to the v2.1 referee report (13 December 2026)

Run order: `python dga_network.py`, `python run_v19.py`, `python training_v22.py`, `python latency_v22.py`,
`python figures_v22.py`; tests: `python -m pytest -q test_v22.py test_dga_model.py test_lifecycle_model.py
test_community_ledger.py test_timber_v19.py test_specialty_crops_v19.py`. If your Python blocks sibling imports
(PYTHONSAFEPATH), prefix `PYTHONPATH=.`. The v2.1 scripts (`training_v21.py`, `latency_v21.py`, `figures_v21.py`) and
their outputs are replaced and removed. `headline_v19.csv` (inference carbon and cost) is unchanged byte for byte.

## Changes

1. **Replica must fit inside a site (comment 1).** `replica_gpus()` = total params x 6 B x 1.3 / 288 GB = 2,518 GPUs for
   the 93T-parameter run. `placement()` keeps whole replicas per site: Bingen and North Bonneville (3,672 GPUs) are
   excluded and stay on inference; 18,075 GPUs are stranded by whole-replica packing; 1,349,648 GPUs in 536 replicas
   at 16 sites take part. The backbone ring runs over participating sites only.
2. **One GPU class (comment 1).** Compute (5 PFLOP/s FP8 dense) and memory (288 GB HBM3e) are both Blackwell Ultra
   (B300) class, applied to all three architectures as a common proxy (the Starmind AI1 reportedly uses Rubin).
3. **Fair campus comparator.** The single campus now pays its own in-campus gradient sync over 800 Gb/s scale-out NICs
   (90% efficiency), and Digital Gardens pays the same in-site sync plus the backbone. At the fleet-scaled batch the
   campus sync is hidden; at small batches it is not.
4. **Batch and backbone sensitivity (comments 2, 3).** `dga_training_sensitivity.csv`: global batch 16M, 64M, 128M,
   256M, 512M and the fleet-scaled 1.35B tokens x backbone 50, 100, 200, 409.6 Tb/s x overlap x network.
   All results are **computational throughput** (time to execute the FLOP budget), **not time to equal model
   quality**; statistical efficiency of very large batches is not modelled and would apply to every architecture.
5. **Orbital cut from topology (comment 4).** Mesh bisection = (links per satellite / 2) x sqrt(N) x link rate,
   with Starlink's published 3 links x 200 Gb/s as the central case (41 Tb/s for 19,047 satellites), and 1 and
   10 Tb/s links as sensitivities (207 and 2,070 Tb/s). Fixed-cut sensitivity now spans 1-1,000 Tb/s. Orbital DiLoCo
   is modelled the same way as terrestrial DiLoCo. Durations over 10 years are flagged "capacity unsuitable", not
   forecasts. Pipeline bubbles, checkpoint recovery, attrition interruptions, eclipse throttling and laser-terminal
   power and radiators remain unmodelled limitations, listed in every orbital row.
6. **Training-campaign footprint (comment 5).** `training_footprint_v22.csv`: facility electricity, operating and fixed
   carbon, useful heat, water and cost for each headline training configuration, from the matched-fleet annual
   inventories (operating terms at full-time use, fixed terms per day). Kept separate from the inference LCA.
7. **DiLoCo workers explicit (comment 6).** One worker per participating site: synchronous data parallel inside the
   site every inner step, compressed outer pseudo-gradient ring across sites every 10 or 100 steps. The old
   "84 workers of 16,384 GPUs" bookkeeping is removed.
8. **Latency (section 5).** Orbital access is split into direct terminal and via a ground gateway (+200 km of fibre).
   Correction: v2.1 counted four ground-space legs for a direct terminal; v2.2 counts two (up and down), so orbital
   round trips fall from 18.6 to 13.5 ms. Orbital rows do not vary by city because the geometry is assumed.
9. **Tests (section 2).** `test_v22.py` adds 8 tests: replica fit, hollow-core affects latency not training,
   Spectrum-XGS never slower, monotonic batch and backbone sensitivity, mesh-cut scaling, orbital link and DiLoCo
   monotonicity, footprint scaling, regional vs distant latency.
10. **Documentation (section 7).** CHANGELOG_v2.1.md said the 1e27 reference run had too few optimizer steps; it has
    ~607,654 at the fleet-scaled batch, so that sentence was wrong and is corrected there. `revised_manuscript.md` is the
    v1.9 Science text and is marked as superseded; the ES&T documents carry the v2.2 numbers.

## Not done, and why
* **BPA wind validation.** `dga_fetch_wind.py --only bpa` cannot reach transmission.bpa.gov from the build
  environment (proxy: no rule allows this host). It needs a run from a networked machine or the BPA files supplied.
* **Backbone networking inventory.** The $100/GPU-year network allowance ($137 M/yr for the fleet) has not been
  checked against a bill of materials for the 982-km dedicated backbone; no verified unit costs or embodied-emission
  factors for long-haul coherent optics were available, so none were invented. Stated as a limitation.
