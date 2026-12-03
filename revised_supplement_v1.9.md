---
title: "Supplementary Materials — Digital Gardens, Stratos and Starmind (v1.9)"
---

**Contents.** A1 functional unit and boundary; A2 life-cycle inventory; A3 cost and availability; A4 orbital power, thermal and mass model; A5 latency and training; A6 local heat and acoustic exposure; A7 community accounting; A8 reproducibility and open issues. The terrestrial methods and results follow below. The comparative ledgers supersede the original facility-only community subtraction. The final sections add four-year carbon harmonization, construction material and conditional wood storage, specialty crops and honey. Legacy terrestrial figures are retained as source-era results.

## A1. Functional unit and service equivalence

The comparator is one trillion accepted output inference tokens at a fixed hypothetical quality, context length, numerical precision, batch, latency target and model. No real inference benchmark is available for all three platforms. The normalized throughput of 1,000 equivalent tokens per GPU-second is an explicit author-model placeholder. Sensitivities of 250, 500, 1,000 and 2,000 are in `token_sensitivity.csv`. For an alternative common throughput multiply all base intensities by 1,000 divided by the new throughput. Platform-specific differences require recalculating fleet sizes, not just changing the labels.

Annual tokens = N × 0.85 × 0.90 × 8760 × 3600 × A × S × R × q, where N is installed GPU capacity, A is assumed usable path availability, S is age-averaged live hardware fraction, R is relative throughput per surviving GPU and q is the common token rate. The reference fleet contains 1,371,395 terrestrial GPUs. The terrestrial facility energy is 22.30077 TWh/year, IT energy 19.40167 TWh/year. The broader system serves 23.32470 TWh/year in the central dispatch and has a different carbon inventory. There is no separate training allocation in the inference denominator. Availability and paid utilization are scenario inputs and not measured. An equivalent GPU-second is not a GPU benchmark. At equal delivered output there is a small (0.4%) residual mismatch between ground systems' annual token totals; division by each system's own tokens removes it. No credit for failed or rejected tokens is taken.

Table S1. Central service-equivalent results (USD 2026 scenario dollars).

| Metric | DGA | Stratos-type | SpaceXAI |
|---|---:|---:|---:|
| Facility operating inventory (Mt/year) | 1.688 | 7.806 | — |
| Quantified screening inventory (Mt/year) | 2.137 | 8.271 | 1.486 |
| Four-year allocated inventory (Mt) | 8.550 | 33.084 | 5.945 |
| Annual tokens (10^15^) | 33.052 | 32.920 | 33.052 |
| t CO₂e / trillion tokens | 64.7 | 251.2 | 45.0 |
| Cost / trillion tokens (million USD) | 0.996 | 0.899 | 1.814 |
| Illustrative price / million tokens, 20% margin | 1.25 | 1.12 | 2.27 |
| Assumed path availability (%) | 99.9 | 99.5 | 97.0 |
| Mean live hardware fraction (%) | 100 | 100 | 83.3 |

## A2. Life-cycle accounting and uncertainty

All quantities are allocated annually before normalization. The four-year central cohort's allocated total is the sum of four annualized inventories. Infrastructure with longer life is not discarded after four years; only its attributable service share is charged to the functional unit. The orbital fleet has no recovery credit and all hardware and noncompute satellite manufacture is charged over a uniform four-year life in all headline scenarios. No additional abandonment penalty is added to already counted manufacturing; doing so would double count. Loss of capacity reduces the denominator. The nominal entire retirement mass is tracked irrespective of whether it successfully deorbits; emissions upon reentry assume eventual complete retirement and oxidation at the modeled fraction. Persistent debris, partial survival, collision fragments and delayed reentry require separate fate models. Neither the atmospheric fate nor the supplier inventory is known.

Table S2. Central lifecycle component allocation, t CO₂e per trillion equivalent tokens (rounded).

| Component | DGA | Stratos-type | Orbital |
|---|---:|---:|---:|
| Operating energy | 51.068 | 237.136 | 4.993 |
| Compute hardware | 10.373 | 10.415 | 12.825 |
| Infrastructure / satellite manufacture | 1.359 | 1.820 | 6.203 |
| Rocket deployment | 0.000 | 0.000 | 20.459 |
| Ground network / gateways | 0.830 | 0.833 | 0.356 |
| Direct reentry CO₂ proxy | 0.000 | 0.000 | 0.115 |
| Other end-of-life | 1.037 | 1.041 | 0.018 |
| **Total** | 64.668 | 251.245 | 44.969 |

Ground compute manufacturing assumes 1 t CO₂e/GPU (including allocated server components), 0.1 t/GPU at disposal, a facility proxy of 0.3 t/kW over 20 years, gas plant 0.15 t/kW over 30 years and ground-network manufacture 0.02 t/GPU-year. These are exploratory values, not verified cradle-to-grave product declarations. The DGA power inventory already includes embodied generation/storage, imports and fuels; facility construction is a separate nonpower shell proxy. Matched Stratos uses the retained combustion/methane intensity plus construction proxies; additional upstream nonmethane fuels, grid networks and detailed water infrastructure are not comprehensively inventoried. Orbital noncompute construction is 15 kg CO₂e/kg for mass excluding the 1.2-t compute module. Orbital ground energy assumes 2 kW per satellite and 0.4 kg CO₂e/kWh; gateway/network embodied allocation is 0.5 t/satellite-year, disposal support 0.1 t/satellite. Dedicated launch-site electricity and Starlink relay allocation require audited values; this is a partial inventory with broad coverage, not a verified full LCA.

Launch allocation: methane consumed × 44/16 gives stoichiometric CO₂, with an upstream factor of 0.5 kg CO₂e/kg; oxygen production is 4.6 million kg × 0.2 kWh/kg × 0.4 kg/kWh = 368 t/flight; allocated reusable vehicle and pad manufacture/refurbishment is 300 t/flight. Central methane is 1,278 t per flight based on the 2026 ICEF roadmap (main ref. 14); favorable/stress use 800/3,000 t. This produces 3,514.5 t direct CO₂ and 4,821.5 t CO₂e including the assumed supply chain and allocated rocket construction per central flight. The separate peer-reviewed 2,830-t direct estimate (main ref. 13) would reduce the central footprint by about 2.9 t/trillion if substituted, not by an additional credit. Real reusable launch losses, manufacturing, refurbishment, payload adapters, launch fuel variability and failed flights need inventory data. The launch price in the cost model covers deployment; no separate duplicate launch cost is added.

For nominal reentry, 5% of retired mass is assumed oxidizable carbon, converted to CO₂ using 44/12. This is a conservative screening placeholder for direct carbon oxidation rather than evidence of actual carbon content. The aluminum mass screen assumes 30% aluminum, 32% oxidation and molar mass ratio 102/54 for Al₂O₃. At 20,733 t/year retired mass, this yields about 3,760 t/year nominal oxide (not a measured atmospheric burden); the 32% parameter follows the example in Ferreira et al. (main ref. 9), whose small-satellite model cannot be assumed transferable. Carbon oxidation gives 3,801 t CO₂/year. Black carbon, water vapor, NOx, metallic aerosols, ozone and climate chemistry are not equivalent to this CO₂ estimate and have no assigned 100-year GWP here. The difference between the DGA and central orbit ledger is 19.7 t/trillion or approximately 0.651 Mt/year at common service. A characterized additional orbital burden above that threshold would reverse the ranking; lower burden would preserve the central quantified ranking. With a uniform four-year life, the stress case is 215.4 t/trillion, below the gas comparator in the quantified inventory; uncharacterized atmospheric effects remain excluded. No claim is made that DGA has the lowest carbon footprint in all scenarios.

## A3. Cost, utilization, upgrade and reliability

Table S3. Orbital scenarios (joint parameter combinations, not confidence intervals).

| Input | Favorable | Central | Stress |
|---|---:|---:|---:|
| Launch cost USD/kg | 50 | 500 | 1,500 |
| Usable payload t/flight | 200 | 150 | 100 |
| Replacement life years | 4 | 4 | 4 |
| Annual attrition | 2% | 9% | 15% |
| Usable path availability | 99.5% | 97% | 90% |
| Relative useful throughput | 1.50 | 1.00 | 0.75 |
| Eclipse fraction | 0 | 0 | 35% |
| t CO₂e/trillion | 19.7 | 45.0 | 215.4 |
| Million USD/trillion | 0.829 | 1.814 | 5.100 |

For hazard λ = −ln(1−f), where f is the annual attrition fraction, the survival at age t is exp(−λt) and the cohort's mean surviving fraction over L years is (1−exp(−λL))/(λL). At f=9%, L=4, mean survival = 83.30%; end-of-life survival = 68.57%. For a synchronized cohort, capacity at year four is below average; constant customer output requires staggered ages, spare capacity, preemptive refresh or validated demand shaping. No on-orbit repair or component reuse is assumed. The terrestrial hardware failure allowance is implicit in planned service availability and O&M; this simplified treatment needs field MTBF and MTTR. Power adequacy and workload availability are distinct. Annual downtime for a path availability A is 8760(1−A) hours. No correlated failure, terrestrial grid outage, fibre break, gateway weather, handover, cyber event, eclipse error, radiation upset or collision simulation has been run.

Annualized capital = principal × r/[1−(1+r)^−L], with 7% discount rate. The assumed common GPU rack costs $4 million per 72 GPUs; ground hardware O&M 3% of purchase annually, ground network $100/GPU-year. DGA cost includes its retained full service and community ledger ($9.034 billion annual cost minus $1.018 billion noncompute sales), plus common compute hardware capital/operation and network. Gas uses the same assumed data-center shell capital and O&M, common hardware and network and $54.21/MWh matched facility electricity (includes modeled gas plant annuity, fuel and O&M). Orbital adds $2 million bus per satellite, launch mass × unit price, 3% annual vehicle O&M, $50,000/year per satellite allocated ground gateway provision. A separate $50,000 gateway price does not establish a true bandwidth contract; actual Internet transport, application model-development, staff, data-egress, insurance, tax and licensing are not completely inventoried. The 20% gross margin price is cost/0.8, not cost × 1.2. The DGA program alone has $1.252 billion annual gross cost ($0.136 per reference equivalent GPU-hour); its original financing gap at stated colocation prices is $4.358 billion ($0.475 per reference GPU-hour). Those are not additional premiums to the revised cost, which already carries net program costs. At central assumptions orbital nonlaunch cost already exceeds the terrestrial alternatives. Assumptions of a four-year refresh are not statements about actual SpaceX or GPU service life.

## A4. Orbital thermal and solar design

At average compute P=175 kW and auxiliary fraction 0.10, electrical heat Q=192.5 kW. Net radiant heat flux on a two-sided panel = 2(εσT⁴−q_abs), where σ=5.670374419×10⁻⁸ W/m²/K⁴, ε=0.9×0.8 at end of life, T=340 K and q_abs=110 W/m² per face. Physical panel area = Q/net flux = 220.97 m²; mean peak Q=275 kW yields 315.67 m². This presumes sufficient coolant flow, view factor, panel orientation and temperature uniformity. A one-sided panel doubles area; colder radiator, reduced emissivity or increased incident heating increase area. The heat sink is radiation to space, not vacuum conduction. Micrometeoroid damage, pump redundancy, gradients, thermal cycling, sunlight and Earth IR/albedo must be engineered explicitly. No credit is taken for direct radiation to Earth as useful terrestrial heat.

For eclipse fraction e and battery round-trip η, beginning-of-life array yield D=250 W/m², EOL fraction 0.85, area = Q×[(1−e)+e/η]/[(1−e)D×0.85]. Battery energy = Q×e×1.58 h/(0.8 depth of discharge × 0.95 discharge efficiency). The no-eclipse result is 906 m² and 226.47 kW beginning-of-life nameplate; at e=0.35, 1,448 m² and 140.07 kWh. At sustained 250 kW compute in continuous sun the array would require about 1,294 m², and radiators 316 m²; the mean-power case assumes throttling/buffering for transient peaks. Continuous sun is conditional on orbit and season; 35% eclipse is a sensitivity, not a claim about all low-inclination orbits.

The mass is the greater of a 75 kW peak/t screening lower bound and component sum: solar 1.5 kg/m², radiator 3 kg/m², compute 1,200 kg, bus 300 kg, batteries 150 Wh/kg. Solar and thermal structure masses are uncertain and may exclude extra shielding, propellant and packaging. Result 3.522 t sunny or 5.268 t eclipsed. Central fleet 23,549 modules, 21.33 km² of solar and 5.20 km² physical radiators; 82,933 t initial fleet mass, 42 satellites per 150-t flight by mass alone, 561 initial flights. Replacement is 561/4 = 140.25 flights/year; actual launches are integer and staggered. A launch-volume constraint or failed launch raises this figure. Extrapolation to one million of these modules (not a prediction) gives ~23,810 initial flights and ~5,953 annual replacement flights, 0.880 Mt annual retired hardware and 906 km² solar array. The authorization is a ceiling, not an actual procurement schedule.

## A5. Latency and model training

Propagation in fibre uses 200,000 km/s, vacuum 299,792 km/s. One round trip over 50, 1,000 and 3,000 km one-way fibre is 0.5, 10 and 30 ms, respectively. Gateway uplink and downlink at zenith are at least 2h/c; if there is another complete ground-space leg pair, 4h/c. `orbital_latency.csv` gives 500, 550, 1,002 km, optional 1,000/5,000 km extra round-trip optical path and both leg counts. At 550 km and 1,000 km extra optical round trip: 7.0 ms for two ground-space legs and 10.7 ms for four; queue, gateway, slant paths, terminal access, routing and packet handling not included. Time to first token = network time + queue + prompt prefill + first decode; intertoken latency depends principally on workload and scheduling. There is no measured end-to-end benchmark for these proposed systems.

Retained network topology is 982 km route length, 563 km primary, internal maximum one-way latency 2.22 ms, effective configured fibre bottleneck 409.6 Tb/s. The distributed training simulation in the terrestrial methods below assumes 2T parameters, 64 million tokens global batch, 200B active parameters, 1e27 FLOP, 5 PFLOP/s theoretical per GPU and MFU 35%. Ideal compute time = FLOP/(N×5e15×0.35) = 4.82 days. Step compute = 6×active parameters×batch/(N×peak×MFU) = 0.032 s; full-vector collective time proxy = 2×P×2 bytes×8/B + 4 ms. B is aggregate effective cut bandwidth, not the advertised capacity of one link. Exposed communication is max(0, collective time − 0.5×step compute). Efficiency = compute/(compute+exposed). With B=100 Tb/s, synchronous efficiency is 4.85% and time ~99 days; at 0.1 Tb/s efficiency ~0.005%. This deliberately pessimistic full-vector stress screen is not a lower bound for optimized expert parallelism or hierarchical collectives. For outer sync every K=10/100/1,000 steps, assume 1 byte/parameter and 1,000 local tokens/GPU per step; no-overlap efficiency = K×local compute/(K×local compute+outer communication). It can approach unity, but output equivalence, convergence, memory, expert routing and numerical stability are untested. The ground network's original synchronous ring simulation is a different topology-specific proxy; cross-platform efficiency figures are illustrative, not controlled workload benchmarks. See `orbital_training.csv` and original `dga_training_sim.csv`.

## A6. Community heat and noise

**Thermal screen.** All facility input becomes heat locally or in a receiving medium, apart from tiny exported information energy. At steady load, gas generation Q_total=P_electric/η (assuming all electricity used in the campus and all fuel enthalpy contributes to the local control-volume heat). Stratos matched annual-average Q=22.30077 TWh/8760/0.57=4.466 GW; 7.5/9 GW nameplate full load yields 13.16/15.79 GW. At 85% load those are 11.18/13.42 GW. The latter full-build thermal magnitude agrees with Davies's reported approximately 16 GW. DGA total facility heat =22.30 TWh/year, of which 9.79 TWh useful, 4.49 TWh river, 8.01 TWh direct air (5.575 unrecoverable air-side, 0.726 dryers, 1.709 dry coolers). Some modeled heat pathways originate in rounded daily series; totals agree to rounding. Direct air at Vancouver, the largest node, is 278.46 MW annual average. Thermal discharge from community uses and renewable backup generation is not included in this immediate facility plume; both require spatial accounting.

Box plume ΔT=Q/(ρc_p U H W), air density 1.2 kg/m³, c_p 1005 J/kg/K, U wind, H mixing depth, W effective cross-plume width. Stratos W=10 km, DGA largest W=2 km. All input heat is assumed sensible in the model control volume; no radiative/latent partition, land-use baseline or topographic trapping is resolved. Day U=3 m/s,H=500 m; night U=1,H=100; strong inversion U=0.5,H=50. This last case can generate implausibly large temperatures because feedback, buoyancy and finite atmospheric capacity are absent; it is a sensitivity warning, not a prediction. A 16°F rise for full 9-GW Stratos would correspond to U×H≈147 m²/s for W=10 km, illustrating why a claimed exact temperature is meteorology-dependent. Published preliminary range 2–5°F daytime, 8–12°F nighttime (main ref. 18) is contextual, not a validation target. A receptor CFD/WRF model with site meteorology, terrain, cooling exhaust elevation and background temperature is necessary. River surface evaporation and thermal ecology are accounted separately in the terrestrial materials below, not assumed harmless.

**Acoustics.** For equivalent hemispherical compact sources, receiver source-only LAeq = Lw,A + 10log10(P_MW/100) − 10log10(2πr²). Multiple sources and operating fractions combine in energy: Lw,eq=10log10(sum f_i×10^(Lw,i/10)). Assumed source strengths per 100 MW: DGA pumps 103 dBA Lw always, air rejection fans/dryers 115 dBA Lw at 35% duty, backup 125 dBA Lw at 5%; Stratos cooling 120 dBA Lw and gas 125 dBA Lw continuously. Duty fractions are not measured and are not inferred from heat-energy fractions; they are illustrative acoustic assumptions. These aggregated values are not manufacturer data; changing a source power by ±10 dB changes that source contribution correspondingly. The model omits directional source geometry, terrain, ground absorption, atmospheric attenuation, sound barriers, building enclosure, tonal corrections, octave bands and background. At short distance relative to the campus footprint, compact-source assumptions are especially unreliable. The 1-km estimates are therefore equivalent-source examples and not predictions at houses or property lines. For DGA, maximum simultaneous modeled plant operation increases the mean-node level from 48.8 to 59.7 dBA and largest node 56.1 to 66.9 dBA at 1 km. Even silent passive submerged exchangers require circulation pumps and may affect aquatic acoustics. Site studies must measure dBA, dBC or octave-band low-frequency components and background, day/night, actual setbacks and local standards.

Rocket launch: measured Flight 5 at 10 km peak OASPL ~125.2 dB unweighted, A-weighted SEL approximately 110–115 dBA s from Fig. 5 of Gee et al. (main ref. 20). We use 105/115/125 dBA SEL scenarios; the upper case is a stress assumption. For N launches/year at a receptor, LAeq,year = SEL + 10log10(N/(365×86400)); DNL adds 10log10(1+9f_night), using 10% night launches. At central 140.25 launches/year and 115 dBA SEL: 61.5 dBA LAeq, 64.3 DNL at 10 km for one equally used launch location; four sites give 55.5/58.2, ten 51.5/54.3. Favorable/stress fleet cadences are in `launch_noise_screen.csv`. These are launch-only, assuming independent identical events; landing, reentry, booster booms, background and meteorology are omitted. At a fixed receptor the real cadence depends on permitted pads, trajectories and local geography; no population-exposure or health-risk estimate is inferred. Actual unweighted maximum cannot be directly compared with annual dBA. The ground acoustic and orbital acoustic metrics have different temporal signatures, so peak and equivalent exposure should be published together. No claim of zero noise on Earth is made for space compute.

## A7. Community and certification ledger

the terrestrial materials below preserve the full benefit, workforce, financing, water, carbon, land-use, renewable fuel, heat cascade, digesters, *Asparagopsis*, Low Carbon Cannabis, recovery employment and housing, and animal shelter analysis. These are modeled prospective programs, not delivered benefits. The original source reports 3.366 Mt/year avoided emissions, including 0.974 Mt/yr uncertain seaweed reductions. The facility-only subtraction is superseded by the separate consequential screen below; do not deduct avoided emissions from product footprints or imply removal. Community benefits are not cost-free: gross free-service budget $1.252 billion/year, modeled in-kind value $1.014 billion/year and old tariff shortfall $4.358 billion/year. The original supply-water comparison excludes 1.475 million m³/year forced river evaporation; both quantities are disclosed. The gas comparator has 4,850 reported jobs at full campus scale, not equal workload; DGA has modeled 2,652 jobs over 18 communities. No comparable audited benefit ledger for orbital ground support or Stratos has been found; absence of documentation is not proof of no benefits. No social welfare score combines unrelated goods, health exposures and costs into a single number.

## A8. Reproducibility and submission readiness

In the flat code directory, `python lifecycle_model.py` rebuilds `orbital_results.json` and the new CSVs and the v1.7 community, workload and orbital sensitivity ledgers and `lifecycle_results.json` from the supplied terrestrial model results and JSON inputs. `python lifecycle_figures.py` produces four figures in vector PDF, 600-dpi TIFF and preview PNG. `python -m unittest test_lifecycle_model test_community_ledger` tests the additional calculations. `python dga_model.py` and `python dga_network.py` regenerate the original model and network output (long-running full weather solve), and the original source templates and data are retained. The complete historical input package is preserved as the original material, not claimed to be independently validated. The new manuscript and this supplement are also stored in the repository as editable Markdown. See `README_THREE_ARCHITECTURES.md` for exact order and limitations. The release is supplied with a flat SHA-256 manifest. The archived release identifier is not assigned here.

**Priority evidence gaps:** matched accepted-token benchmark and service quality; vendor bills of materials and product declarations; real launch inventory and reuse lifetime; satellite performance, power, radiator and packaging; deorbit success and atmospheric chemistry; gateway/relay network and cost; actual acoustic sound-power spectra, setback maps and weather; local meteorology and plume dispersion; BPA and river observation coverage; model and source validation for certification and community credits. These are material limitations, not caveats to hide from reviewers. References 1–20 in the main manuscript support the new context; the original extensive bibliography is retained in the terrestrial references below.

## A9. Consequential service-expansion comparison and sensitivity

Define a common reference for the noncompute services (household, farm and industry) that the three architectures are compared against. In a reference-subtracted system-expansion comparison, the two non-DGA architectures retain their compute inventories if those community services are unchanged. DGA includes 1.765407 Mt/year energy for the broader service system plus 0.449487 Mt/year compute hardware, infrastructure, network and disposal. Its gross total is 2.214894 Mt/year. The net scenario = gross + E_add − realized fraction × reported credit. Divide by 33,051.874 trillion tokens/year (at the original illustrative throughput). The product inventory in Fig. 1A is not altered. GHG Protocol Product Standard requires separate reporting of avoided emissions (main ref. 8).

Table S4. Separate consequential comparison at full assumed uptake, E_add=0.

| DGA credit case | Credit Mt/year | Net Mt/year | t CO₂e/trillion |
|---|---:|---:|---:|
| full reported credit | 3.366 | -1.151 | -34.8 |
| exclude financed credits | 2.726 | -0.511 | -15.5 |
| exclude Asparagopsis | 2.392 | -0.178 | -5.4 |
| exclude financed and Asparagopsis | 1.752 | 0.463 | 14.0 |
| no credit | 0.000 | 2.215 | 67.0 |

The full-credit case is not a completed life-cycle inventory. The reported credits are net of some energy inputs (EV charging, produce lighting, RAS, seaweed and cannabis) that are also in the broader electricity ledger. The calculation deliberately does not add them back without a service-by-service reconciliation. The original model also includes selected production/feed factors inside credits, so new capital inventories must avoid double counting. E_add is a transparent residual scenario (0, 0.1, 0.25, 0.5, 1 Mt/year), not a measured inventory. It must ultimately cover incremental uncounted heat-network, greenhouse, RAS, vehicle, raceway, digester and other manufacturing/retirement emissions, net of any overlap. Realization fractions 50%, 75%, 100% are not probabilities. Full-credit zero crossing is 65.8% realization at E_add=0; without seaweed 92.6%. At full uptake, E_add=0.25 Mt/year reverses the no-seaweed negative result. At fixed reported credits the four-year favorable orbital case (19.7 t/trillion) is about 5.7 t/trillion above the most restrictive DGA case, so additional net emissions of about 0.188 Mt/year can reverse that ordering. No regional carbon-neutrality claim follows.

The excluded financed credits are EVs/charging, hybrid/fuel subsidies and free biogas (0.640 Mt/year). Remaining credits are heat-enabled or other linked program measures, not all physically dependent on waste heat: manure capture and cattle adoption have separate causal requirements. A central gas or orbital operator could finance the same measures; if so, add their incremental emissions and benefits symmetrically. A central gas facility also has more available heat but needs feasible colocated demand and distribution. The baseline must document spatially distinct farm catchments, current household/industrial inventories, additionality and displacement. 850,000 cattle are modeled from supply capacity, not documented uptake. The original enteric-reduction sensitivity gives 2.95–4.06 Mt total credit. Produce, seafood and cannabis displacement assumptions are preserved in the terrestrial methods; verify actual marginal supply, additionality and regulatory acceptance before crediting. The 5.17 t/resident ratio includes regional agriculture, not just households.

Table S5. Reported modeled credit components (Mt CO₂e/year).

| Measure | Mt/year |
|---|---:|
| free hot water (displaces gas/electric water heaters) | 0.1813 |
| space heat on the loop (displaces furnaces/electric heat) | 0.3513 |
| free + market produce (vs imported / gas greenhouse) | 0.1836 |
| free + market seafood (vs U.S. supply mix) | 0.1979 |
| Asparagopsis cattle supplement (enteric CH4) | 0.9736 |
| manure digesters with leak detection (storage CH4) | 0.1199 |
| free biogas to residents (displaces fossil gas) | 0.0494 |
| discounted farm drying (displaces propane/gas kilns) | 0.1169 |
| lumber kilns (fossil share) | 0.0331 |
| food-processing preheat (displaces gas boilers) | 0.2421 |
| pulp-mill preheat (fossil share) | 0.0574 |
| free EVs + free charging (net of charging emissions) | 0.3643 |
| free hybrids + subsidised renewable fuel | 0.2268 |
| Low Carbon Cannabis (vs U.S. indoor, low end) | 0.2687 |

## A10. Workload and orbital sensitivity

Nebius MLPerf v5.1 entry 5.1-0073 (Llama 3.1 405B Server, HGX B200, eight GPUs) reports 1,280 output tokens/s, or 160 per GPU. Using this anchor as a common normalization, not a measured B300/Rubin result, multiplies all 1,000-token proxy values by 6.25. At fixed service power and occupancy, attributional DGA/Stratos/central orbital become 404.2/1,570.1/281.1 t/trillion, and DGA full-credit consequential becomes −217.7. Ratios remain invariant. A matched workload, precision, context, batch, accuracy, time to first token and output latency benchmark is still required.

For the orbital electricity sensitivity, apply a common supply-factor rule to auxiliary electricity (ground gateway and liquid oxygen manufacture): use actual procurement intensity where known, otherwise scenarios 0.075688, 0.4, 0.7 kg CO₂e/kWh. Terrestrial generation is modeled separately by technology, not assigned the same grid factor. Noncompute spacecraft manufacturing varies independently across 15, 30, 60 and 100 kg CO₂e/kg. These are assumption ranges, not space-grade LCA data. Relative throughput multiplier 0.8/1.0 at fixed fleet captures radiation, derating and error overhead as a scenario; matching the target then requires proportionally greater capacity, ignoring integer rounding. Failures are not replaced inside a cohort; the attrition denominator and upfront overbuild are both modeled, with early retired-object reentry timing not separately resolved. No repair or in-cycle replenishment is assumed. The CSVs provide all combinations.

At matched DGA output the cost premium versus gas is approximately $3.20 billion/year. The full-credit reference-subtracted reduction is 9.45 Mt/year, giving about $339/t CO₂e; program capital uncertainty and baseline realization change that ratio. This is not a market carbon-credit price.

![Fig. S1. Host-environment screening. Illustrative plume temperature rise; terrestrial source-only LAeq; launch-only DNL; DGA heat pathways. No receptor forecasts.](Fig4_community_exposure.png){width=95%}


# Terrestrial methods and tables

The following retained terrestrial material uses the original study assumptions. Wherever a legacy facility-only net subtraction or carbon-reducing mark threshold appears, the v1.7 consequential ledger above supersedes it; none is a product-footprint or certification claim.

Jonathan Karl Bily · Cloud Wash Laundry Corporation · jonathan@cloudwashlaundry.com · DGA-STRATOS-v1.6 · hourly status: RUN 2010-2025, 140160 h

**Contents:** Terrestrial materials and methods, network and parameter tables, gas and budget ledgers, river and heat analyses, community carbon and water, training, rejection order, workforce and adequacy figures, recovery and shelter programs, certification standards, chronology, limitations and reproduction.

# S1. Materials and Methods

**S1.1 Data.** `dga_fetch_wind.py` retrieves the following series for 2010–2025:

- **ERA5 weather** (Open-Meteo archive API, `models=era5`): hourly 100-m and 10-m wind speed, 100-m wind direction, 2-m temperature and global horizontal irradiance, at the 18 nodes and six candidate wind areas (Columbia Hills/Goldendale, Horse Heaven Hills, Rattlesnake Hills, Kittitas Valley, a Lower Columbia ridge, and the west Columbia Gorge).
- **BPA balancing-authority data:** wind generation and total load, resampled to hourly.
- **USGS river data:** daily discharge (00060) and water temperature (00010). Stations are found by bounding-box discovery around each node, with known Columbia, Cowlitz and Yakima stations as fall-backs.

Every request is logged in `dga_fetch_log.json`. The wind-area coordinates are resource points for screening, not sites with land rights.

**S1.2 Wind and solar.** ERA5 100-m speeds are first multiplied by a uniform factor β = 1.77 (raw fleet capacity factor 9.2%), chosen by bisection so that the weighted fleet reproduces the 32% capacity factor of the Northwest wind fleet; β = 1.62 gives the 28% sensitivity. Hub-height speed is v~120~ = v~100~ × (120/100)^α^, where α = ln(v~100~/v~10~) / ln 10, clipped to 0.05–0.40. A generic 8-MW curve applies (cut-in 3 m/s, rated 11.5 m/s, cut-out 25 m/s), less 12% for wake, availability and electrical losses. Wind capacity is split among the six areas in proportion to their area caps (7 GW in total). Solar capacity is split 70% to the Yakima Basin and Tri-Cities nodes and 30% to the western nodes, each share in proportion to node MW. PV output is CF = G/1000 × 1.10 × 0.84 × [1 − 0.0035 (T~cell~ − 25)], with T~cell~ = T~air~ + 0.03G.

**S1.3 Loads.** Each facility draws 85% of its listed MW. There are no heat pumps anywhere in DGA (v1.5), so heat services draw no electricity. Dry-cooler fans (0.02 kWh per kWh of rejected heat) follow the daily rejected heat from the heat model (S1.4). RAS (9.59 kWh/kg), greenhouse lighting (20 kWh/m^2^), *Asparagopsis* pumping and aeration (1.5 kWh/kg dry weight) and cannabis electricity are flat, scaled to the sizes the heat model selects. EV charging is placed mainly between 10:00 and 16:00 Pacific time.

**S1.4 Heat-use design without heat pumps (dga_thermal.py).** Warm-water direct liquid cooling returns 60 °C water from 75% of facility energy; the cascade returns at about 30 °C. Every use is fed directly from this loop through plate heat exchangers; no use is boosted. Daily demand shapes come from each node's ERA5 temperature (heating-degree days, base 18 °C): hot water 85% flat; space heat fully degree-day; greenhouses 25% flat; seafood 70% flat; *Asparagopsis* raceways (held at ~22 °C) plus drying 40% flat; discounted farm drying May–October, peaking in the August–September hop harvest; kilns, food-processing preheat and distillation flat.

*Caps.* Each use has a network-wide cap (Table S8), set as follows:

- Location-bound uses are assigned to their host nodes. Farm drying is 70% in the Yakima Basin and 30% at the Tri-Cities. Food-processing preheat is 60% at the Tri-Cities and 40% in the Yakima Basin. Lumber kilns are in Cowlitz County. Pulp-mill preheat is 70% Longview and 30% Camas. Manure digesters are in the Yakima Basin.
- Free services are assigned by population.
- Market greenhouses, market seafood and *Asparagopsis* are distributed in proportion to each node's annual surplus after the other uses.

*Optimization.* For each node a linear program over all 140,160 hours, aggregated to days, chooses:

- daily heat delivered to each use;
- the size of each elastic use, up to its cap;
- daily charge, discharge and level of a pit thermal store (34.8 kWh/m^3^ for 60→30 °C; 10% annual loss; US$33/m^3^ (*23*), annualized over 30 years at 7%, so it is built only where the heat it moves is worth more than it costs at US$60/MWh);
- daily rejection.

Must-serve uses (free hot water, connected space heat, free-food greenhouses, free seafood, cannabis, digesters, distillation) are met every day or drawn from a heavily penalized back-up boiler, which was never used. Each elastic use must receive at least 95% of its annual demand, so nothing is oversized. The objective is to maximize delivered heat, less the store's cost. HiGHS solves each node in seconds.

*Asparagopsis.* The market is half of the region's confined dairy and feedlot cattle. That is 500,000 head in Washington (all cattle 1.12 million on 1 January 2025 (*24*)) plus an assumed 1.2 million in Oregon and Idaho. Each animal eats 18 kg of dry matter a day, dosed at 0.25% (*25*). Raceways yield an assumed 8 g dry weight per m^2^ per day and need 400 kWh~th~/m^2^ a year. Drying removes 7.3 t of water per t of dry seaweed at 1.1 MWh~th~/t. The raceways take nutrient-rich effluent from the marine seafood farms. At 4% tissue nitrogen they remove about 0.56 t of N per 1,000 t of seaweed, so they scrub roughly half of the farms' nitrogen; the rest is denitrified. The seaweed water is separate from chloraminated potable water.

*Manure digesters.* 75,000 Lower Yakima Valley dairy cows (assumption) are modeled with daily scraping or flush collection into covered digesters heated from the loop. Each cow avoids 70 kg CH~4~ a year from storage at 80% capture (*26*). Gas tightness is maintained by continuous fence-line methane sensors, quarterly optical gas imaging and drone surveys, and 24-hour repair; residual leakage is 1% of produced methane. The 2026 UC Riverside study shows that a single large leak can erase a digester's benefit (*26*). Upgraded biomethane (3.3 MWh per cow per year) is delivered free to residents through the existing gas network.

*Rejection (v1.6; Table S11).* Heat the uses cannot take is rejected daily, in this order:

1. **Dryers run empty.** The dryers installed for farm drying, lumber kilns and seaweed drying (204 MW in total, sized to their peak drying duty) blow loop-heated air through an empty chamber whenever they are idle. This uses no water and needs about 0.025 kWh of fan power per kWh. The peak rejection need is 1,389 MW, so dryers sized for drying cannot carry it alone. A five-fold oversize is tested.
2. **Closed in-river liquid-to-liquid exchangers.** Plate or tube bundles on the riverbed at each node, or at the end of the 2–3-km return pipes for Kelso, Woodland and Ridgefield, carry loop water; no river water is pumped or withdrawn. They are limited to each node's daily allowance under WAC 173-201A-602 (below) and are closed when the river is at its criterion. Peak duty is 1,224 MW. At U = 500 W m^-2^ K^-1^ and a 12-K mean temperature difference this needs about 20 ha of exchanger surface, with anti-fouling design for invasive mussels and fish-safe approach velocities.
3. **Dry coolers.** These carry the rest, mainly on summer days when the rivers are closed. At 60 °C supply they can reject heat in every hour of Washington's climate without water.

*Does a riverbed outfall prevent evaporation?* No. Warm water is buoyant and mixes upward, and the added heat can leave the river only through its surface, by evaporation, conduction and long-wave radiation, or by being carried to the sea. A deep outfall lowers the near-field temperature but not the total heat to be lost. We therefore follow the heat downstream. Surface exchange is linearized, K = 4εσT^3^ + f(U)(de~s~/dT + γ) with f(U) = 9.2 + 0.46U^2^ W m^-2^ mb^-1^ at U = 3 m/s. The latent share f(U)·de~s~/dT ÷ K is about 0.45–0.55. The excess heat decays with time constant τ = ρc~p~h/K. The share dissipated before the Pacific is 1 − exp(−t/τ), using the travel times and mean depths in Table S15:

- 19% at Vancouver;
- 55% at the Tri-Cities;
- 100% on the shallow Yakima.

Water temperature is approximated by the 30-day mean air temperature plus 1 °C. Heat that reaches the ocean evaporates seawater, which is not a freshwater loss.

**S1.4a Chloraminated hot water.** Potable hot water is delivered at about 55 °C, below the 60 °C storage temperature usually used against *Legionella*. It is therefore dosed with monochloramine at 1–3 mg/L as Cl~2~ in a secondary loop separated from the server loop by double-wall heat exchangers. Hospital programs have used this method to control *Legionella* in hot water (*27, 28*). Conditions are:

- approval from the Washington Department of Health and the water purveyor;
- notice to dialysis patients and to owners of aquaria and ponds, because chloramine must be removed for both;
- monitoring of nitrite and ammonia to detect nitrification;
- a separate, dechloraminated supply for RAS seafood, because chloramine is toxic to fish;
- weekly residual and *Legionella* sampling under a written water-management plan.

**S1.4b Community carbon ledger (Table S9).** For each service, the reduction is the counterfactual minus DGA's emissions:

- *Water and space heat:* counterfactual 50% gas (65% efficient water heaters; 85% furnaces) and 50% electric at 0.25 kg/kWh (space-heat COP 1.5).
- *Produce:* 0.9 kg CO~2~e/kg, against DGA's 0.15 plus lighting.
- *Seafood:* 6.0 against 1.8 kg/kg plus RAS electricity.
- *Drying and food processing:* gas at 70% and 80% efficiency, respectively.
- *Kilns and pulp mills:* only their fossil shares (40% and 30%).
- *EVs:* gasoline displaced (well-to-wheel factor 1.25) less charging emissions at DGA's intensity.
- *Hybrids and fuel subsidy:* renewable diesel at 25 g/MJ replacing fossil fuel at 95 g/MJ.
- *Seaweed:* 110 kg enteric CH~4~ per head per year, cut by 35% (20–60%).
- *Digesters:* storage CH~4~ avoided, less leakage.
- *Free biogas:* displaces fossil gas, including upstream methane.
- *Cannabis:* the low end of the U.S. indoor range (*29*).

These are avoided emissions under the GHG Protocol's comparative-impact guidance (*30*); they are not subtracted from any inventory except in the clearly labelled "net" line.

**S1.4c IT water (Table S12).** Two quantities are reported and never added without saying so. (a) *Freshwater drawn from supply* (wells, springs, utilities, water rights) and consumed to run the IT. (b) *River water evaporated in-stream* by heat from the in-river exchangers (S1.4), which involves no withdrawal and comes from rivers flowing to the Pacific. USGS counts such forced evaporation from once-through cooling as consumption (*31*). We report it separately because it does not draw on a supply that others hold rights to, except on the Yakima, an over-allocated basin where almost all added heat evaporates. DGA's components of (a) are:

- sealed-loop make-up of 0.5 L/MWh of facility energy;
- PV cleaning at 1 gal/MWh (*32*).

Wind and engine radiators consume none. Stratos's figure is the developer's stated 2 gal/MWh for the closed recycle loop (*33*), applied to its generation. The sensitivity applies the median for combined-cycle plants with cooling towers, 198 gal/MWh (*32*). Upstream water for gas, fuels and equipment is excluded for both.

**River allowance: reach rules and discharge order.** Rivers are represented as six segments in the order water flows through them: the Yakima upper and lower segments; the Columbia at the Tri-Cities, where the Yakima joins; the Gorge above Bonneville; the Columbia below Bonneville; and the lower Columbia below the Willamette (`dga_river_map.json`). Criteria follow WAC 173-201A-602 Table 602:

- Yakima mainstem: 21.0 °C one-day maximum (1-DMax), with increments t = 34/(T+9);
- Columbia from the Oregon border to Priest Rapids (Tri-Cities): 20.0 °C 1-DMax, with t = 34/(T+9);
- Columbia from the mouth to the border: 20.0 °C 1-DMax, with the general point-source increment t = 28/(T+7) (WAC 173-201A-200(1)(c)).

For each day and segment, DGA heat discharged upstream raises the background temperature by ΔT~up~ = ΣQ~up~ / (ρc~p~Q). This assumes full mixing and no loss to the atmosphere, which is conservative. The segment allowance is

> Q~allow~ = ρc~p~Q × min[ 0.25 × min( t(T + ΔT~up~), H ), H ],   where H = max(C − T − ΔT~up~, 0),

where C is the criterion. The allowance is shared among a segment's nodes by facility MW. Because each increment is capped at the remaining headroom H, neither a mixing-zone edge nor the fully mixed river can exceed the criterion; at 19.99 °C, for example, the allowance is 10.45 MW per 1,000 m^3^/s.

At or above the criterion no DGA warming is allowed. Table 602 permits up to 0.3 °C when natural conditions exceed the criterion, but EPA disapproved Washington's general allowable-human-contribution provision (WAC 173-201A-200(1)(c)(i)) in November 2021. The central case therefore uses zero; a switch (`river.warm_allowance_enabled`) tests a 0.03 °C share. When propagating heat downstream, each node is assumed to discharge the smaller of its allowance and its mean residual heat. The Yakima's outflow enters the Columbia at the Tri-Cities. Supplemental spawning-period criteria (WAC 173-201A-200(1)(c)(iv); Ecology publication 06-10-038) were not modeled.

**Loop hydraulics.** River water through the exchangers is q = Q~river~ / (ρc~p~ΔT~loop~), with ΔT~loop~ = 5 K. Pumping power is ρgH~p~q/η, with a head H~p~ of 15 m and efficiency η of 0.75, and is added to the hourly load. The loops move a mean of 0 m^3^/s (99th percentile 0 m^3^/s) and use 0.00 TWh/yr of pumping electricity. Intakes would need fish screens meeting state and NMFS criteria. Capital costs are screening allowances, not engineering estimates.

**Receiving waters.** Kelso, Woodland and Ridgefield discharge to the Columbia mainstem through 2-, 3- and 3-km return pipes, whose capital cost is included, rather than to the Cowlitz, Lewis or Lake rivers.

**Gauges and temperature metric.** Each segment lists candidate USGS gauges; the first with data is used (Table S6). Washington's criteria are daily maxima, so the model uses USGS daily-maximum temperature (statistic 00001) wherever those files exist. Otherwise it uses the daily mean plus a stated diel offset (0.5 °C for the Columbia, 1.5 °C for the Yakima). Missing days are filled from a 31-day-smoothed day-of-year climatology of the same gauge, and observed shares are reported. In these results the lower Columbia uses daily mean + 0.5 C (no daily-maximum file). All river results are screening estimates of physical and regulatory headroom, not permitted discharge allocations. Actual permits depend on mixing-zone studies, TMDL wasteload allocations and Clean Water Act §316(a)/(b).

**Weather record.** The 2010–2025 record is normalized to 365-day years: the four leap days (2012, 2016, 2020, 2024; 96 hours) are omitted, giving 140,160 hours.

**S1.5 Dispatch.** Each hour:

- **Surplus** (renewables above load) charges the battery (round-trip efficiency 88%, four-hour duration), then is exported up to 1,500 MW, then curtailed.
- **Deficit** is met in order from the battery, then digester biogas engines, then firm grid imports (up to 1,200 MW), then engines burning B100 and HVO (1,800 MW of engines in total; annual caps of 40 ML B100 and 600 ML HVO), then pausing flexible computing (up to 50% of facility load). Anything left is unserved.

The sizing grid covers 3–7 GW of wind, 2–12 GW of solar and 4–24 GWh of storage. It selects the lowest annualized cost subject to zero unserved energy in every year and imports of at most 15%. The sensitivities are wind −10%, import capacity halved and fuel caps halved.

**S1.5a Equal service.** The gas comparator and every per-MWh value use the electricity actually dispatched hourly (23.32 TWh/yr). The headline gap is therefore a pure power-source effect: 23.32 TWh × (350 − 76) kg/MWh = 6.40 Mt/yr. No heat services are credited inside it.

**S1.5b Wind uncertainty.** The portfolio search is repeated from scratch for each alternative wind profile, rather than re-running the central portfolio:

- ERA5 scaled to a 28% capacity factor;
- ERA5 scaled to a 24% capacity factor;
- BPA's observed fleet shape scaled to 32%, once the BPA files are present;
- NREL WIND Toolkit wind at the six areas (2-km resolution, unscaled, 2010–2014), once those files are present.

Results are in Table S13.

**S1.5c Wind validation.** Once BPA files are present, the calibrated ERA5 fleet is compared with BPA balancing-authority wind output. Hourly, daily, monthly and diurnal correlations are reported, with BPA capacity approximated by a rolling 30-day 99.5th percentile. Status: BPA files not present - run: py dga_fetch_wind.py --only bpa.

**S1.5d Controlled comparison (Table S7).** Six cells share identical facility electricity (same IT work and PUE) and the same 9.8 TWh~th~/yr of heat services. *Central* campuses supply that heat in one of two ways: from gas boilers at 90% efficiency (with upstream methane at 1%), or from electric heat pumps with a seasonal COP of 3 (tested at 2.5–3.5). *Distributed* nodes supply it directly from the 60 °C server loop, with no heat pumps and no electricity. Power is either Stratos-type gas (combined cycle, 350 kg/MWh) or DGA's dispatched portfolio. Community electric loads and EV tailpipe savings are excluded.

**S1.5e Transmission.** The dispatch is a copper-plate energy balance. Power flow, N−1 contingency analysis, congestion and interconnection queues were not modeled. Zero unserved energy is therefore conditional on unconstrained delivery of the modeled resources and imports to the 18 nodes.

A two-zone screen splits the network into West (Lower Columbia, Metro Columbia, Gorge) and East (Yakima Basin, Tri-Cities), with batteries, engines and imports sited with load. The East generates 88% of wind energy, while the West carries 48% of load. The East-to-West transfer needed is 438 MW on average, 1,182 MW at the 99th percentile and 1,265 MW at maximum, and exceeds 1 GW in 13,877 of 140,160 hours.

**S1.5f Renewable fuels.** HVO use averages 443 ML/yr (117 million gal/yr). That is 2.4% of U.S. renewable-diesel capacity (4.97 billion gal/yr on 1 January 2026) and 6.4% of West Coast (PADD 5) capacity (1.827 billion gal/yr). The worst year uses 566 ML, and the worst 30 days 141 ML, which sets the on-site storage requirement. Using reference carbon intensities for tallow (18.96 g/MJ), the California average (≈36 g/MJ) and soybean oil with land-use change (52.8 g/MJ), DGA's inventory becomes 1.67, 1.93 and 2.19 Mt/yr respectively. Supply interruptions on the West Coast in 2024–2025 show that availability is a real risk.

**S1.6 Pre-dispatch screen.** Until the hourly data are in hand, DGA's carbon is bounded by an annual energy balance. Imports supply 5%, 10% or 15% and renewable fuel 1%, 3% or 5% of energy; the rest comes from wind and solar split 65:35, oversized by 10%. Storage equals two hours of mean load. Life-cycle factors are listed in Table S15.

**S1.7 Gas ledgers.**

- Fuel: E~fuel~ = E~el~ / η~HHV~.
- CO~2~: 52.91 kg/MMBtu.
- Upstream CH~4~: 18.5 kg/MMBtu × L/(1 − L) × 29.8, where L is the leakage rate.
- Non-electric heat: E~fuel~ − E~el~.

The ledgers exclude construction, CCS and pipelines.

**S1.8 Economics.** Capital costs are converted to annual payments with a capital recovery factor at a 7% discount rate over 25 years (8 years for vehicles, 30 for the shelter building). All prices are author assumptions, listed in Table S15. The gas comparator assumes combined-cycle capital of $2,200/kW at a 15% reserve margin, gas at $3.50/MMBtu and O&M of $6/MWh.

# Figure S2

![**Fig. S2. Adequacy.** (**A**) Mean monthly supply, 2010–2025. (**B**) The hardest 14 days.](FigS_adequacy.png){width=95%}

# Figure S3

![**Fig. S3. Permanent operating jobs.** DGA figures are bottom-up assumptions; the Stratos figure is the developer's reported figure.](Figure_6_jobs.png){width=85%}

# Table S6. River reaches: data coverage and limits

| Segment (discharge order) | Criterion / increment | Flow gauge | Temp. gauge | Metric | Temp. observed | Mean flow m3/s | Days/yr at/above criterion | Days/yr closed by upstream DGA | Max upstream DGA warming (C) | Facility MW |
|---|---|---|---|---|---|---|---|---|---|---|
| Yakima upper | 21.0 C; t = 34/(T+9) | 12484500 | 12500450 | daily mean + 1.5 C (no daily-maximum file) | 8% | 68 | 3 | 0.0 | 0.00 | 446 |
| Yakima lower | 21.0 C; t = 34/(T+9) | 12508990 | 12507573 | daily mean + 1.5 C (no daily-maximum file) | 8% | 91 | 69 | 5.8 | 1.66 | 103 |
| Columbia Tri-Cities | 20.0 C; t = 34/(T+9) | 12472800 | 12514400 | daily mean + 0.5 C (no daily-maximum file) | 39% | 3,280 | 46 | 0.4 | 0.03 | 1,019 |
| Columbia Gorge (above Bonneville) | 20.0 C; t = 28/(T+7) | 14105700 | 14105700 | daily mean + 0.5 C (no daily-maximum file) | 100% | 4,868 | 75 | 0.0 | 0.05 | 22 |
| Columbia below Bonneville | 20.0 C; t = 28/(T+7) | 14105700 | 453439122223900 | daily mean + 0.5 C (no daily-maximum file) | 36% | 4,868 | 68 | 0.4 | 0.05 | 1,081 |
| Columbia lower (below Willamette) | 20.0 C; t = 28/(T+7) | 14144700 | 453439122223900 | daily mean + 0.5 C (no daily-maximum file) | 36% | 4,705 | 68 | 0.4 | 0.08 | 324 |

# Table S7. Controlled comparison (Mt CO2e/yr)

| | Gas power (CCGT) | DGA renewable portfolio |
|---|---|---|
| Central campus, heat services from gas boilers | 9.98 | 3.86 |
| Central campus, heat services from electric heat pumps (COP 3) | 8.95 | 1.93 |
| Distributed, heat services directly from the 60 C server loop (no heat pumps) | 7.81 | 1.69 |
| **Distribution vs central with boilers** | 2.17 | 2.17 |
| **Distribution vs central with heat pumps** | 1.14 | 0.247 (COP 3.5-2.5: 0.212-0.296) |
| **Power source (central, boilers)** | 6.12 | |

# Table S8. Heat uses sized by the daily linear program (no heat pumps)

| Heat use (fed directly from the 60 C loop) | Cap, TWh_th/yr | Sized, TWh_th/yr | Delivered, TWh_th/yr | Limit |
|---|---|---|---|---|
| free household hot water | 0.716 | 0.716 | 0.716 | market/resource cap |
| space heat (connected buildings) | 1.925 | 1.925 | 1.925 | market/resource cap |
| greenhouses (free produce) | 0.722 | 0.722 | 0.722 | market/resource cap |
| greenhouses (market produce) | 1.216 | 1.216 | 1.189 | market/resource cap |
| greenhouses (Low Carbon Cannabis) | 0.045 | 0.045 | 0.045 | market/resource cap |
| seafood RAS (free) | 0.180 | 0.180 | 0.180 | market/resource cap |
| seafood RAS (market) | 0.162 | 0.162 | 0.159 | market/resource cap |
| Asparagopsis raceways + drying | 2.025 | 2.025 | 1.988 | market/resource cap |
| farm drying (discounted) | 0.410 | 0.410 | 0.410 | market/resource cap |
| lumber kilns | 0.300 | 0.300 | 0.290 | market/resource cap |
| food-processing preheat | 1.000 | 1.000 | 0.971 | market/resource cap |
| pulp-mill preheat | 0.800 | 0.800 | 0.768 | market/resource cap |
| manure digesters | 0.074 | 0.074 | 0.074 | market/resource cap |
| membrane distillation | 0.356 | 0.356 | 0.356 | market/resource cap |
| **Total delivered** | | | **9.79** | 59% of recoverable |
| Rejected to dry coolers | | | 6.93 | |

Sensitivity: doubling every market cap delivers 14.6 TWh/yr (87% of recoverable heat) with 1.41 TWh of pit storage.

# Table S9. Host-community emissions reductions, DGA versus Stratos

| Community service | DGA reduction, Mt CO2e/yr | Stratos |
|---|---|---|
| Asparagopsis cattle supplement (enteric CH4) | 0.974 | 0 |
| free EVs + free charging (net of charging emissions) | 0.364 | 0 |
| space heat on the loop (displaces furnaces/electric heat) | 0.351 | 0 |
| Low Carbon Cannabis (vs U.S. indoor, low end) | 0.269 | 0 |
| food-processing preheat (displaces gas boilers) | 0.242 | 0 |
| free hybrids + subsidised renewable fuel | 0.227 | 0 |
| free + market seafood (vs U.S. supply mix) | 0.198 | 0 |
| free + market produce (vs imported / gas greenhouse) | 0.184 | 0 |
| free hot water (displaces gas/electric water heaters) | 0.181 | 0 |
| manure digesters with leak detection (storage CH4) | 0.120 | 0 |
| discounted farm drying (displaces propane/gas kilns) | 0.117 | 0 |
| pulp-mill preheat (fossil share) | 0.057 | 0 |
| free biogas to residents (displaces fossil gas) | 0.049 | 0 |
| lumber kilns (fossil share) | 0.033 | 0 |
| **Total** | **3.37** | **0** |

Seaweed effect 20–60%: total 2.95–4.06 Mt/yr. Without the seaweed credit: 2.39 Mt/yr.

# Table S10. Frontier-model training across the 18 nodes (dga_network.py)

| Reference run | Synchronisation | Network | Compute per step, s | Cross-site all-reduce, s | Efficiency vs one campus | Days |
|---|---|---|---|---|---|---|
| 405B dense (Llama-3.1-405B scale, 3.8e25 FLOP) | synchronous every step | Spectrum-XGS | 0.016 | 0.043 | 32% | 0.6 |
| 405B dense (Llama-3.1-405B scale, 3.8e25 FLOP) | synchronous every step | off-the-shelf Ethernet | 0.016 | 0.072 | 20% | 0.9 |
| 405B dense (Llama-3.1-405B scale, 3.8e25 FLOP) | DiLoCo outer sync every 10 steps | Spectrum-XGS | 1.389 | 0.026 | 100% | 0.2 |
| 405B dense (Llama-3.1-405B scale, 3.8e25 FLOP) | DiLoCo outer sync every 10 steps | off-the-shelf Ethernet | 1.389 | 0.041 | 100% | 0.2 |
| 405B dense (Llama-3.1-405B scale, 3.8e25 FLOP) | DiLoCo outer sync every 100 steps | Spectrum-XGS | 1.389 | 0.026 | 100% | 0.2 |
| 405B dense (Llama-3.1-405B scale, 3.8e25 FLOP) | DiLoCo outer sync every 100 steps | off-the-shelf Ethernet | 1.389 | 0.041 | 100% | 0.2 |
| 2T-parameter MoE, 200B active (1e27 FLOP, illustrative frontier) | synchronous every step | Spectrum-XGS | 0.032 | 0.173 | 17% | 28.5 |
| 2T-parameter MoE, 200B active (1e27 FLOP, illustrative frontier) | synchronous every step | off-the-shelf Ethernet | 0.032 | 0.321 | 9% | 50.8 |
| 2T-parameter MoE, 200B active (1e27 FLOP, illustrative frontier) | DiLoCo outer sync every 10 steps | Spectrum-XGS | 0.686 | 0.091 | 100% | 4.8 |
| 2T-parameter MoE, 200B active (1e27 FLOP, illustrative frontier) | DiLoCo outer sync every 10 steps | off-the-shelf Ethernet | 0.686 | 0.165 | 100% | 4.8 |
| 2T-parameter MoE, 200B active (1e27 FLOP, illustrative frontier) | DiLoCo outer sync every 100 steps | Spectrum-XGS | 0.686 | 0.091 | 100% | 4.8 |
| 2T-parameter MoE, 200B active (1e27 FLOP, illustrative frontier) | DiLoCo outer sync every 100 steps | off-the-shelf Ethernet | 0.686 | 0.165 | 100% | 4.8 |

*Method.* GPUs per node = IT power ÷ 1.9 kW (1,371,395 in total). Fibre runs along the I-5, SR-14, I-84, I-82 and US-97 corridors, with route length equal to the digitized corridor length × 1.10 (982 km). Latency is 4.9 µs/km plus 5 µs per switch hop, and each route carries 8 lit pairs × 64 × 800G = 410 Tb/s. Cross-site gradient exchange is a bandwidth-optimal ring all-reduce over the 18 sites in geographic order: 2(S−1)/S × payload ÷ (bottleneck capacity × efficiency), plus 2(S−1) hop latencies. Spectrum-XGS efficiency is 90% of line rate. Off-the-shelf Ethernet is 90%/1.9, the vendor's stated multi-site NCCL advantage (*34*), treated as a claim. Synchronous training overlaps half of the all-reduce with the backward pass. DiLoCo (*35*) islands of ~16k GPUs process 1,000 tokens per GPU per inner step and exchange FP8 pseudo-gradients every 10 or 100 steps, with streaming overlap. Compute uses 5 PFLOPS FP8 dense per GPU at 35% MFU. These are hardware-throughput results. They are not convergence results, which for 84 DiLoCo islands are untested.

# Table S11. Rejection order: water, fan power and heat to the ocean

| Rejection order | Dryers run empty, TWh | In-river exchangers, TWh | Dry coolers, TWh | Fans/pumps, TWh | River water evaporated before the Pacific, thousand m3 | River heat reaching the Pacific, TWh |
|---|---|---|---|---|---|---|
| dry coolers only (v1.5) | 0.00 | 0.00 | 6.93 | 0.139 | 0 | 0.00 |
| empty dryers -> dry coolers | 0.73 | 0.00 | 6.20 | 0.142 | 0 | 0.00 |
| empty dryers -> in-river HX -> dry coolers (central) | 0.73 | 4.49 | 1.71 | 0.075 | 1,475 | 2.65 |
| in-river HX -> empty dryers -> dry coolers | 0.16 | 5.06 | 1.71 | 0.063 | 1,749 | 2.79 |
| dryers oversized x5 -> in-river HX -> dry coolers | 3.34 | 2.49 | 1.10 | 0.118 | 626 | 1.71 |

# Table S12. IT water consumption

| Case | (a) Freshwater drawn from supply, m3/yr | (b) River water evaporated in-stream, m3/yr | Withdrawal from rivers |
|---|---|---|---|
| DGA (sealed loop, PV cleaning; dryers, in-river exchangers, dry coolers) | 42,229 | 1,475,297 | none |
| Stratos-type gas at DGA's IT load, developer claim 2 gal/MWh | 168,835 | 0 | n/a |
| Stratos 7.5 GW, developer claim | 422,793 | 0 | n/a |
| Stratos 7.5 GW if NGCC cooling towers (sensitivity) | 41,856,480 | 0 | n/a |

# Table S13. Wind-profile uncertainty (portfolio re-optimized for each profile)

| Wind profile | Mean CF | Feasible | Wind GW | Solar GW | Storage GWh | Imports | Mt CO2e/yr | Central portfolio unserved (GWh, 16 yr) |
|---|---|---|---|---|---|---|---|---|
| ERA5 scaled to 32% (central) | 0.32 | yes | 7 | 6 | 8 | 13.6% | 1.77 | 0 |
| ERA5 scaled to 28% | 0.28 | yes | 7 | 8 | 8 | 13.6% | 1.87 | 6.6 |
| ERA5 scaled to 24% CF | 0.24 | yes | 6 | 10 | 16 | 12.2% | 1.87 | 81 |
| BPA observed shape | pending download (`--only v14`) | | | | | | | |
| NREL WIND Toolkit (site-level) | pending download (`--only wtk`) | | | | | | | |

# Table S14. Digital Gardens of America network

Source: digitalgardens.us network table. The Longview row is inferred from the network totals (651,086 residents; 2,995.00 MW) and the 2020 census count of 37,818; the author should confirm it.

| Community | Region | Population (2020) | Facility MW | Status | Receiving water |
|---|---|---|---|---|---|
| Kelso | Cowlitz / Lower Columbia | 12,720 | 58.51 | Initial screening | Columbia River via 2-km return pipe (local stream: Cowlitz River) |
| Longview | Cowlitz / Lower Columbia | 37,818 | 173.95 | Initial screening | Columbia River |
| Woodland | Cowlitz / Lower Columbia | 6,531 | 30.04 | Initial screening | Columbia River via 3-km return pipe (local stream: Lewis River) |
| Kalama | Cowlitz / Lower Columbia | 2,960 | 13.62 | Initial screening | Columbia River |
| Ridgefield | Metro Columbia | 10,325 | 47.49 | Initial screening | Columbia River via 3-km return pipe (local water: Lake River) |
| Vancouver | Metro Columbia | 190,915 | 878.21 | Initial screening | Columbia River |
| Camas | Metro Columbia | 26,065 | 119.90 | Initial screening | Columbia River |
| Washougal | Metro Columbia | 17,039 | 78.38 | Initial screening | Columbia River |
| North Bonneville | Columbia Gorge | 965 | 4.44 | Initial screening | Columbia River |
| Stevenson | Columbia Gorge | 1,491 | 6.86 | Initial screening | Columbia River |
| White Salmon | Columbia Gorge | 2,485 | 11.43 | Initial screening | Columbia River |
| Bingen | Columbia Gorge | 778 | 3.58 | Initial screening | Columbia River |
| Yakima | Yakima Basin | 96,968 | 446.05 | Additional local verification | Yakima River |
| Sunnyside | Yakima Basin | 16,375 | 75.33 | Additional local verification | Yakima River |
| Prosser | Yakima Basin | 6,062 | 27.89 | Initial screening | Yakima River |
| Richland | Tri-Cities | 60,560 | 278.58 | Additional local verification | Columbia River |
| Kennewick | Tri-Cities | 83,921 | 386.04 | Additional local verification | Columbia River |
| Pasco | Tri-Cities | 77,108 | 354.70 | Moratorium active | Columbia River |
| **Network** | 18 communities | **651,086** | **2,995.00** | Conceptual | |

# Table S15. Parameters (dga_parameters.json)

| Section | Parameter | Value | Basis |
|---|---|---|---|
| stratos | generation_nameplate_gw | 7.5 | source: KSL/Deseret Oct 2026, water-right change application: fifteen 500-MW blocks [9] |
| stratos | full_build_demand_gw | 9.0 | source: Deseret News 18 Nov 2026; CS Monitor Sep 2026 [6,8] |
| stratos | average_output_fraction | 0.85 | assumption: annual mean output / nameplate |
| stratos | ccgt_hhv_efficiency | 0.57 | assumption: same stipulation as Wonder Valley study; best-in-class CCGT |
| stratos | recip_engine_hhv_efficiency | 0.44 | assumption: application Exhibit B also describes a reciprocating-engine facility [9] |
| stratos | co2_kg_per_mmbtu | 52.91 | source: US EPA 40 CFR 98 Table C-1, natural gas |
| stratos | ch4_leak_fraction | 0.01 | assumption: central upstream leakage, share of produced gas |
| stratos | ch4_leak_fraction_high | 0.023 | source: Alvarez et al., Science 2018 (2.3% of gross U.S. production) |
| stratos | ch4_kg_per_mmbtu_gas | 18.5 | assumption: pipeline gas ~1,037 Btu/scf, ~0.0192 kg CH4/scf |
| stratos | ch4_gwp100 | 29.8 | source: IPCC AR6 WG1 Table 7.15, fossil CH4 |
| stratos | operating_jobs | 4850 | source: water-right application as reported by KSL: 11 clusters x 400 + 15 blocks x 30 [9] |
| stratos | developer_water_gal_per_mwh | 2.0 | source: developer statement reported by KSL [9]; disputed by B. Abbott |
| stratos | land_campus_acres | 10000 | source: application: ~10,000-acre campus, ~2,500-acre footprint [9]; 40,000 acres originally announced |
| stratos | dry_cooled_ngcc_gal_per_mwh_range | [0, 4] | source: UCS table after Macknick et al. 2011/2012: NGCC dry cooling consumption 0-4 gal/MWh; recirculating 130-300 |
| dga | facility_load_factor | 0.85 | assumption: mean facility draw / listed node MW |
| dga | it_share_of_facility | 0.87 | assumption: PUE ~1.15 |
| dga | liquid_heat_capture_fraction | 0.75 | assumption: share of facility electricity recovered as ~45 C liquid-loop heat |
| dga | supply_temp_c | 60.0 | source: warm-water direct liquid cooling outlet; no heat pumps anywhere in DGA (v1.5) |
| dga | return_loop_temp_c | 30.0 | source: loop return after the heat-use cascade |
| dga | dry_cooler_fan_kwh_per_kwh_th | 0.02 | assumption: fan power for air rejection when the river limit binds |
| dga | wind_turbine_mw | 8.0 | assumption: 8-MW class, 120 m hub, generic IEC class II curve |
| dga | wind_losses | 0.12 | assumption: wake, availability, electrical |
| dga | pv_dc_ac_derate | 0.84 | assumption: inverter, soiling, wiring, mismatch |
| dga | pv_temp_coeff_per_c | -0.0035 | assumption: crystalline Si |
| dga | battery_rte | 0.88 | assumption: round trip |
| dga | battery_hours | 4.0 | assumption: energy / power |
| dga | grid_import_cap_mw | 1200.0 | assumption: firm import right across the network |
| dga | grid_export_cap_mw | 1500.0 | assumption: surplus sale limit |
| dga | grid_import_kg_per_kwh | 0.25 | assumption: Pacific Northwest marginal import, central; sensitivity 0.10-0.45 |
| dga | grid_sale_usd_per_mwh | 40.0 | assumption: mean realised Mid-C surplus price |
| dga | backup_engine_mw | 1800.0 | assumption: renewable-fuel engine fleet across nodes; sized from the 2010-2025 adequacy screen |
| dga | engine_efficiency | 0.42 | assumption: HHV-equivalent electrical efficiency |
| dga | biogas_gwh_th_per_year | 0 | assumption: computed from digester feed below |
| dga | hvo_ml_per_year_cap | 600.0 | assumption: procurable/stored HVO in the worst year (cap, not mean use) |
| dga | b100_ml_per_year_cap | 40.0 | assumption: procurable biodiesel, million litres |
| dga | hvo_mj_per_l | 34.4 | source: Neste HVO LHV ~44 MJ/kg x 0.78 kg/L |
| dga | b100_mj_per_l | 33.0 | source: biodiesel LHV ~37.5 MJ/kg x 0.88 kg/L |
| dga | hvo_gco2e_per_mj | 25.0 | assumption: waste-oil HVO pathway (same as Wonder Valley study) |
| dga | b100_gco2e_per_mj | 20.0 | assumption: waste-oil biodiesel pathway |
| dga | biogas_gco2e_per_mj | 10.0 | assumption: food/fish-waste digester RNG incl. leakage |
| dga | wind_lifecycle_g_per_kwh | 12.0 | source: NREL LCA harmonisation median (onshore wind ~13) |
| dga | pv_lifecycle_g_per_kwh | 35.0 | source: NREL LCA harmonisation (c-Si ~40); newer modules lower |
| dga | battery_kgco2e_per_kwh_cap | 80.0 | assumption: LFP, cradle-to-gate, 15-yr life |
| dga | battery_life_years | 15.0 | assumption |
| dga | wind_max_gw | 7.0 | assumption: sum of dga_wind_sites max_gw |
| dga | screening_wind_cf | 0.33 | assumption: pre-dispatch only |
| dga | screening_pv_cf | 0.16 | assumption: pre-dispatch only |
| dga | wind_target_cf | 0.32 | source: NW Power & Conservation Council: ~9,000 MW Northwest wind = 2,880 aMW (2017) -> 32%; ERA5 speeds scaled uniformly to match (Staffell & Pfenninger 2016 method) |
| dga | wind_target_cf_low | 0.28 | assumption: calibration sensitivity |
| dga | flex_compute_share | 0.5 | assumption: share of facility load that can pause (batch/training) in shortage hours |
| dga | flex_max_annual_share | 0.01 | source: upper curtailment rate studied by Norris et al., Duke Nicholas Institute 2025 (0.25-1% of uptime) |
| dga | flex_cost_usd_per_mwh | 250.0 | assumption: lost lease value of paused compute |
| community | produce_kg_per_person | 146 | assumption: carried from Wonder Valley study |
| community | seafood_kg_per_person | 46 | assumption: carried from Wonder Valley study |
| community | greenhouse_yield_kg_m2 | 50 | assumption: protected horticulture |
| community | greenhouse_heat_kwh_m2 | 300 | assumption: Pacific Northwest climate, thermal screens |
| community | greenhouse_light_kwh_m2 | 20 | assumption: winter supplemental only |
| community | ras_heat_kwh_per_kg | 6.0 | assumption: warm-water species mix |
| community | ras_elec_kwh_per_kg | 9.59 | source: 15-week Atlantic salmon RAS case used in Wonder Valley study |
| community | distilled_l_per_person_day | 10.0 | assumption: potable/beverage/lab-grade distillate service |
| community | med_heat_kwh_per_m3 | 60.0 | assumption: low-temperature multi-effect distillation at ~70 C |
| community | drying_twh_th | 0.4 | assumption: hops, fruit, grain, timber kilns; 60% Aug-Oct |
| community | dhw_kwh_th_per_person | 1000 | assumption: free domestic hot water |
| community | dhw_network_loss | 0.1 | assumption |
| community | persons_per_household | 2.5 | assumption |
| community | cop_dhw | 5.0 | assumption: 45->60 C lift |
| community | cop_distill | 4.0 | assumption: 45->72 C lift |
| community | cop_drying | 4.0 | assumption: 45->70 C lift |
| community | shared_ev_per_person | 0.04 | assumption: free shared community EVs (1 per 25 residents) |
| community | resident_ev_per_person | 0.08 | assumption: residents' own EVs on free charging |
| community | ev_mwh_per_vehicle | 3.2 | assumption: ~11,000 mi at 0.29 kWh/mi incl. charging loss |
| community | gasoline_kgco2_per_gal | 8.89 | source: US EPA |
| community | ice_mpg | 25.0 | assumption: displaced vehicle |
| community | ev_miles_per_mwh | 3448 | assumption: 1/0.29 kWh per mile |
| community | subsidised_renewable_fuel_mgal | 20.0 | assumption: HVO/B100 sold to residents, farms and fleets below cost |
| community | fuel_subsidy_usd_per_gal | 1.0 | assumption |
| community | digester_feed_t_per_person | 0.15 | assumption: food, fish and greenhouse residues |
| community | biogas_kwh_per_t_feed | 600 | assumption: methane energy per tonne wet feed |
| community | gasoline_usd_per_gal | 3.5 | assumption: avoided fuel purchase value of free EV miles |
| cannabis | greenhouse_m2 | 100000 | assumption: 10 ha licensed greenhouse canopy across the network |
| cannabis | yield_kg_m2_yr | 1.2 | assumption: dried flower, multiple harvests |
| cannabis | elec_kwh_m2_yr | 300 | assumption: supplemental light, dehumidification, fans |
| cannabis | heat_kwh_m2_yr | 450 | assumption: supplied from data-centre loop |
| cannabis | inputs_kgco2e_per_kg | 25 | assumption: nutrients, media, packaging, transport; CO2 enrichment from digester biogenic CO2 |
| cannabis | indoor_us_low_kgco2e_per_kg | 2283 | source: Summers, Sproul & Quinn, Nat. Sustain. 2021 |
| cannabis | indoor_us_high_kgco2e_per_kg | 5184 | source: Summers, Sproul & Quinn, Nat. Sustain. 2021 |
| cannabis | mark_threshold_kgco2e_per_kg | 300 | assumption: Low Carbon Cannabis certification ceiling (cradle-to-gate) |
| cannabis | wholesale_usd_per_kg | 1200 | assumption |
| workforce | facility_fte_per_gw | 250 | assumption: carried from Wonder Valley study |
| workforce | food_fte_per_1000_residents | 1.428 | assumption: 1,125 FTE / 787,934 residents in Wonder Valley study |
| workforce | cannabis_fte_per_1000_m2 | 1.0 | assumption |
| workforce | ev_fleet_fte_per_150_vehicles | 1.0 | assumption |
| workforce | heat_water_fte | 180 | assumption: district hot water, distillation, drying hubs, river loop |
| workforce | energy_fte_per_gw_renewable | 40 | assumption: wind/solar/battery/engine O&M |
| workforce | recovery_priority_share | 0.3 | assumption: share of hires filled by Free From Fentanyl participants |
| workforce | annual_turnover | 0.15 | assumption |
| workforce | mean_loaded_wage_usd | 78000 | assumption |
| recovery | coach_ratio | 25 | assumption: participants per peer recovery coach |
| recovery | coach_cost_usd | 75000 | assumption: loaded |
| recovery | tests_per_year | 24 | assumption: random, observed; MOUD-aware panel |
| recovery | test_cost_usd | 50 | assumption |
| recovery | treatment_gap_usd_per_participant | 3000 | assumption: co-pays, MOUD, counselling not covered by insurance |
| recovery | return_to_work_leave_weeks | 4 | assumption: paid leave to re-engage in treatment after a recurrence |
| recovery | recurrence_rate_per_year | 0.25 | assumption |
| recovery | beds_per_participant | 0.5 | assumption: first-year participants needing housing |
| recovery | community_beds_per_1000_residents | 0.5 | assumption: beds open to non-employee residents in recovery |
| recovery | bed_cost_usd_month | 1500 | assumption: supervised (NARR Level III / WA Type S) all-in: lease, house manager, utilities |
| recovery | beds_per_house | 10 | assumption |
| recovery | house_manager_per_house | 1 | assumption: included in bed cost |
| economics | discount_rate | 0.07 | assumption |
| economics | colo_usd_per_kw_month | 130 | assumption: wholesale lease on IT kW |
| economics | occupancy | 0.9 | assumption |
| economics | dc_capex_usd_per_mw | 11000000.0 | assumption: shell, power and cooling, excl. servers |
| economics | dc_opex_share_of_capex | 0.02 | assumption |
| economics | wind_capex_usd_per_kw | 1800 | assumption |
| economics | pv_capex_usd_per_kw | 1200 | assumption |
| economics | battery_capex_usd_per_kwh | 300 | assumption |
| economics | engine_capex_usd_per_kw | 900 | assumption |
| economics | renewable_om_share | 0.025 | assumption |
| economics | life_years | 25 | assumption |
| economics | greenhouse_capex_usd_m2 | 250 | assumption |
| economics | ras_capex_usd_per_kg_yr | 15 | assumption |
| economics | produce_cost_usd_kg | 1.5 | assumption: opex incl. labour |
| economics | seafood_cost_usd_kg | 7.0 | assumption: opex incl. feed, labour |
| economics | produce_value_usd_kg | 3.0 | assumption: retail-equivalent in-kind value |
| economics | seafood_value_usd_kg | 15.0 | assumption |
| economics | dhw_connection_capex_usd | 4000 | assumption: per household |
| economics | heat_value_usd_per_mwh | 60 | assumption: avoided household water-heating cost |
| economics | ev_capex_usd | 38000 | assumption |
| economics | ev_life_years | 8 | assumption |
| economics | ev_om_usd_yr | 2500 | assumption: insurance and maintenance |
| economics | med_capex_usd_per_m3_day | 1500 | assumption |
| economics | dryer_capex_usd_per_kw_th | 350 | assumption |
| economics | river_loop_capex_usd_per_mw_th | 150000 | assumption: intake/outfall, screens, heat exchangers |
| economics | colo_usd_per_kw_month_high | 180 | assumption: AI-ready wholesale sensitivity |
| economics | gas_ccgt_capex_usd_per_kw | 2200 | assumption: 2026 CCGT overnight cost incl. turbine scarcity |
| economics | gas_price_usd_per_mmbtu | 3.5 | assumption: delivered Rocky Mountain pipeline gas |
| economics | gas_om_usd_per_mwh | 6.0 | assumption: fixed+variable O&M |
| economics | gas_reserve_margin | 1.15 | assumption: nameplate / peak behind-the-meter load |
| economics | import_usd_per_mwh | 70.0 | assumption: firm import energy |
| economics | hvo_usd_per_l | 1.6 | assumption |
| economics | b100_usd_per_l | 1.4 | assumption |
| economics | market_produce_usd_kg | 2.0 | source: author assumption (v1.5) |
| economics | market_seafood_usd_kg | 10.0 | source: author assumption (v1.5) |
| economics | seaweed_farmer_price_usd_kg | 3.0 | source: author assumption (v1.5) |
| economics | seaweed_capex_usd_m2 | 120.0 | source: author assumption (v1.5) |
| economics | seaweed_opex_usd_kg | 2.5 | source: author assumption (v1.5) |
| economics | industrial_heat_usd_per_mwh | 20.0 | source: author assumption (v1.5) |
| economics | space_heat_capex_usd_per_household | 9000.0 | source: author assumption (v1.5) |
| economics | displaced_fuel_usd_per_mwh_th | 45.0 | source: author assumption (v1.5) |
| economics | dhw_chloramine_opex_usd_per_household_yr | 15.0 | source: author assumption (v1.5) |
| economics | leak_detection_usd_per_digester_yr | 60000.0 | source: author assumption (v1.5) |
| economics | digesters | 30 | source: author assumption (v1.5) |
| economics | digester_capex_usd_per_cow | 1500.0 | source: author assumption (v1.5) |
| economics | biogas_upgrading_usd_per_mwh | 25.0 | source: author assumption (v1.5) |
| economics | hybrid_capex_usd | 32000.0 | source: author assumption (v1.5) |
| economics | hybrid_life_years | 10 | source: author assumption (v1.5) |
| economics | lumber_pulp_hx_capex_usd_per_kw_th | 150.0 | source: author assumption (v1.5) |
| river | criterion_c | 20.0 | source: WA 1-DMax, Columbia mainstem salmonid use (EPA Region 10 TMDL App. A) |
| river | cumulative_allowance_c | 0.3 | source: WAC 173-201A-200(1)(c)(i) |
| river | dga_share_of_cumulative | 0.1 | assumption: share of the 0.3 C allowance DGA could obtain under the TMDL |
| river | chronic_mixing_flow_share | 0.25 | source: WAC 173-201A-400(7)(a) |
| river | rho_cp_mj_per_m3_k | 4.18 | source: water |
| river | warm_allowance_enabled | 0 | source: EPA disapproved WAC 173-201A-200(1)(c)(i) allowable human contribution (19 Nov 2021); central case allows no DGA warming at or above the criterion. Set 1 to test DGA obtaining a share of a 0.3 C allowance. |
| river | diel_offset_columbia_c | 0.5 | assumption: daily max minus daily mean, Columbia mainstem; used ONLY until USGS daily-maximum files (dga_usgs_*_00010max.csv) are downloaded |
| river | diel_offset_yakima_c | 1.5 | assumption: daily max minus daily mean, Yakima River; same caveat |
| river | loop_delta_t_k | 5.0 | assumption: river-water temperature rise across DGA heat exchangers |
| river | pump_head_m | 15.0 | assumption: intake, screens, exchangers and outfall |
| river | pump_efficiency | 0.75 | assumption |
| river | return_pipe_capex_usd_per_km | 3000000.0 | assumption: buried return main to the Columbia mainstem (Kelso, Woodland, Ridgefield) |
| shelter | centers | 1 | assumption: one network animal shelter and adoption center |
| shelter | veterinarian_loaded_usd | 160000 | assumption: DVM salary + benefits |
| shelter | vet_assistant_loaded_usd | 60000 | assumption |
| shelter | building_capex_usd | 4000000.0 | assumption: ~8,000 sq ft shelter, clinic and adoption rooms at ~$500/sq ft; heated by the data-centre loop |
| shelter | life_years | 30 | assumption |
| shelter | animals_per_year | 1200 | assumption: intake capacity |
| shelter | care_usd_per_animal | 250 | assumption: food, vaccines, spay/neuter supplies, microchip |
| shelter | operating_overhead_usd | 150000 | assumption: insurance, electricity, cleaning, software; heat and hot water free |
| shelter | volunteer_share_of_participants | 0.5 | assumption: participants who choose to volunteer |
| shelter | volunteer_hours_per_week | 2 | assumption |
| decomposition | boiler_efficiency | 0.9 | assumption: counterfactual gas/propane boilers and kilns for the cascade's heat services |
| decomposition | central_hp_cop | 3.0 | assumption: seasonal COP of electric heat pumps serving the same community heat services from ambient sources (referee's illustrative value); sensitivity 2.5-3.5 |
| fuels | us_rd_capacity_mgal_2026 | 4970 | source: EIA via OPIS: U.S. renewable diesel and other biofuels capacity 4.97 billion gal/yr on 1 Jan 2026 |
| fuels | padd5_rd_capacity_mgal_2026 | 1827 | source: EIA via OPIS: PADD 5 renewable diesel capacity 1.827 billion gal/yr on 1 Jan 2026 |
| fuels | hvo_ci_tallow | 18.96 | source: Platts reference CI, RD from tallow (CARB basis), Jan 2026 |
| fuels | hvo_ci_soy | 52.8 | source: Platts reference CI, RD from soybean oil incl. CARB land-use change, Jan 2026 |
| fuels | hvo_ci_ca_average | 36.0 | source: California LCFS average renewable diesel CI (~36 g/MJ, 2021 quarterly data) |
| fuels | storage_days | 30 | assumption: on-site HVO storage sized for the worst 30-day draw |
| thermal | days_per_year | 365 | source: daily resolution for the heat LP |
| thermal | ptes_enabled | 1 | source: seasonal pit thermal energy storage on/off |
| thermal | ptes_kwh_per_m3 | 34.8 | source: water 60->30 C, 4.18 MJ/m3K x 30 K |
| thermal | ptes_eur_per_m3 | 30.0 | source: Danish benchmark ~30 EUR/m3 for >=100,000 m3 pits (IEA SHC/PlanEnergi) |
| thermal | usd_per_eur | 1.1 | source: exchange rate |
| thermal | ptes_life_years | 30 | source: author assumption (v1.5; replace with site data) |
| thermal | ptes_annual_loss_fraction | 0.1 | source: Dronninglund pit storage efficiency >90% |
| thermal | ptes_charge_efficiency | 0.98 | source: author assumption (v1.5; replace with site data) |
| thermal | elastic_min_annual_service | 0.95 | source: a sized elastic sink must receive >=95% of its annual demand (not oversized) |
| thermal | dhw_kwh_th_per_person | 1000 | source: free hot water at the tap |
| thermal | network_loss | 0.1 | source: insulated low-temperature network |
| thermal | space_heat_mwh_per_household | 7.0 | source: author assumption (v1.5; replace with site data); WA residential space heat |
| thermal | space_heat_connection_rate | 0.6 | source: author assumption (v1.5; replace with site data) |
| thermal | nonresidential_space_heat_ratio | 0.6 | source: commercial/institutional space heat relative to connected residential |
| thermal | greenhouse_heat_kwh_m2 | 380.0 | source: heated vegetable greenhouse, NW Europe-like climate (~35-40 m3 gas/m2) |
| thermal | market_greenhouse_cap_t | 160000 | source: half of greenhouse-suitable vegetables (25 kg/person) for 12.9 M other WA/OR/ID residents |
| thermal | ras_heat_kwh_per_kg | 6.0 | source: marine RAS at 12-15 C |
| thermal | market_seafood_cap_t | 27000 | source: 30% of 7 kg/person seafood for 12.9 M other WA/OR/ID residents |
| thermal | ras_n_kg_per_t_fish | 45.0 | source: dissolved+particulate N released per t fish produced |
| thermal | seaweed_n_fraction_dw | 0.04 | source: Asparagopsis tissue N (dry weight) |
| thermal | seaweed_productivity_g_dw_m2_day | 8.0 | source: author assumption (v1.5; replace with site data); heated land-based tanks |
| thermal | seaweed_raceway_heat_kwh_m2_yr | 400.0 | source: author assumption (v1.5; replace with site data); enclosed raceways held at ~22 C |
| thermal | seaweed_moisture_fraction | 0.88 | source: fresh Asparagopsis water content |
| thermal | dryer_kwh_th_per_t_water | 1100.0 | source: low-temperature belt/kiln dryer at 55 C |
| thermal | seaweed_elec_kwh_per_kg_dw | 1.5 | source: pumping/aeration/lighting |
| thermal | confined_cattle_wa | 500000 | source: WA dairy + feedlot head (WA all cattle 1.12 M on 1 Jan 2025, USDA NASS) |
| thermal | confined_cattle_or_id | 1200000 | source: author assumption (v1.5; replace with site data); OR + ID dairy + feedlot head |
| thermal | seaweed_adoption | 0.5 | source: author assumption (v1.5; replace with site data) |
| thermal | cattle_dmi_kg_day | 18.0 | source: dairy/feedlot dry-matter intake |
| thermal | seaweed_dose_fraction_of_intake | 0.0025 | source: 0.25% of organic-matter intake (Roque et al. 2021 'Low') |
| thermal | enteric_ch4_kg_head_yr | 110.0 | source: confined dairy/feedlot average |
| thermal | enteric_reduction | 0.35 | source: central; Roque et al. 2021 measured 45% (0.25%) and 68% (0.5%) over 147 d in steers; dairy lower, DMI and residue concerns |
| thermal | enteric_reduction_low | 0.2 | source: sensitivity |
| thermal | enteric_reduction_high | 0.6 | source: sensitivity |
| thermal | farm_drying_twh | 0.41 | source: author assumption (v1.5; replace with site data); hops 0.18, forage dehydration 0.15, fruit/veg 0.05, grain 0.03 (Yakima Basin 70%, Tri-Cities 30%) |
| thermal | farm_drying_discount | 0.5 | source: farmers pay half the displaced-fuel price |
| thermal | lumber_kiln_twh | 0.3 | source: author assumption (v1.5; replace with site data); Cowlitz mills, low-temperature schedules |
| thermal | food_processing_twh | 1.0 | source: author assumption (v1.5; replace with site data); potato, dairy, fruit and wine process-water preheat (Tri-Cities 60%, Yakima Basin 40%) |
| thermal | pulp_preheat_twh | 0.8 | source: author assumption (v1.5; replace with site data); Longview 70% / Camas 30% mill process-water preheat |
| thermal | dairy_cows_in_catchment | 75000 | source: author assumption (v1.5; replace with site data); Lower Yakima Valley manure to digesters |
| thermal | manure_ch4_kg_cow_yr | 70.0 | source: author assumption (v1.5; replace with site data); liquid storage, dry temperate |
| thermal | digester_capture | 0.8 | source: ~80% reduction measured at a California covered-lagoon digester (UC Riverside 2025) |
| thermal | digester_leak_fraction | 0.01 | source: residual leakage with continuous optical-gas-imaging and fence-line leak detection |
| thermal | biogas_mwh_ch4_per_cow_yr | 3.3 | source: author assumption (v1.5; replace with site data) |
| thermal | digester_heat_share_of_biogas | 0.3 | source: mesophilic digester heating, supplied from the loop |
| thermal | membrane_distillation_kwh_m3 | 150.0 | source: membrane distillation at 55-60 C, no heat pumps |
| thermal | fan_kwh_per_kwh_th | 0.02 | source: dry coolers at 60 C supply reject year-round in Washington |
| thermal | cap_multiplier | 1.0 | source: sensitivity on all market caps |
| community_carbon | dhw_gas_share | 0.5 | source: author assumption (v1.5; replace with site data) |
| community_carbon | dhw_gas_efficiency | 0.65 | source: tank water heater |
| community_carbon | space_gas_share | 0.5 | source: author assumption (v1.5; replace with site data) |
| community_carbon | space_gas_efficiency | 0.85 | source: furnace |
| community_carbon | space_electric_cop | 1.5 | source: mix of resistance and heat pumps |
| community_carbon | counterfactual_grid_kg_per_kwh | 0.25 | source: marginal regional grid |
| community_carbon | produce_counterfactual_kg_per_kg | 0.9 | source: author assumption (v1.5; replace with site data); imported field + gas-heated greenhouse mix |
| community_carbon | produce_dga_embodied_kg_per_kg | 0.15 | source: author assumption (v1.5; replace with site data) |
| community_carbon | seafood_counterfactual_kg_per_kg | 6.0 | source: author assumption (v1.5; replace with site data); U.S. seafood supply mix incl. imports |
| community_carbon | seafood_dga_feed_kg_per_kg | 1.8 | source: feed-dominated footprint |
| community_carbon | drying_gas_efficiency | 0.7 | source: propane/gas kilns |
| community_carbon | lumber_fossil_share | 0.4 | source: rest of kiln heat is mill biomass |
| community_carbon | pulp_fossil_share | 0.3 | source: rest is black liquor/biomass |
| community_carbon | food_processing_boiler_efficiency | 0.8 | source: gas steam/hot-water boilers |
| community_carbon | gasoline_wtw_factor | 1.25 | source: well-to-wheel / tailpipe |
| community_carbon | fossil_diesel_gco2e_per_mj | 95.0 | source: fossil diesel/gasoline WTW |
| community_carbon | free_hybrid_per_person | 0.03 | source: free hybrids for residents who cannot use an EV |
| community_carbon | hybrid_gal_per_year | 250.0 | source: author assumption (v1.5; replace with site data) |
| community_carbon | free_biogas_to_residents | 1 | source: manure biomethane delivered free on the existing gas network |
| water | dga_loop_makeup_m3_per_mwh | 0.0005 | source: sealed closed loop; glycol top-up only |
| water | pv_gal_per_mwh | 1.0 | source: PV panel cleaning (Macknick et al. 2012 median ~1 gal/MWh) |
| water | river_forced_evap_fraction | 0.5 | source: share of heat rejected to a river that leaves as latent heat |
| water | latent_mj_per_kg | 2.45 | source: evaporation at ~20 C |
| water | stratos_gal_per_mwh_claim | 2.0 | source: developer claim, KSL 2025: 'about two gallons per megawatt-hour'; closed recycle loop 90% recovery |
| water | ngcc_tower_gal_per_mwh | 198.0 | source: Macknick et al. 2012 median NGCC with cooling tower (sensitivity) |
| water | gal_per_m3 | 264.172 | source: unit |
| water | river_rejection_central | 0 | source: 0 = residual heat to dry coolers (no evaporation); 1 = river return loop first (v1.4 design) |
| rejection | central_order | ['dryers', 'river', 'drycooler'] | source: user design: empty dryers first, in-river exchangers within WAC limits, dry coolers last |
| rejection | dryer_oversize | 1.0 | source: dryers sized for their drying duty only (1.0); sensitivity 'oversized' |
| rejection | dryer_fan_kwh_per_kwh | 0.025 | source: air heated ~35 K across the dryer, ~600 Pa, fan efficiency 0.6 |
| rejection | river_hx_pump_kwh_per_kwh | 0.005 | source: closed-loop circulation only; no river water is pumped |
| rejection | river_hx_u_w_m2k | 500.0 | source: submerged plate/tube bundle in flowing water, fouled |
| rejection | river_hx_lmtd_k | 12.0 | source: loop return ~30 C to river 5-18 C |
| rejection | river_hx_capex_usd_per_m2 | 400.0 | source: author assumption (v1.6) |
| rejection | dry_cooler_capex_usd_per_kw_th | 120.0 | source: author assumption (v1.6) |
| rejection | wind_ms | 3.0 | source: wind over the river surface |
| rejection | psychrometric_mb_per_k | 0.66 | source: Bowen conduction coefficient |
| rejection | segments | {'Lower Columbia': {'nodes': ['Kelso', 'Longview', 'Kalama', 'Woodland', 'Ridgefield'], 'travel_days_to_ocean': 2.0, 'depth_m': 8.0, 'water_offset_c': 1.0}, 'Columbia at Vancouver': {'nodes': ['Vancouver', 'Camas', 'Washougal'], 'travel_days_to_ocean': 3.0, 'depth_m': 8.0, 'water_offset_c': 1.0}, 'Columbia Gorge': {'nodes': ['North Bonneville', 'Stevenson', 'White Salmon', 'Bingen'], 'travel_days_to_ocean': 4.5, 'depth_m': 10.0, 'water_offset_c': 1.0}, 'Columbia Tri-Cities': {'nodes': ['Richland', 'Kennewick', 'Pasco'], 'travel_days_to_ocean': 12.0, 'depth_m': 10.0, 'water_offset_c': 1.0}, 'Yakima River': {'nodes': ['Yakima', 'Sunnyside', 'Prosser'], 'travel_days_to_ocean': 15.0, 'depth_m': 1.5, 'water_offset_c': 0.0}} | source: author assumption (v1.6); travel times through the lower-Columbia reservoirs and estuary, to be replaced with USACE/BPA travel-time data |
| network | route_slack | 1.1 | source: cable slack/loops over corridor polyline |
| network | us_per_km | 4.9 | source: light in standard single-mode fibre (n~1.47) |
| network | switch_us_per_hop | 5.0 | source: author assumption (v1.6) |
| network | amplifier_spacing_km | 80.0 | source: inline optical amplifier huts |
| network | fibre_pairs_per_route | 8 | source: author assumption (v1.6); lit pairs in a dedicated 96-fibre cable |
| network | wavelengths_per_pair | 64 | source: C-band DWDM |
| network | gbps_per_wavelength | 800 | source: 800G coherent optics |
| network | it_kw_per_gpu | 1.9 | source: author assumption (v1.6); rack-scale Blackwell-class system incl. networking/storage share |
| network | gpu_peak_pflops | 5.0 | source: author assumption (v1.6); FP8 dense, Blackwell-Ultra class |
| network | mfu | 0.35 | source: author assumption (v1.6) |
| network | grad_bytes_per_param | 2 | source: BF16 gradients |
| network | diloco_compression | 0.5 | source: FP8 outer pseudo-gradients |
| network | local_tokens_per_gpu | 1000 | source: per-GPU tokens per inner step for DiLoCo workers (~16M-token batch per 16k-GPU worker) |
| network | xgs_efficiency | 0.9 | source: author assumption (v1.6); effective share of line rate across sites |
| network | xgs_ncc_speedup_claim | 1.9 | source: NVIDIA: 1.9x higher NCCL multi-site performance vs off-the-shelf Ethernet (vendor claim) |
| network | nccl_step_overhead_s | 2e-05 | source: author assumption (v1.6) |
| network | overlap_fraction_sync | 0.5 | source: gradient all-reduce overlapped with backward pass |
| network | overlap_fraction_diloco | 1.0 | source: streaming outer sync overlapped with the next inner steps |
| network | models | {'405B dense (Llama-3.1-405B scale, 3.8e25 FLOP)': {'total_params': 405000000000.0, 'active_params': 405000000000.0, 'global_batch_tokens': 16000000.0, 'critical_batch_tokens': 32000000.0, 'train_flop': 3.8e+25}, '2T-parameter MoE, 200B active (1e27 FLOP, illustrative frontier)': {'total_params': 2000000000000.0, 'active_params': 200000000000.0, 'global_batch_tokens': 64000000.0, 'critical_batch_tokens': 128000000.0, 'train_flop': 1e+27}} | source: illustrative reference runs |
| network | diloco_worker_gpus | 16384 | source: one DiLoCo worker ~ a 16k-GPU island with a ~16M-token batch |

# Table S16. Gas ledgers and DGA emissions by source

| Case | Electric TWh/yr | Gas bcf/day | CO2 Mt | CH4 Mt CO2e | Total Mt CO2e | kg/MWh | Non-electric heat TWh |
|---|---|---|---|---|---|---|---|
| 7.5 GW generation (application) | CCGT 57% HHV | 1% CH4 | 55.84 | 0.88 | 17.69 | 1.86 | 19.55 | 350 | 42.1 |
| 7.5 GW generation (application) | CCGT 57% HHV | 2.3% CH4 | 55.84 | 0.88 | 17.69 | 4.34 | 22.03 | 394 | 42.1 |
| 7.5 GW generation (application) | reciprocating 44% HHV | 1% CH4 | 55.84 | 1.14 | 22.91 | 2.41 | 25.32 | 453 | 71.1 |
| 7.5 GW generation (application) | reciprocating 44% HHV | 2.3% CH4 | 55.84 | 1.14 | 22.91 | 5.62 | 28.53 | 511 | 71.1 |
| 9 GW full build (reported) | CCGT 57% HHV | 1% CH4 | 67.01 | 1.06 | 21.22 | 2.23 | 23.46 | 350 | 50.6 |
| 9 GW full build (reported) | CCGT 57% HHV | 2.3% CH4 | 67.01 | 1.06 | 21.22 | 5.21 | 26.43 | 394 | 50.6 |
| 9 GW full build (reported) | reciprocating 44% HHV | 1% CH4 | 67.01 | 1.37 | 27.50 | 2.89 | 30.39 | 453 | 85.3 |
| 9 GW full build (reported) | reciprocating 44% HHV | 2.3% CH4 | 67.01 | 1.37 | 27.50 | 6.74 | 34.24 | 511 | 85.3 |
| Stratos-type gas serving DGA's 23.32 TWh | CCGT 57%, 1% CH4 | 23.32 | 0.37 | 7.39 | 0.78 | 8.16 | 350 | 17.6 |
| Stratos-type gas serving DGA's 23.32 TWh | CCGT 57%, 2.3% CH4 | 23.32 | 0.37 | 7.39 | 1.81 | 9.20 | 394 | 17.6 |
| Stratos-type gas serving DGA's 23.32 TWh | recip 44%, 1% CH4 | 23.32 | 0.48 | 9.57 | 1.01 | 10.58 | 453 | 29.7 |

| DGA source (hourly dispatch, mean 2010-2025) | Mt CO2e/yr |
|---|---|
| grid imports | 0.790 |
| HVO engines | 0.381 |
| solar PV (lifecycle) | 0.287 |
| wind (lifecycle) | 0.235 |
| batteries (embodied, annualised) | 0.043 |
| B100 engines | 0.026 |
| biogas engines | 0.002 |
| **Total** | **1.765** |

# Table S17. Screening budget (central case)

| Line | US$ million/yr |
|---|---|
| Revenue: compute lease (IT kW) | 3,658.3 |
| Revenue: surplus electricity sales | 192.2 |
| Revenue: Low Carbon Cannabis wholesale | 144.0 |
| Revenue: market greenhouse produce | 320.0 |
| Revenue: market seafood | 270.0 |
| Revenue: dried Asparagopsis to farmers (subsidised price) | 41.9 |
| Revenue: heat sold to food processors and mills | 40.6 |
| Revenue: discounted farm drying fees | 9.2 |
| Cost: data-centre capital (annuity) + O&M | 3,485.9 |
| Cost: energy portfolio capital (annuity) + O&M | 2,639.5 |
| Cost: renewable fuel + imports | 986.2 |
| Cost: food, seafood and seaweed capital (annuity) | 234.1 |
| Cost: free produce + seafood operating cost | 352.2 |
| Cost: market produce, seafood and seaweed operating cost | 463.9 |
| Cost: free hot water + heat network, dryers, digesters, PTES (annuity) | 243.7 |
| Cost: chloramine dosing + monitoring, digester leak detection | 5.7 |
| Cost: free biogas (upgrading + delivery) | 6.2 |
| Cost: free EVs and hybrids (annuity) + upkeep | 368.7 |
| Cost: renewable-fuel subsidy to residents | 20.0 |
| Cost: Free From Fentanyl + recovery housing | 20.0 |
| Cost: Animal shelter and adoption center | 1.0 |
| Cost: payroll (all FTE) | 206.9 |
| In-kind value: free produce | 285.2 |
| In-kind value: free seafood | 449.2 |
| In-kind value: free household hot water + space heat | 144.1 |
| In-kind value: free biogas | 14.8 |
| In-kind value: free EV charging + shared EV use | 120.7 |
| Recovery programme: peer recovery coaches | 2.40 |
| Recovery programme: MOUD-aware random testing | 0.95 |
| Recovery programme: treatment gap funding | 2.39 |
| Recovery programme: paid return-to-treatment leave | 1.19 |
| Recovery programme: supervised recovery housing (free to residents) | 13.03 |
| Animal shelter: veterinarian | 0.160 |
| Animal shelter: veterinary assistant | 0.060 |
| Animal shelter: animal care (food, vaccines, spay/neuter, microchips) | 0.300 |
| Animal shelter: operating overhead | 0.150 |
| Animal shelter: building (annuity) | 0.322 |

# S5. "Free From Fentanyl" recovery-employment program — charter (draft)

**Purpose.** To give people in recovery from opioid use disorder (OUD) and other substance use disorders what most sustains recovery: a job, a home, people who count on them, and a reason to get up in the morning.

**Priority hiring.** Thirty percent of hires at every node are reserved for program participants. The steady-state cohort is about 796 employees, with about 119 new participants each year. Applicants qualify through a certified treatment provider, a recovery community organization, drug court or a self-referral confirmed by a clinician. The job description and wage are the same as for every other hire.

**Staying in priority status.** A participant keeps priority status while they (i) abstain from illicit drugs and from non-prescribed use of controlled medications, and (ii) follow a written recovery plan agreed with their clinician and peer coach. Medications for opioid use disorder (methadone, buprenorphine, naltrexone) taken as prescribed **are** recovery and are never treated as a violation. This is required by the ADA (EEOC 2020; DOJ 2022) and is clinical best practice. Whether cannabis is allowed is decided by the participant's clinical plan, not by the employer. ESSB 5123 bars hiring discrimination based on off-duty cannabis use except for safety-sensitive positions.

**Support.**

- 32 certified peer recovery coaches (one per 25 participants).
- Random, observed tests (24 per year) with a panel that recognizes MOUD; a positive result is confirmed by a medical review officer.
- Funding for co-pays and treatment that insurance does not cover.
- Free supervised housing (S6).
- Optional volunteering at the animal shelter (S7).

**Recurrence.** Recurrence is common in recovery and is treated as a health event, not as misconduct.

- On a confirmed recurrence, the participant receives up to four weeks of paid leave to re-engage in treatment and returns under a written return-to-work agreement.
- Priority status is suspended until the plan is re-established; the job is not.
- Safety-sensitive duties are reassigned until a clinician clears the participant.
- Dismissal is reserved for conduct that would lead to dismissal of any employee (for example, impairment at work, or diversion or sale of drugs).

**Privacy.** Health and treatment information is held by the program's clinical partner, not by line management, under HIPAA and 42 CFR Part 2 where these apply. Managers receive only a fit-for-duty status.

**Evaluation.** The program reports, in aggregate and de-identified form:

- retention at 6, 12 and 24 months;
- earnings;
- days housed;
- treatment engagement;
- overdoses (fatal and non-fatal);
- justice-system involvement.

Outcomes are compared with a matched or wait-list comparison group. Portugal's Vida-Emprego program and EMCDDA guidance (refs. 36–38) are the design precedents.

**Budget (central).** $20.0 million/yr in total, including $13.0 million/yr for free supervised housing (range $8.7–21.7 million).

*Legal note:* this charter is a design proposal, not legal advice. Preferential hiring of people in recovery, drug-testing rules, the Washington Fair Chance Act and 42 CFR Part 2 should be reviewed by employment counsel in Washington before launch.

# S6. Free supervised recovery housing

- **Size:** 724 beds in 73 homes of about 10 beds each. Of these, 398 are for first-year participants and 326 are open to other residents in recovery (0.5 per 1,000 residents). There is no rent.
- **Model:** National Alliance for Recovery Residences (NARR) Level III ("supervised"; Washington Type S), which in Washington is a treatment-level setting licensed by the Department of Health. Peer-run Level I homes (Oxford House) and managed Level II homes, accredited by the Washington Alliance for Quality Recovery Residences (WAQRR), serve residents moving on to more independent living.
- **Staffing:** a paid house manager in each home; counseling is linked to the participant's treatment provider. Residents who take MOUD are admitted.
- **Cost:** $1,500 per bed-month all-in (lease, house manager, utilities), range $1,000–2,500. Total $13.0 million/yr (range $8.7–21.7 million). Heat and hot water come free from the computing loop.
- **Evidence:** randomized trial of Oxford House versus usual aftercare: lower substance use, higher income and lower incarceration at 24 months (Jason et al. 2006).

# S7. Animal shelter and adoption center

- **Facility:** one network center of about 8,000 sq ft, with a clinic, kennels, cattery and adoption rooms. Capital cost $4.0 million; heated by the data-center loop.
- **Staff:** one veterinarian (DVM) and one veterinary assistant. If intake exceeds about 1,200 animals a year, a shelter coordinator should be added.
- **Running cost:** $0.99 million/yr, including the annualized building cost, about 1,200 animals a year at $250 each, and overheads.
- **Volunteers:** Free From Fentanyl participants may volunteer about 2 h/week (≈398 people and 41,373 h/yr, equivalent to about 20 full-time staff). Volunteering is never required. Its purpose is responsibility, bonding and routine. Animal-assisted therapy has improved the therapeutic alliance in residential addiction treatment (Wesley et al. 2009), but shelter volunteering itself is untested as a relapse-prevention measure. It will be evaluated within S5.

# S8. LOW CARBON CANNABIS certification standard (draft v1)


1. **Scope:** dried cannabis flower and products made from it, licensed under Washington Revised Code 69.50 (or the equivalent law of another state where the product is legal).
2. **Ceiling:** at most **300 kg CO~2~e per kg** of dried flower, cradle-to-gate, under ISO 14067. The boundary covers electricity, heat, CO~2~ enrichment, nutrients, growing media, packaging and inbound transport.
3. **Heat:** no fossil fuel may be burned for space heating, dehumidification or drying. Allowed heat sources are waste heat (such as data-center loops), heat pumps, solar thermal or certified biogas.
4. **Electricity:** 100% hourly-matched renewable or low-carbon supply, or the grid factor for the location, whichever is higher in the calculation.
5. **CO~2~ enrichment:** biogenic CO~2~ (digesters or fermentation) or captured CO~2~ only; no CO~2~ from burning fossil gas on site.
6. **Verification:** an annual third-party life-cycle assessment and audit; the certifier may not be the producer. Results are published.
7. **Use of the mark:** licensed by the certifier to compliant lots, which carry lot codes.
8. **Registration route:** the U.S. Patent and Trademark Office refuses federal registration for marks covering marijuana goods (Examination Guide 1-19). Options are Washington state certification-mark registration (Revised Code of Washington 19.77), and a federal filing limited to hemp goods (≤0.3% THC). Counsel should advise; this is not legal advice.

DGA screen: 44 kg CO~2~e/kg (120 t/yr from 10 ha), compared with 2,283–5,184 kg/kg for U.S. indoor production (Summers et al. 2021).

# S9. Digital Gardens & Farms Data Centers certification and consumer insistence


**What end users see, and the wording.** The mark is intended to be shown to end users of certified AI services: in the app, in an API response header and on invoices. It tells them that the computing serving them reduces rather than increases regional emissions. The current wording, "Decarbonized Community • Fossil Fuel Free • Zero Carbon • Locally Powered", needs qualification. DGA's IT inventory is 1.69 Mt CO~2~e/yr (76 kg/MWh), not zero. The conditional v1.7 consequential balance is −1.151 Mt/yr at full modeled credit and −0.178 Mt/yr without the seaweed credit, before additional uncounted program emissions. The credits are not audited, and this balance is not a product footprint. Under the FTC Green Guides (*36*), an unqualified "Zero Carbon" claim would need substantiation that this analysis does not provide. We recommend "Net Carbon-Reducing" or "Carbon-Reducing AI", with a link to the audited annual net figure and its basis. Any future mark would require independent verification and a defensible consequential boundary; the current model does not substantiate eligibility.

The mark would certify computing facilities that meet all of the following:

- (i) no fossil combustion on site;
- (ii) an hourly renewable or low-carbon supply, with backup only from renewable fuels;
- (iii) heat used directly from the server loop without heat pumps, sized to local markets, with a published annual heat-utilization figure; rejection by idle dryers, closed in-river exchangers within permit limits or dry coolers, with freshwater-from-supply and in-stream river evaporation reported separately;
- (iii-a) an audited community carbon ledger, reported separately from the facility inventory, with net ≤ 0 required for display to end users;
- (iv) a community benefit agreement covering free food, hot water and mobility, and local hiring including recovery employment;
- (v) independent annual verification.

The model is Dolphin Safe. Consumer pressure built a label, the largest brands adopted it in 1990, and Congress codified it the same year. AI buyers, cloud tenants and end users could likewise insist on certified computing. Gallup finds that 71% of Americans oppose local AI data centers, mainly because of their resource use. A certification that answers those objections gives communities something to say yes to.

# S10. Stratos chronology (public reporting)

| Date (2026) | Event |
|---|---|
| April | Project made public; MIDA approves a 0.5% energy tax rather than 6% (24 April) |
| 4 May | Box Elder County commissioners approve unanimously despite opposition from hundreds of residents |
| 8 May | Box Elder Accountability Referendum (BEAR) files two referendum applications |
| late May | County attorney rejects the referendum applications |
| 28–30 May | Change Research poll: 71% of Box Elder voters opposed |
| 3 June | BEAR appeals to the First District Court; the appeal is still pending as of mid-September |
| (date not stated) | Water right draws nearly 4,000 protest letters |
| 15–16 October | Water-right change application: 11 clusters; fifteen 500-MW gas blocks (7.5 GW); 4,850 employees; ~10,000-acre campus |
| 18 November | Proposal by Rep. Paul Cutler to bar MIDA-type entities from proposing data centers and to ban non-disclosure agreements |

# S11. Limitations register

1. **Wind calibration.** ERA5 speeds are scaled uniformly (β = 1.77). Validation against BPA data is not yet available. Site-level wind measurement campaigns are needed before any of the wind areas could be treated as bankable.
1a. **River temperatures.** Daily-maximum records are pending (daily mean + 0.5 C (no daily-maximum file) used). Yakima temperature records are 8% observed and Tri-Cities records 39%; the rest is climatology. Supplemental spawning-period criteria were not modeled.
1b. **Regulatory status.** Allowable warming at or above the criterion is set to zero after EPA's 2021 disapproval; the operative TMDL allocations require agency confirmation.
1c. **Transmission.** Not modeled (S1.5e).
2. **Partial inventories.** Neither project's inventory includes server manufacture or building construction.
3. **Stratos design unconfirmed.** The technology (combined cycle versus reciprocating engines), cooling method, phasing and gas contracts are not confirmed.
4. **River rule is a screen.** The river limit is a screening interpretation; permits require site modeling. The Yakima Basin nodes discharge to the Yakima River.
5. **Costs are assumptions.** No quotations were obtained.
6. **Proposals, not operations.** The recovery, housing and shelter outcomes are hypotheses to be evaluated.
7. **Node status.** Pasco has an active moratorium.
8. **Coordinates.** Community coordinates are approximate town centers.

# S12. Reproduce

```
pip install -r requirements.txt
python3 dga_fetch_wind.py           # ~300 small API calls; writes dga_era5_*.csv.gz, dga_bpa_*, dga_usgs_*, dga_fetch_log.json
python3 dga_model.py                # writes dga_results.json, dga_results_summary.md, hourly CSV
py dga_fetch_wind.py --only v14      # BPA wind/load, USGS daily-maximum temperatures and downstream flows
py dga_fetch_wind.py --only wtk --nrel-key KEY --nrel-email EMAIL   # optional NREL WIND Toolkit
python3 dga_figures.py              # Figures 1-4 (composites) and S1
python3 dga_build_manuscript.py     # refills every number in this manuscript and supplement
python3 test_dga_model.py           # 7 tests
```


# Terrestrial results and supporting references

The original two-architecture results are retained for detail and historical reproducibility. The consequential boundary above supersedes the legacy net claim.

**Authors:** Jonathan Karl Bily^1^\*

^1^Cloud Wash Laundry Corporation, USA. \*Corresponding author. Email: jonathan@cloudwashlaundry.com

**One-sentence summary:** Against Utah's gas-powered Stratos campus, 3 GW of AI computing spread across 18 Washington towns emits 78% less IT carbon, draws 75% less freshwater and, by heating homes, farms and food plants, cuts its host communities' emissions by 3.37 Mt CO~2~e a year.

## Abstract

We compared Digital Gardens of America (DGA), 2,995 MW of AI computing across 18 Washington towns, with Utah's gas-powered Stratos campus over 16 weather years. DGA's IT emits 1.69 Mt CO~2~e/yr, against 7.81 Mt for Stratos-type gas at the same load and 19.55 Mt for Stratos at 7.5 GW. It draws 75% less freshwater from supply and withdraws no river water, though its riverbed heat exchangers evaporate 1.48 million m^3^/yr in-stream. Its 60 °C server loops, with no heat pumps, deliver 59% of recoverable heat to homes, greenhouses, seaweed raceways, dryers and food processors. With free vehicles, fuel and food, this cuts host-community emissions by 3.37 (2.95–4.06) Mt/yr; Stratos documents none. On the v1.7 broader consequential boundary, the full-credit case is −1.151 Mt/yr before additional uncounted program emissions; the original tariff model needs $4.36 billion/year.

## Introduction

Local opposition has become a binding constraint on data-center construction. At least 75 U.S. projects worth about $130 billion were blocked or delayed in the first quarter of 2026 (*37*), and a further 45 projects worth about $68 billion in the second quarter (*38*). In a March 2026 survey, 71% of Americans opposed construction of an AI data center in their area; opponents mostly cited resource use (*39*).

The Stratos project in Box Elder County, Utah, has become a national example. County commissioners approved it unanimously on 4 May 2026 despite opposition from hundreds of residents (*40*), after consenting to the state Military Installation Development Authority (MIDA) initiating it (*41*). Residents' referendum applications were rejected and are under appeal (*41, 42, 43*). A poll found 71% of county voters opposed (*44*), and the water right drew nearly 4,000 protests (*45*). A water-right application describes 11 data-center clusters and fifteen 500-MW natural-gas generating blocks (7.5 GW), with up to 9 GW at full build-out (*46, 47*). The developer states that the campus will not cool by evaporation and will use about two gallons of water per megawatt-hour (*33*).

Digital Gardens of America (DGA) proposes the opposite architecture (*48*). It distributes 2,995 MW of facility capacity (≈2.61 GW of IT load) across 18 Washington communities in proportion to their 651,086 residents. Server heat is a product, not a waste: it heats homes and greenhouses, warms raceways of the red seaweed *Asparagopsis* that scrub nutrients from seafood farms, and dries that seaweed into a cattle supplement that suppresses enteric methane (*25*). The nodes also give residents free produce, seafood, hot water, biogas, electric vehicles or hybrids and charging, and subsidize renewable fuel; and they hire people in recovery first. The author is the proponent of DGA (see Competing interests); every input and the code are public.

We compare DGA with Stratos on three outcomes: (i) the carbon emitted to run the IT, (ii) the water consumed to run the IT and (iii) the change in emissions of the host communities. We also ask how much server heat can be used without heat pumps and whether renewable supply with firm backup can serve the network through 16 real years of weather.

## Approach

The model simulates each of the 140,160 hours of 2010–2025 using ERA5 reanalysis weather at the 18 nodes and six candidate wind areas (*49, 50*) and daily USGS river records (*51*); leap days are omitted. ERA5 underestimates wind in the Columbia Gorge (*52*), so speeds were scaled by 1.77 to reproduce the ≈32% capacity factor of the Northwest fleet (*53*); the portfolio was re-optimized at 28% and 24%. Validation against Bonneville Power Administration records is not yet available.

**Power.** A least-cost search over wind, solar PV and four-hour batteries requires zero unserved energy in every hour, imports of at most 15% of energy, and paused flexible computing (*54*) of no more than 1% of facility energy in any year. Firm backup is 1.2 GW of grid imports and 1.8 GW of engines burning digester biogas, biodiesel (B100) and hydrotreated vegetable oil (HVO).

**Heat without heat pumps.** Warm-water direct liquid cooling delivers 60 °C from 75% of facility energy. Every heat use is fed from this loop directly (Table S5). For each node a daily linear program sizes the elastic uses and a seasonal pit thermal store (*23*) to maximize delivered heat, subject to market and resource caps and to each sized use receiving at least 95% of its annual demand. Caps are documented assumptions: hot water for every household; space heat for 60% of households plus commercial buildings; greenhouses for the free produce and for half the greenhouse-suited vegetables of the 12.9 million other residents of Washington, Oregon and Idaho; seafood farms likewise; *Asparagopsis* for half the region's confined dairy and feedlot cattle at 0.25% of intake; discounted drying of hops, forage and fruit; lumber kilns; and process-water preheat for potato, dairy and fruit processors and two pulp mills. Potable hot water at about 55 °C is protected by monochloramine, which has controlled *Legionella* in hospital hot-water systems (*27, 28*); it is kept out of seafood water because chloramine is toxic to fish. Heat the uses cannot take is rejected in order: first by the installed dryers run empty, then by closed liquid-to-liquid exchangers on the riverbed within Washington's reach-specific temperature limits (*55, 56, 57, 58*), then by dry coolers. None of these withdraws or consumes supply water.

**Carbon and water.** Gas emissions include combustion CO~2~ (*59*) and upstream methane (1%; 2.3% high (*60*); GWP~100~ 29.8 (*61*)) at 57% (HHV) efficiency. DGA emissions include life-cycle wind and solar, embodied batteries, imports at 0.25 kg/kWh and renewable fuels. IT carbon is facility electricity times each system's hourly-dispatched intensity. IT water is counted in two separate quantities. (a) Freshwater drawn from supply: DGA's sealed-loop make-up and panel cleaning (*32*), against Stratos's stated 2 gal/MWh (*33*) from a water right in the closed Great Salt Lake basin, with cooling-tower gas plants (*32*) as a sensitivity. (b) River water evaporated in-stream: heat put into a river leaves mainly through its surface, part of it as evaporation, wherever the outfall sits, including on the riverbed. USGS counts this forced evaporation as consumption (*31*). We follow each node's heat downstream. The share lost before the river reaches the Pacific is 1 − exp(−t/τ), where t is the travel time and τ = ρc~p~h/K, with surface exchange K from a linearized heat budget. The latent part of that loss is evaporated freshwater. Heat reaching the ocean evaporates seawater and is not counted. Water used by greenhouses and fish farms grows food and is not counted as IT water.

**Community ledger.** For each free or discounted service, the reduction equals the emissions of what it replaces minus DGA's emissions to provide it (Table S14). *Asparagopsis* is credited at a 35% enteric-methane cut (20–60% tested) against the 45% and 68% measured in steers (*25*). Manure digesters are credited with 80% capture (*26*) and 1% residual leakage under continuous leak detection. These are avoided emissions, reported apart from DGA's inventory as the GHG Protocol requires (*30*). Stratos's filings describe no comparable services, so its community change is zero.

## Results

![**Fig. S4. System map.** The 18 nodes (circle area proportional to facility MW) on the Columbia and Yakima rivers, candidate wind areas, and the dedicated fibre backbone: primary routes along I-5, SR-14 and I-82, and diverse routes along I-84 (Oregon bank) and US-97, with route length, one-way latency and capacity. Geography is schematic.](Fig1_system_map.png){width=100%}

### DGA versus Stratos on IT carbon, IT water and community emissions

DGA's IT emits 1.69 Mt CO~2~e/yr (76 kg/MWh). Stratos-type gas would emit 7.81 Mt for the same load, and Stratos at its 7.5-GW application scale 19.55 Mt (Table S18, Fig. S5A). DGA's IT draws 42 thousand m^3^ of freshwater a year from supply (1.9 L/MWh), 75% less than Stratos's stated rate at the same load (169 thousand m^3^) and 90% less than the 7.5-GW campus (423 thousand m^3^). If Stratos's plants used cooling towers instead, it would consume 41.9 million m^3^. Separately, DGA's in-river exchangers evaporate 1,475 thousand m^3^ a year of river water in-stream, about 6 parts per million of the Columbia's flow (Table S15). Counted together, this is 3.6 times Stratos's claimed use. The host communities' emissions fall by 3.37 Mt/yr (2.95–4.06 across the seaweed range), against none for Stratos. The historical facility-only subtraction is retained in the table for reproducibility, not interpreted as a net climate claim. The comparable v1.7 broader consequential balance is −1.151 Mt/yr, or −0.178 Mt/yr without seaweed, before additional uncounted program emissions.

**Table S18.** DGA versus Stratos on the three outcomes (per year). Gas: combustion plus upstream methane. DGA: partial life cycle. Community reductions are avoided emissions, reported separately from inventories (*30*).

| Outcome | DGA (2,995 MW, 18 towns) | Stratos-type gas at DGA's IT load | Stratos, 7.5 GW |
|---|---|---|---|
| IT carbon, Mt CO~2~e | 1.69 | 7.81 | 19.55 |
| IT freshwater drawn from supply, thousand m^3^ | 42 | 169 | 423 |
| River water evaporated in-stream (no withdrawal), thousand m^3^ | 1,475 | 0 | 0 |
| Host-community emissions change, Mt CO~2~e | −3.37 | 0 | 0 |
| Historical IT-only subtraction (not a lifecycle balance), Mt CO~2~e | −1.68 | 7.81 | 19.55 |

The carbon gap is mostly a power-source effect. In a controlled comparison that holds computing and 9.8 TWh~th~ of heat services fixed (Fig. S5C, Table S6), distributing the computing saves 2.17 Mt against a renewable-powered central campus heating with gas boilers, and 0.25 Mt against one using heat pumps (COP 3), because DGA's heat needs no electricity at all. The two water quantities are not equivalent. Stratos's water comes from a closed desert basin. DGA's evaporation leaves a river that is flowing to the ocean, and 59% of the heat DGA puts into it reaches the Pacific before dissipating. The exception is the Yakima, a shallow, over-allocated river where almost all added heat evaporates before the confluence (343 thousand m^3^/yr). Routing the three Yakima Basin nodes to dryers and dry coolers would remove that share.

![**Fig. S5. DGA versus Stratos.** (**A**) IT carbon, freshwater from supply, river water evaporated in-stream and host-community emissions reduction. (**B**) Annual inventories under Stratos design variants. (**C**) Controlled comparison at identical computing and heat service: central campuses heat with gas boilers (solid) or heat pumps (dotted); DGA uses loop heat directly.](Fig2_carbon_water_and_control.png){width=95%}

### Firm power through 16 years of weather

The least-cost portfolio is 7.0 GW of wind, 6.0 GW of solar and 8.0 GWh of batteries. It met demand in every hour from 2010 to 2025 without pausing computing (Fig. S2). Imports supplied 13.6% of energy and renewable fuels 1.96 TWh/yr, including 443 million litres of HVO; the network exported 4.81 TWh/yr. The binding events are long, cold, still winter spells; the hardest 14 days ended on 18 December 2011. Halving imports leaves 2,353 GWh unmet over 16 years; halving fuel caps leaves 216 GWh. Re-optimized for 28% wind the system stays feasible for about $331 million/yr more, and at 24% for $0.70 billion/yr more (Table S4).

The backup is substantial. Mean HVO use equals 2.4% of U.S. renewable-diesel capacity and 6.4% of West Coast capacity (*62*), whose supply was interrupted in 2024–2025 (*63*); depending on feedstock (*64*), DGA's inventory ranges from 1.67 to 2.19 Mt/yr. These are adequacy results, not deliverability: 88% of wind lies east of the Cascades and 48% of load west, requiring up to 1,265 MW of transfer.


### Heat used without heat pumps

Sizing uses to the loop raises delivered heat from 12% of recoverable heat in our earlier, heat-pump design to 59%: 9.8 of 16.7 TWh/yr (44% of all facility heat; Fig. S6A, Table S5). The largest uses are *Asparagopsis* raceways and drying (13,961 t dry weight a year on 478 ha, enough for 850,000 cattle), space heat, market greenhouses (160,000 t/yr) and food-processing preheat. Every use reaches its market cap before heat runs out, so seasonal storage is barely used (78 GWh). Utilization is limited by markets, not thermodynamics: doubling every cap raises it to 87%, with 1.41 TWh of pit storage carrying summer heat into winter, and the community reduction to 4.93 Mt/yr. Of the remaining 6.9 TWh/yr, dryers run empty take 0.73, in-river exchangers 4.49 and dry coolers 1.71 TWh, with 0.075 TWh/yr of fan and pump power. The dryers needed for drying total 204 MW, against a peak rejection need of 1,389 MW. Running them empty therefore helps but cannot replace the other paths. Enlarging them five-fold raises their share to 3.34 TWh and is, in effect, a dry cooler shaped like a dryer. Stratos, with no heat customers, would release about 98.0 TWh/yr of heat into Hansel Valley air.

The river rule is steeply seasonal (Fig. S6B): each 1,000 m^3^/s of lower-Columbia flow can take about 2,660 MW at 4 °C and nothing at the 20 °C criterion, which the Columbia below Bonneville reached on 68 days a year. The rivers are closed to DGA heat on those days, which is when the dry coolers carry the load.

![**Fig. S6. Heat.** (**A**) Heat delivered by each use from the 60 °C loop, and heat rejected by empty dryers, in-river exchangers and dry coolers. (**B**) Permissible DGA heat rejection per 1,000 m^3^/s of lower-Columbia flow. (**C**) Heat delivered and rejected at each node, by path.](Fig3_heat_and_river.png){width=85%}

### Training a frontier model across the network

The nodes are joined by 982 km of dedicated fibre (563 km primary), with a longest one-way path of 2.22 ms (Fig. S4). Each route carries 410 Tb/s of DWDM capacity, linked by Spectrum-XGS scale-across Ethernet, which NVIDIA states gives 1.9 times the NCCL performance of off-the-shelf Ethernet across sites (*34*). We modeled a 2-trillion-parameter mixture-of-experts run of 10^27^ FLOP on all 1,371,395 GPUs (Table S16).

- *Fully synchronous training:* the network runs at 17% of single-campus throughput with Spectrum-XGS and 9% with off-the-shelf Ethernet, or 29 versus 51 days. Each GPU would also hold only 47 tokens per step, so the network is not the only limit.
- *DiLoCo* (*35*), in which islands train separately and exchange compressed updates every 10 steps: hardware efficiency is ≈100.0% on either network, and the run takes 4.8 days.

Whether DiLoCo converges with the 84 islands this requires is unproven; the original work demonstrated 8 (*35*). The distributed design therefore suits frontier training only with low-communication algorithms. Spectrum-XGS matters most for synchronous jobs.

### Community services

The community reduction comes from many services (Fig. S7A). The *Asparagopsis* supplement contributes 0.97 Mt/yr and manure digesters 0.12 Mt. Free EVs and charging contribute 0.36 Mt net of charging emissions, 19,533 free hybrids with 20 million gallons of subsidized renewable fuel 0.23 Mt, space heat 0.35 Mt and free hot water 0.18 Mt. Food, seafood, drying and industrial preheat add 0.38 and 0.45 Mt, free biogas 0.05 Mt and Low Carbon Cannabis 0.27 Mt. The seaweed credit is the most uncertain. Asparagopsis is not yet authorized in the United States for methane claims (*65*), its effect may fade or differ in dairy cows, and residues of bromoform and iodine must be monitored. Without seaweed, the v1.7 conditional balance is −0.178 Mt/yr before additional uncounted program emissions.

The program also employs people in recovery first. Free From Fentanyl reserves 30% of hires (≈796 employees) for people abstinent from illicit drugs, counts medications for opioid use disorder as recovery (*66*), and funds 724 free supervised-recovery beds and an animal shelter and adoption center where participants volunteer. Together these cost $20.0 million and $0.99 million a year. Recovery housing has randomized support (*67*); shelter volunteering is untested as relapse prevention (*68*). Portugal's decriminalization and Vida-Emprego jobs program are the precedent (*69, 70, 71, 72, 73*).

**What end users would see.** Consumer insistence turned Dolphin Safe from a boycott into an industry standard and then federal law (*74, 75*). DGA proposes that AI services display the Digital Gardens & Farms certification mark, telling users that their computing lowers rather than raises regional emissions. The claim must be truthful (*36*). DGA's IT is not zero-carbon (76 kg/MWh). The modeled community credits are not audited, and any certification claim would require separately verified consequential accounting.

![**Fig. S7. Host communities.** (**A**) Annual emissions avoided by each free or discounted service (Stratos: none). (**B**) Annual budget of the free services and the recovery, housing and shelter programs.](Fig4_community.png){width=85%}

### Economics

Environmental performance and commercial viability are separate questions. Under the screening assumptions, annual costs are $9.03 billion against revenue of $4.68 billion, including sales of market produce, seafood, seaweed and heat. That leaves a deficit of $4.36 billion. Break-even requires ≈$285 per kW-month of computing, and DGA's power costs $147/MWh against $54/MWh for gas. The $1.01 billion/yr of free goods benefits residents but is not revenue.

## Discussion

Against Stratos, DGA is better on all three outcomes we set out to compare. It emits 91% less IT carbon than the 7.5-GW campus, draws 90% less freshwater, and lowers rather than raises its hosts' emissions, so that the comparison differs by 21.2 Mt CO~2~e a year. The carbon advantage comes mostly from the power source. The community advantage comes from treating server heat as a product. Delivered directly at 60 °C without heat pumps, heat reaches 59% of its recoverable potential, and that figure is set by how much demand can be found, not by physics.

Three cautions apply. First, the community reduction is a counterfactual credit, nearly a third of which rests on a feed additive not yet approved in the United States. Second, the system depends on firm imports and renewable fuel equal to a noticeable share of West Coast supply. Third, it needs a large public or tenant subsidy. Community consent, which stopped many projects (*37, 38, 39*), may justify some of that premium. This is a policy question that these results inform but cannot settle.

**Limitations.** Wind rests on a uniform ERA5 calibration pending BPA and NREL validation. Market caps, seaweed productivity and counterfactual footprints are assumptions (Table S2). Monochloramine in household hot water needs Washington Department of Health approval, notice to dialysis patients and aquarium keepers, and nitrification monitoring. River travel times and depths are screening assumptions (Table S2); the training simulation is an analytic step-time model, not a packet-level or convergence study. Transmission was screened, not modeled; costs are not quotations; Pasco has an active moratorium; and Stratos's design and the referendum appeal remain open (*43*).

## Conclusion

Measured on what the computing costs the climate, what it costs in water and what it does for the people who host it, distributed computing that shares its heat outperforms the Stratos gas campus: 1.69 versus 19.55 Mt CO~2~e/yr of IT emissions, 42 versus 423 thousand m^3^ of freshwater drawn from supply (plus 1,475 thousand m^3^ evaporated in-stream from a river flowing to the Pacific), and a 3.37-Mt annual cut in host-community emissions where Stratos offers none. Whether that is worth $4.36 billion a year is the question communities and policymakers now face.

## References and Notes

23. J. E. Nielsen (PlanEnergi), IEA SHC Task 55 webinar: costs of Danish pit heat storages (Marstal, Dronninglund, Vojens), reported by IEA SHC, 3 June 2019.
24. USDA National Agricultural Statistics Service, Northwest Regional Field Office, Cattle (Washington, 1 January 2025), posted 31 January 2025.
25. B. M. Roque *et al.*, Red seaweed (*Asparagopsis taxiformis*) supplementation reduces enteric methane by over 80 percent in beef steers. *PLoS ONE* **16**, e0247820 (2021).
26. University of California, Riverside, California dairy tried to capture its methane. It worked. (2025; *GCB Bioenergy*); Cow manure digesters really cut methane — unless they leak (31 March 2026).
27. S. Duda *et al.*, Evaluation of a new monochloramine generation system for controlling *Legionella* in building hot water systems. *Infect. Control Hosp. Epidemiol.* **35**, 1356–1363 (2014).
28. M. A. Coniglio, M. Ferrante, M. H. Yassin, *Int. J. Environ. Res. Public Health* **15**, 1594 (2018).
29. H. M. Summers, E. Sproul, J. C. Quinn, *Nat. Sustain.* **4**, 644–650 (2021).
30. World Resources Institute, *Estimating and Reporting the Comparative Emissions Impacts of Products* (GHG Protocol, 2019).
31. T. H. Diehl *et al.*, *Methods for Estimating Water Consumption for Thermoelectric Power Plants in the United States* (USGS SIR 2013-5188, 2013); T. H. Diehl, M. A. Harris, USGS SIR 2014-5184 (2014).
32. J. Macknick *et al.*, *Environ. Res. Lett.* **7**, 045802 (2012).
33. KSL.com, Stratos Project water application reveals new details on massive data center (2025), quoting the developer's figure of about two gallons per megawatt-hour and a closed recycle loop.
34. NVIDIA, Spectrum-X Ethernet networking platform and Spectrum-XGS Ethernet (Hot Chips 2025; accessed 2026); NVIDIA Technical Blog, How to connect distributed data centers into large AI factories with scale-across networking.
35. A. Douillard *et al.*, DiLoCo: Distributed low-communication training of language models. arXiv:2311.08105 (2023); Z. Charles *et al.*, Scaling laws for DiLoCo. arXiv:2503.09799 (2025).
36. U.S. Federal Trade Commission, Guides for the Use of Environmental Marketing Claims, 16 CFR Part 260.
37. Data Center Watch (10a Labs), Q1 2026 report, as reported by NBC News, June 2026.
38. Data Center Watch, Q2 2026 data, as reported by Bloomberg Government, 21 September 2026.
39. J. M. Jones, Americans oppose AI data centers in their area. *Gallup*, 2026.
40. M. Posner, One Utah county's fight over a $100 billion data center. *Forbes*, 9 June 2026.
41. Box Elder County, Stratos Project records: Resolution 26-11 (MIDA consent); Agreement 26-15; Referendum press release (29 May 2026); Ordinance 654 and 180-day data-center land-use regulation (June 2026). boxeldercountyut.gov/641/Stratos-Project.
42. Utah News Dispatch, Box Elder County residents won't get to vote on data center referendum, 28 May 2026.
43. *Salt Lake Tribune*, Box Elder data center opponents appeal (3 June 2026); MIDA law key arguments (15 September 2026).
44. *Herald Journal* (Logan, UT), BEAR appeals referendum denial (Change Research poll, 28–30 May 2026).
45. Grist, Utah's proposed Stratos data center and natural gas (2026).
46. KSL.com / *Deseret News*, Stratos Project water application reveals new details, 16 October 2026.
47. *Deseret News*, Utah lawmakers target the secrecy behind data center deals, 18 November 2026.
48. Digital Gardens of America, www.digitalgardens.us (accessed 21 November 2026).
49. H. Hersbach *et al.*, The ERA5 global reanalysis. *Q. J. R. Meteorol. Soc.* **146**, 1999–2049 (2020).
50. Open-Meteo historical weather API (CC BY 4.0), accessed 2026.
51. U.S. Geological Survey, National Water Information System, daily values.
52. I. Staffell, S. Pfenninger, *Energy* **114**, 1224–1239 (2016).
53. Northwest Power and Conservation Council, Wind power in the Northwest (2017).
54. T. H. Norris, T. Profeta, D. Patino-Echeverri, *Rethinking Load Growth* (Duke University, NI R 25-01, 2025).
55. Washington Administrative Code 173-201A-200(1)(c).
56. Washington Administrative Code 173-201A-400.
57. U.S. EPA Region 10, Action on Washington's natural conditions provisions (19 November 2021); Washington Dept. of Ecology, Publication 25-10-38, App. D (2025).
58. Washington Administrative Code 173-201A-602, Table 602 (Columbia River Reaches 1–2; WRIAs 37 and 39, Yakima River).
59. U.S. EPA, 40 CFR Part 98, Table C-1.
60. R. A. Alvarez *et al.*, *Science* **361**, 186–188 (2018).
61. P. Forster *et al.*, in *Climate Change 2021: The Physical Science Basis* (IPCC AR6 WG1, 2021), chap. 7.
62. U.S. Energy Information Administration, U.S. Renewable Diesel Fuel and Other Biofuels Plant Production Capacity (1 January 2026), as reported by OPIS.
63. Argus Media, Viewpoint: LCFS ambitions lack diesel power (2025).
64. S&P Global Platts, Carbon intensity references for renewable diesel margin indicators (2 January 2026), CARB basis.
65. AgFunderNews, Symbrosia submits key data to FDA for seaweed-based feed supplements for livestock methane reduction (2025); Sagentia, What's the beef with bromoform? (2026).
66. U.S. EEOC (2020); U.S. DOJ Civil Rights Division (2022), The ADA and opioid use disorder.
67. L. A. Jason, B. D. Olson, J. R. Ferrari, A. T. Lo Sasso, *Am. J. Public Health* **96**, 1727–1729 (2006).
68. M. C. Wesley, N. B. Minatrea, J. C. Watson, *Anthrozoös* **22**, 137–148 (2009).
69. Drug decriminalisation in Portugal. *BMJ* **341**, c4554 (2010).
70. Transform Drug Policy Foundation, Drug decriminalisation in Portugal: setting the record straight (2021).
71. Resolução do Conselho de Ministros n.º 136/98 (Programa VIDA-EMPREGO) (1998).
72. Universidade de Lisboa repository, Programa Vida-Emprego in the Algarve (thesis).
73. UNSW Drug Policy Modelling Program, Was decriminalisation effective in Portugal? (2024).
74. Earth Island Institute, Dolphin Safe tuna; Dolphin Protection Consumer Information Act, 16 U.S.C. §1385 (1990).
75. Global Nonviolent Action Database, United States consumers boycott tuna to protect dolphins, 1988–1990.
76. A. Knox, A. Cabrera, Renderings show vision for massive data center proposed in Utah. *Utah News Dispatch*, 20 May 2026.
77. Axios Salt Lake City, 3 things to know about Utah's massive proposed data center, 4 May 2026.
78. CNN, Why Utah residents are protesting a massive AI data center project, 9 May 2026.
79. *Christian Science Monitor*, Utah planned the world's biggest data center. Then came the bipartisan pushback, 1 September 2026.
80. Bonneville Power Administration, Wind generation and total load in the BPA balancing authority, 2007–present.
81. U.S. EPA Region 10, Columbia and Lower Snake Rivers Temperature TMDL (2020; reissued 2021).
82. E. Mills, *Energy Policy* **46**, 58–67 (2012).
83. U.S. Patent and Trademark Office, Examination Guide 1-19 (2019).
84. Washington State Legislature, ESSB 5123 (2023); Initiative Measure No. 502 (2012).
85. C. E. Hughes, A. Stevens, *Br. J. Criminol.* **50**, 999–1022 (2010).
86. H. Sumnall, A. Brotherhood, EMCDDA Insights 13 (2012).
87. Washington State Health Care Authority, Recovery residences fact sheet.
88. USAFacts, Drug overdose deaths in Washington state (CDC data, 2024).
89. J. K. Bily, Digital Gardens vs. Wonder Valley (manuscript, 2026).
90. NREL, Life Cycle Assessment Harmonization project.

**Acknowledgments.** *Funding:* none. *Author contributions:* J.K.B. conceived the study and directed the modeling and writing. *Competing interests:* J.K.B. is the proponent of Digital Gardens of America and of the Digital Gardens & Farms Data Centers and Low Carbon Cannabis certification marks, and is affiliated with Cloud Wash Laundry Corporation. *Data and materials availability:* code, parameters and downloaded data at https://github.com/bcjohnjr/Digital-Gardens-of-America-vs.-Stratos-Hyperscale (MIT licence). *Use of AI tools:* code, analysis and drafting were assisted by Claude (Anthropic); the author reviewed all outputs and takes responsibility for the content.

**Supplementary Materials:** Materials and Methods; Figs. S1–S2; Tables S1–S12; program charters; certification standards; Stratos chronology; limitations register.


## Additional supplementary methods: uniform four-year cost and revenue ledger

All cases use four years, 7% discount rate, annual capital recovery factor 0.295228, and no salvage. DGA and Stratos retain facility and energy infrastructure beyond four years and replace only compute hardware; Starmind replaces the entire satellite, including compute, bus and associated solar and radiator systems, with launch cost allocated on satellite mass. Additional retirement service costs of $50,000, $100,000 and $250,000 per satellite retired (favorable, central, stress) are illustrative assumptions, not operator prices. Attrition reduces live capacity and increases initial fleet sizing; no mid-cycle replacement is assumed. The central fleet remains 23,549 modules. The favorable and stress cost cases are now four years; prior three- and five-year carbon and cost sensitivities above are retained as historical distinct scenarios. No separate double charge for manufacturing or abandonment is added.

Cost per trillion = annual cost × 10¹² / annual accepted tokens. Net DGA cost deducts existing noncompute sales once from full service costs plus GPU capital, maintenance and networking. Stratos receives no documented noncompute sales in this model. Costs exclude supplier-specific insurance, taxes and other unverified service costs. No on-orbit salvage, servicing, or reuse is assumed. Four-year model files: cost_v18.py, cost_v18_parameters.json, cost_v18.csv and cost_v18.json.

Four-year cost comparison (millions of constant scenario USD per trillion delivered tokens). Table S3 and the current cost ledger both use four-year refresh lives. The underlying legacy lifecycle_model cost columns are preliminary engineering estimates; cost_v18.csv and headline_v19.csv govern all headline cost comparisons.

| Architecture | GPU refresh | Gross cost | Net cost | Premium vs. gas |
|---|---:|---:|---:|---:|
| DGA bundled net | 0.681 | 1.027 | 0.996 | +10.8% |
| Stratos matched | 0.683 | 0.899 | 0.899 | +0.0% |
| Starmind optimistic | 0.474 | 0.829 | 0.829 | -7.8% |
| Starmind central | 0.841 | 1.814 | 1.814 | +101.7% |
| Starmind stress | 1.370 | 5.100 | 5.100 | +467.0% |

## DGA noncompute sales

| Source | USD million/year |
|---|---:|
| surplus electricity sales | 192.202 |
| Low Carbon Cannabis wholesale | 144.000 |
| market greenhouse produce | 320.000 |
| market seafood | 270.000 |
| dried Asparagopsis to farmers (subsidised price) | 41.884 |
| heat sold to food processors and mills | 40.571 |
| discounted farm drying fees | 9.225 |

Central Starmind fixed nonlaunch cost is higher than matched gas at the same delivered service: the launch parity threshold is negative (−$735/kg). The favorable case reaches gas parity at approximately $218/kg with other favorable assumptions unchanged. These are engineering break-even thresholds, not forecasts of realized operator pricing.

The modeled $1.018 billion/year noncompute revenue is already credited. Compute lease revenue is excluded from offsets because the cost denominator is delivered compute; including it would subtract the revenue of the very service being priced. The existing model includes free produce and seafood costs and no sale of those free allocations.

Market seafood in the underlying ledger is 27,000 t/year at $10/kg. The salmon share is not established by that ledger. A proposed pathway sends commercial salmon, after harvest and hygienic preparation, to dedicated low-temperature conditioning and cold-smoking equipment using recovered heat where feasible, then chilled packaged product to local retailers. Agricultural dryers must not be shared with ready-to-eat seafood without a separately validated hygienic design. Seafood HACCP, cold chain, traceability, food-contact materials and applicable approvals are required; cold smoking is not a validated pathogen-kill step (FDA, Fish and Fishery Products Hazards and Controls, June 2022, https://www.fda.gov/food/seafood-guidance-documents-regulatory-information/fish-and-fishery-products-hazards-and-controls). Additional heat demand and emissions must be measured and inventoried before crediting savings.

Incremental annual contribution equals market seafood kg × actual salmon fraction × net incremental margin per raw kg, after yield loss, foregone raw sales, processing, capital recovery, packaging, distribution and refrigeration. At illustrative 25% salmon share and $2/kg net margin, the additional offset is $13.5 million/year, or $408 per trillion tokens; no such offset is assumed in the main case. Negative margin cases are included in the CSV/JSON sensitivity. No branding price premium is assumed. Removing cannabis revenue alone, without claiming cost savings, raises DGA cost conservatively to $1.001 million per trillion; a complete exclusion would also recompute relevant cost, heat and carbon flows. Federal rules effective April 28, 2026 moved FDA-approved marijuana products and products subject to qualifying state medical marijuana licenses to Schedule III (91 FR 22714, https://www.federalregister.gov/d/2026-08176). Washington permits licensed medical and adult-use cannabis under state law, but its licensing structure may not yet qualify for the federal medical pathway; the state opened medical-cannabis certification rulemaking on October 9, 2026 (https://content.govdelivery.com/accounts/WALCB/bulletins/42ea67b). Federal registration and applicable approvals remain necessary; adult-use marijuana remains Schedule I federally. The proposed environmental mark may apply to legally authorized medical supply, subject to independent verification; it is not medical or regulatory certification. The original avoided-emissions credit is conditional and is not product-footprint carbon removal.

Figure S8. Author-supplied conceptual marks for the data-center community, produce and seafood (including processed salmon), and cannabis in legally permissible licensed markets, including qualifying medical supply. These designs are proposals, not registered marks, verified product labels or evidence of independent certification. Claims printed in the designs (including “Zero Carbon,” “Fossil Fuel Free,” and “Third-Party Verified”) are aspirational and not established by the model. Actual claims require audited lifecycle boundaries, legal review, eligibility criteria and independent verification. Their appearance here is illustrative, not empirical.

![A. Digital Gardens & Farms Data Centers](Proposed_DGA_Community_Mark.png){width=40%}

![B. Low Carbon Produce & Seafood](Proposed_Low_Carbon_Produce_Seafood_Mark.png){width=40%}

![C. Low Carbon Cannabis (authorized medical or other lawful markets)](Proposed_Low_Carbon_Cannabis_Mark.png){width=40%}


## Regional cattle supply and conditional methane mitigation

USDA NASS inventories on January 1, 2026 report 235,000 milk cows and 275,000 cattle on feed in Washington, 120,000 milk cows in Oregon, and 725,000 milk cows and 355,000 cattle on feed in Idaho. The three states therefore contain 1.080 million milk cows alone. The 1.7 million eligible dairy/feedlot cattle in the underlying model (500,000 WA and 1.2 million OR/ID) remains a prospective catchment assumption, not a census of accessible farms. Class overlap, animal turnover, ration eligibility, transport and actual participation require farm-level verification. The assumed 50% uptake yields 850,000 annual animal-equivalents; no additional dairy credit is added.

The original central model uses 18 kg dry-matter intake per day, 0.25% dry-matter seaweed inclusion (45 g/day), 110 kg CH4 per head-year, 35% enteric methane suppression, and the original methane GWP100. It requires 13,961 t dry Asparagopsis annually. The net credit of 0.974 Mt CO2e/year already deducts modeled seaweed cultivation electricity; the manure-digestion credit of 0.120 Mt/year addresses a separate methane source. Benefits require applicable federal and state feed authorization, validated bromoform and iodine content, animal health and milk-residue monitoring, consistent dosing, independent lifecycle accounting and measured participation. No approval or sustained commercial efficacy is presumed. Zero-credit cases remain in Fig. 1B.

For scale only, at the same net credit per animal-equivalent, 50% participation among Washington milk cows (117,500) yields about 0.135 Mt CO2e/year; at 50% of milk cows across all three states (540,000), about 0.619 Mt/year. These are linear credit-only sensitivities, not new optimized heat or feed-production scenarios. A 2026 meta-analysis identifies dose and diet composition as important predictors; dairy and beef response must not be assumed identical.

Sources: USDA NASS, 2025 State Agriculture Overview, January 1, 2026 livestock inventories: https://sb.nass.usda.gov/Quick_Stats/Ag_Overview/stateOverview.php?state=WASHINGTON ; https://sb.nass.usda.gov/Quick_Stats/Ag_Overview/stateOverview.php?state=OREGON ; https://sb.nass.usda.gov/Quick_Stats/Ag_Overview/stateOverview.php?state=IDAHO . A meta-analysis establishes bromoform dose and forage-based models to evaluate the antimethanogenic effects of Asparagopsis spp. feed additive (2026), https://doi.org/10.1186/s44399-025-00030-w . Methane reduction, health and regulatory considerations regarding Asparagopsis and bromoform for ruminants, https://doi.org/10.1080/00288233.2023.2248948 .


## Protected timber and durable end-of-life wood storage (V1.9)

The principal comparison retains the documented project baselines. O’Leary Digital identifies gas generation and 7.5 GW long-term Utah capacity (https://www.olearydigital.ai/faq); its corporate site describes carbon-capture-ready design (https://www.olearydigital.ai/). The Canadian Impact Assessment Registry describes up to 9 GW gas generation for the separate Alberta Wonder Valley project (registry 90892, https://iaac-aeic.gc.ca/050/evaluations/proj/90892?culture=en-CA). No quantified and sufficiently specified timber, operational capture, or comparable community-service program has been established in the reviewed project descriptions; no such credit is assigned. This is not a claim that no carbon-reduction planning exists. DGA’s new timber option is prospective and separately labeled, not treated as an implemented reduction.

Microsoft’s hybrid CLT/steel/concrete data centers were estimated to reduce building embodied carbon by 35% vs conventional steel and 65% vs precast concrete (Microsoft, 31 October 2024, https://news.microsoft.com/source/features/sustainability/microsoft-builds-first-datacenters-with-wood-to-slash-carbon-emissions/). Our equivalent structural performance screen uses 1,497,500 m² (500 m²/MW) of building floor area; conventional shell 300 kg CO₂e/m², protected timber hybrid 225 (including fire protection), both excluding biogenic carbon storage. At a 20-year accounting life, the shell inventory is 449,250 vs 336,938 t per cohort; 5,615.625 t/year avoided. This is a portion of the existing 44,925 t/year facility infrastructure proxy, not a second credit against the entire facility. Detailed structural designs, EPDs, foundation quantities and maintenance/replacement schedules are unavailable. Steel racks, transformer and battery enclosures, critical fire compartments and other noncombustible assemblies remain. Fire-retardant treatment is not equivalent to a fire rating; assembly-level fire testing, codes, insurer approval, sprinklers, smoke control, moisture durability and wildfire risk are essential.

Assumed dry engineered timber volume is 0.15 m³/m², density 450 kg/m³, carbon fraction 0.5. The 224,625 m³ of wood contains 101,081 t dry biomass, 50,541 t C and 185,316 t CO₂-equivalent carbon stock. At end of life, an ideal engineered-vault scenario retains 100% indefinitely, with full storage eligibility and additional forest-plus-storage stock relative to the counterfactual. Gross annualized stock equals 9,266 t/year on the 20-year cohort life. Assumed vault transport, handling and construction/operation burden of 20 kg CO₂e/dry tonne contributes 101 t/year. Net ideal storage benefit is 9,165 t/year, additional to 5,616 t/year shell substitution. These are levelized lifecycle quantities: physical sequestration is recognized only when verified storage takes place, not claimed as annual atmospheric removal before retirement. Zeng et al., Science 385, 1454 (2024), doi:10.1126/science.adm8133, documents a 3,775-year-old preserved log; it supports the mechanism, not guaranteed permanence at industrial scale. A fire-retardant treatment does not prevent all decay and may pose leachate or hazardous-waste constraints. Washington Department of Ecology, https://ecology.wa.gov/regulations-permits/guidance-technical-assistance/dangerous-waste-guidance/common-dangerous-waste/treated-wood-waste. Characterize each treatment chemistry, secure permitted disposal, prevent methane and contaminant migration, monitor retention, and establish reversals, forest baseline, harvest regrowth, counterfactual product fate, additionality and chain of custody. No ordinary landfill or untreated forest loss is presumed to qualify.

Table S20. Construction and separate ideal wood-storage balance. Values assume no additional uninventoried program emissions.

| Case | Gross compute footprint (t/trillion) | Community-adjusted balance (t/trillion) |
|---|---:|---:|
| Existing DGA | 64.668 | −34.831 |
| Protected timber only | 64.498 | −35.000 |
| Protected timber + ideal storage | 64.501 (before stock adjustment) | −35.278 |

The stock-adjusted compute-only screen is 64.221 t/trillion but not the headline attributional footprint. Ideal annual net consequential balance is −1.166 Mt/year, including conditional wood stock retention; unlike the avoided-emissions ledger, the wood component is a potential physical durable stock change and must be verified separately. Vary retention, eligibility and additionality independently from zero to one; in the absence of validated storage credit, use the protected-timber-only or existing baseline. Loss as uncaptured methane can be specified in timber_v19_parameters.json; the ideal case assumes zero. Vault unit cost sensitivities at $50, $100 and $200 per dry tonne imply ~$0.253, $0.505 and $1.011 million/year simple 20-year allocations (excludes financing), no assumed carbon-market revenue. No cost saving from the hybrid structure is claimed without comparable bids. The optional agricultural shells (greenhouses, aquaculture, dryer buildings) produce ~1,618 t/year construction savings plus ~2,912 t/year ideal net storage, excluded from headline accounting pending reconciliation with food LCAs.

![Fig. S9. Equivalent building-shell construction inventory (A) and separate ideal 20-year-levelized wood storage benefit (B). Full retention and additionality are scenario assumptions, not verified removals.](FigS9_timber_storage.png){width=95%}

Table S21. Fraction of reported community reductions needed to beat orbital quantified carbon, at zero added program emissions.

| Orbital case | Existing DGA | Protected timber | Timber + ideal storage |
|---|---:|---:|---:|
| Favorable (19.7 t/trillion) | 46.48% | 46.32% | 46.05% |
| Central (45.0) | 21.64% | 21.48% | 21.21% |
| Central on DGA grid (39.7) | 26.86% | 26.70% | 26.42% |
| Stress (215.4) | 0% | 0% | 0% |

Formula: max(0, [gross DGA annual inventory + additional program emissions − conditional eligible timber benefit − orbital intensity × DGA annual tokens/10¹²] / reported credit). These are thresholds, not probabilities. All three orbital cases now use four years. At 160 accepted tokens/GPU-s rather than 1,000, intensity and cost values multiply by 6.25, but ranking and threshold fractions are unchanged under common scaling.

## Specialty crops, pollinator habitat and proposed Low Carbon Honey retail line (V1.9)

This incremental pilot is deliberately kept outside the base DGA cost and carbon ledgers. It uses 18 hypothetical suitable sites, each with 1,000 m² of dedicated mushroom-room footprint, 1,000 m² of pepper greenhouse and 1,000 m² of verbena greenhouse, plus 1,000 m² each of outdoor or unheated chamomile and lavender, 1,000 m² of outdoor saffron beds, and 5,000 m² of diverse pollinator habitat. Thus additional covered area is 54,000 m² and outdoor area 144,000 m²; land suitability, occupancy, food-safety setbacks, fire access, seasonal water demand and competition with other land uses are not verified. No free produce or seafood allocations are sold. If existing market greenhouse area is converted instead, subtract the displaced contribution margin and heat opportunity cost. Market saturation constrains expansion; staggered pilots and buyer agreements are required before extending to all 18 communities.

The central yield, unit costs and realized price assumptions are in specialty_crops_v19.py and the JSON. Fixed allowances include illustrative annualized facility/land, electrical/heat-exchanger, overhead and distribution costs; variable allowances include crop labor, inputs, drying and packaging. These are screening allowances rather than supplier quotes or complete enterprise audits. Fresh and dry outputs are mutually exclusive. Mushroom gross floor yield is 20 kg fresh/m²/year across staggered production cycles; 25% of production is dried at 10% mass recovery, with $18/kg fresh and $110/kg dried prices. Shiitake and lion's mane are alternatives in the same room, not additive yields. Cornell reports average specialty wholesale fresh prices around $11.62/lb, but no validated Washington dried price is claimed. At the modeled fresh price and $20/kg dried processing cost, the dried product needs $200/kg to displace marketable fresh mushrooms profitably. Prefer surplus or contracted dried output. Reishi is a separate trial, not counted in the budget; extracts and therapeutic claims require separate regulatory and processing review. Specialty peppers use 8 kg fresh/m²/year, with 30% dried and 18% recovery. Lemon verbena, chamomile and lavender use 0.4, 0.12 and 0.1 kg dried/m²/year respectively; the latter two are field or unheated-tunnel options. Market price assumptions ($28/kg dried peppers, $45/kg verbena, $40/kg chamomile, $35/kg lavender) require buyer verification; value-added tea and spice blends are not automatically profitable. Separate controlled mushroom rooms prevent excess light, humidity cross-contamination and spore exposure. Grower hygiene, water activity, contaminant screening, lot traceability and validated drying time/temperature are required; heat is transferred through a closed indirect exchanger, not by contact with GPU coolant or mixed agricultural dryer exhaust.

Saffron (Crocus sativus) is a sterile triploid propagated by corms; it does not depend on pollination for spice production. The University of Washington documents local cultivation; University of Vermont protected-cultivation trials achieved 1.39 g/m² against ~0.6 g/m² in Spanish fields. The central open-field pilot assumes 0.5 g dried stigma/m², $12/g realized price, 160 flowers/g, 170 minutes of combined picking and separation per 1,000 flowers, $25/h loaded labor and $2,000/year other costs per 1,000 m². This gives $6,000 revenue, $7,667 cost and $15.33/g break-even. Timely harvest and large short-duration labor demand limit scale; 160 flowers/g implies 80,000 flowers and ~227 labor hours per site per season. Protect well-drained beds from autumn rain, rodents and winter loss; test corm survival across eastern and western sites. Use food-grade low-temperature drying around 40–50°C, validated for product quality. Do not equate saffron pollen availability with nectar yield: saffron offers potentially useful late-season pollen and limited or uncertain accessible nectar, with floral harvest reducing forage. Unharvested saffron strips can support insects but are not credited with spice output or honey yield. Avoid toxic autumn crocus (Colchicum) misidentification.

Honey: USDA NASS 2025 Washington data report 66,000 honey-producing colonies, 31 lb/colony, 2.046 million lb and $4.36/lb average producer price. The 18-site pilot assumes 20 colonies per site, 31 lb of marketable surplus per colony (including seasonal losses in realized yield), $5.50/lb realized mixed-channel producer price, $150/colony-year in annualized hive equipment, replacement, feed, veterinary/Varroa management, labor and packing, plus $500/site-year habitat management. Thus 360 hives yield 11,160 lb/year (5.06 t), 0.545% of Washington 2025 production, with $61,380 revenue, $63,000 cost and −$1,620 contribution; break-even $5.65/lb. At the observed state average price, revenue is $48,658 and net −$14,342. At $6.50/lb the same production gives $72,540 revenue and $9,540 net. These are producer receipts, not supermarket shelf prices. The Low Carbon Honey brand is a proposed retail line, not an awarded certification or a guaranteed premium. Do not count unmeasured pollination-service revenue, honey-related carbon offsets, or a saffron-monofloral label; geographic/floral claims require traceability. WSDA permits qualifying raw honey packaging without a food processor license under chapter 69.28 RCW; confirm apiary registration and current processing/labeling requirements. Dried commercial foods require appropriate licensed facilities and compliance with relevant food rules; cottage-food exemptions are not the basis for this commercial-scale scenario.

Pollinator landscape: retain or establish diverse native plants with sequential flowering, not only saffron: spring willow and redflower currant, late spring/summer native buckwheats and phacelia, summer lavender where appropriate, and late summer/autumn native asters and goldenrod. Provide safe water and nesting habitat, avoid systemic insecticides and noxious weeds, and retain native-pollinator refuges. Colony density is conditional on a landscape-scale forage assessment and native bee competition; the 0.5 ha/site habitat is not presumed to support 20 hives independently. Managed bees forage outside property boundaries; investigate neighboring pesticide exposure, crop schedules, overwintering and local carrying capacity. No biodiversity benefit is monetized or quantified without monitoring. Separate apiaries from security zones, worker paths and fire breaks. Honey is not dehydrated with crop dryers: keep processing gentle and monitor moisture, quality and food safety.

Dryer energy uses 1.5 kWh thermal/kg water removed, above the water evaporation latent-heat floor; product recovery factors are screening assumptions. Temperatures are indicative quality targets: 50–60°C mushrooms/peppers, 35–45°C leafy herbs/chamomile and 30–40°C lavender, with a mixed-air/indirect loop to avoid overheating. Growing-heat allowances are 150, 250 and 180 kWh/m²/year for mushrooms, peppers and verbena respectively. Central 18-site scenario needs 238.95 MWh/year drying heat and 10.44 GWh/year growing heat, respectively 0.0583% of existing 410 GWh/year farm-drying delivery and 0.107% of 9.793 TWh/year useful heat. These ratios are scale checks, not spare-capacity guarantees: the original farm-drying allocation remains intact; new demand may only be supplied from otherwise rejected heat after a seasonal, temperature and hydraulic feasibility assessment. Fans, refrigeration, sterilization, electricity, transport, fertilizer, substrates and packaging are not zero-carbon. No additional avoided-carbon claim is made without product LCAs and displacement evidence.

Table S22A. Incremental central pilot economics, USD per site-year (all prices and yields scenario assumptions).

| Enterprise | Fresh kg sold | Dried kg sold | Revenue | Cost | Net |
|---|---:|---:|---:|---:|---:|
| Lion's mane / shiitake | 15,000 | 500 | 325,000 | 240,000 | 85,000 |
| Hot peppers | 5,600 | 432 | 40,096 | 40,160 | −64 |
| Lemon verbena | 0 | 400 | 18,000 | 21,200 | −3,200 |
| Chamomile | 0 | 120 | 4,800 | 5,760 | −960 |
| Lavender | 0 | 100 | 3,500 | 4,500 | −1,000 |
| Saffron | 0 | 0.5 | 6,000 | 7,667 | −1,667 |
| Honey (620 lb) | — | — | 3,410 | 3,500 | −90 |

Table S22B. Joint revenue/operating-cost sensitivity across 18 hypothetical suitable sites. The scenario values are not probability intervals.

| Scenario | Revenue ($M/y) | Cost ($M/y) | Net ($M/y) | Change in DGA cost ($/trillion) |
|---|---:|---:|---:|---:|
| 70% yield, 80% price, 115% cost | 4.040 | 5.366 | −1.326 | +40.13 |
| Central | 7.215 | 5.810 | +1.404 | −42.49 |
| 125% yield, 120% price, 95% cost | 10.822 | 6.425 | +4.397 | −133.02 |

The central cost change is only $42.49/trillion on the 1,000-token/GPU-s normalization (multiply by 6.25 for the 160-token/GPU-s anchor), against the $996,372/trillion base; it does not materially change the comparative cost ranking. Base cost and existing $1.018 billion sales offsets are unchanged. Standalone sensitivity requires validated incremental costs and heat availability.

![Fig. S10. Specialty crop and honey pilot: central enterprise net contributions (A) and joint sensitivity across 18 hypothetical suitable locations (B). Negative net values are losses, not credits. No brand premium, pollination fee or additional carbon credit assumed beyond the explicit producer price assumptions.](FigS10_specialty_crops.png){width=95%}

Evidence and sources: University of Washington Elisabeth C. Miller Library, Growing saffron in the PNW, https://depts.washington.edu/hortlib/pal/growing-saffron-in-the-pnw/ ; UVM North American Center for Saffron Research and Development, https://www.uvm.edu/~saffron/pages/about.html ; UVM Extension, Saffron: World's Most Expensive Spice, https://www.uvm.edu/extension/news/saffron-worlds-most-expensive-spice ; saffron review, J. Agric. Food Res. (2025), doi:10.1016/j.jafr.2025.101970; drying and harvest labor, Molecules 26, 6954 (2021), doi:10.3390/molecules26226954; floral resource assessment, doi:10.17930/ans2023266 ; Cornell Small Farms, Smart Marketing for Specialty Mushrooms (2023), https://smallfarms.cornell.edu/2023/04/smart-marketing-for-specialty-mushrooms/ ; Cornell indoor production https://smallfarms.cornell.edu/resources/indoor-production/ ; Montana State University, German chamomile trials, https://agresearch.montana.edu/warc/research_current/research_past/herbsandoils/chamomile.html ; lavender yield review, Plants 12, 357 (2023), doi:10.3390/plants12020357; USDA NASS Honey, March 2026, p. 3, https://esmis.nal.usda.gov/sites/default/release-files/795818/hony0326.pdf ; WDFW native pollinators, https://wdfw.wa.gov/species-habitats/living/habitat-at-home/pollinator-habitats ; WSDA pollinator habitat https://agr.wa.gov/departments/insects-pests-and-weeds/insects/apiary-pollinators/pollinator-health/pollinator-habitat ; WSU Leavenworth pollinator garden https://extension.wsu.edu/chelan-douglas/mg-home/demonstration-gardens/leavenworth-fish-hatchery-pollinator-garden/ ; WSDA commercial processors https://agr.wa.gov/departments/food-safety/food-safety/food-processors and honey guidance https://cms.agr.wa.gov/WSDAKentico/Documents/DO/RM/RM/40_SellingHoney.pdf . These sources anchor plausible crops and selected yields/prices, not the complete modeled enterprise budgets.
