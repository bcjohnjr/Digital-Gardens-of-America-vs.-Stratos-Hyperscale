---
title: "Supplementary Materials for: Computing that feeds, heats and employs its hosts — Digital Gardens of America versus the Stratos hyperscale campus"
---

Jonathan Karl Bily · Cloud Wash Laundry Corporation · jonathan@cloudwashlaundry.com · {{VERSION}} · hourly status: {{STATUS}}

**Contents:** Materials and Methods (S1); Table S1 network; Table S2 parameters; Table S3 gas ledgers; Table S4 budget; Tables S5–S7 river reaches, controlled comparison, wind profiles; Table S8 heat uses; Table S9 community carbon; Table S10 IT water (freshwater vs river); Table S11 training simulation; Table S12 rejection order; Figs. S1–S2; Free From Fentanyl charter (S5); recovery housing (S6); animal shelter and adoption center (S7); Low Carbon Cannabis certification standard (S8); Digital Gardens & Farms Data Centers certification and consumer insistence (S9); Stratos chronology (S10); limitations register (S11); how to reproduce (S12).

# S1. Materials and Methods

**S1.1 Data.** `dga_fetch_wind.py` retrieves the following series for 2010–2025:

- **ERA5 weather** (Open-Meteo archive API, `models=era5`): hourly 100-m and 10-m wind speed, 100-m wind direction, 2-m temperature and global horizontal irradiance, at the 18 nodes and six candidate wind areas (Columbia Hills/Goldendale, Horse Heaven Hills, Rattlesnake Hills, Kittitas Valley, a Lower Columbia ridge, and the west Columbia Gorge).
- **BPA balancing-authority data:** wind generation and total load, resampled to hourly.
- **USGS river data:** daily discharge (00060) and water temperature (00010). Stations are found by bounding-box discovery around each node, with known Columbia, Cowlitz and Yakima stations as fall-backs.

Every request is logged in `dga_fetch_log.json`. The wind-area coordinates are resource points for screening, not sites with land rights.

**S1.2 Wind and solar.** ERA5 100-m speeds are first multiplied by a uniform factor β = {{WIND_BETA}} (raw fleet capacity factor {{WIND_RAW}}%), chosen by bisection so that the weighted fleet reproduces the 32% capacity factor of the Northwest wind fleet; β = {{WIND_BETA_LO}} gives the 28% sensitivity. Hub-height speed is v~120~ = v~100~ × (120/100)^α^, where α = ln(v~100~/v~10~) / ln 10, clipped to 0.05–0.40. A generic 8-MW curve applies (cut-in 3 m/s, rated 11.5 m/s, cut-out 25 m/s), less 12% for wake, availability and electrical losses. Wind capacity is split among the six areas in proportion to their area caps (7 GW in total). Solar capacity is split 70% to the Yakima Basin and Tri-Cities nodes and 30% to the western nodes, each share in proportion to node MW. PV output is CF = G/1000 × 1.10 × 0.84 × [1 − 0.0035 (T~cell~ − 25)], with T~cell~ = T~air~ + 0.03G.

**S1.3 Loads.** Each facility draws 85% of its listed MW. There are no heat pumps anywhere in DGA (v1.5), so heat services draw no electricity. Dry-cooler fans (0.02 kWh per kWh of rejected heat) follow the daily rejected heat from the heat model (S1.4). RAS (9.59 kWh/kg), greenhouse lighting (20 kWh/m^2^), *Asparagopsis* pumping and aeration (1.5 kWh/kg dry weight) and cannabis electricity are flat, scaled to the sizes the heat model selects. EV charging is placed mainly between 10:00 and 16:00 Pacific time.

**S1.4 Heat-use design without heat pumps (dga_thermal.py).** Warm-water direct liquid cooling returns 60 °C water from 75% of facility energy; the cascade returns at about 30 °C. Every use is fed directly from this loop through plate heat exchangers; no use is boosted. Daily demand shapes come from each node's ERA5 temperature (heating-degree days, base 18 °C): hot water 85% flat; space heat fully degree-day; greenhouses 25% flat; seafood 70% flat; *Asparagopsis* raceways (held at ~22 °C) plus drying 40% flat; discounted farm drying May–October, peaking in the August–September hop harvest; kilns, food-processing preheat and distillation flat.

*Caps.* Each use has a network-wide cap (Table S8), set as follows:

- Location-bound uses are assigned to their host nodes. Farm drying is 70% in the Yakima Basin and 30% at the Tri-Cities. Food-processing preheat is 60% at the Tri-Cities and 40% in the Yakima Basin. Lumber kilns are in Cowlitz County. Pulp-mill preheat is 70% Longview and 30% Camas. Manure digesters are in the Yakima Basin.
- Free services are assigned by population.
- Market greenhouses, market seafood and *Asparagopsis* are distributed in proportion to each node's annual surplus after the other uses.

*Optimization.* For each node a linear program over all {{HOURS}} hours, aggregated to days, chooses:

- daily heat delivered to each use;
- the size of each elastic use, up to its cap;
- daily charge, discharge and level of a pit thermal store (34.8 kWh/m^3^ for 60→30 °C; 10% annual loss; US$33/m^3^ (*62*), annualized over 30 years at 7%, so it is built only where the heat it moves is worth more than it costs at US$60/MWh);
- daily rejection.

Must-serve uses (free hot water, connected space heat, free-food greenhouses, free seafood, cannabis, digesters, distillation) are met every day or drawn from a heavily penalized back-up boiler, which was never used. Each elastic use must receive at least 95% of its annual demand, so nothing is oversized. The objective is to maximize delivered heat, less the store's cost. HiGHS solves each node in seconds.

*Asparagopsis.* The market is half of the region's confined dairy and feedlot cattle. That is 500,000 head in Washington (all cattle 1.12 million on 1 January 2025 (*58*)) plus an assumed 1.2 million in Oregon and Idaho. Each animal eats 18 kg of dry matter a day, dosed at 0.25% (*57*). Raceways yield an assumed 8 g dry weight per m^2^ per day and need 400 kWh~th~/m^2^ a year. Drying removes 7.3 t of water per t of dry seaweed at 1.1 MWh~th~/t. The raceways take nutrient-rich effluent from the marine seafood farms. At 4% tissue nitrogen they remove about 0.56 t of N per 1,000 t of seaweed, so they scrub roughly half of the farms' nitrogen; the rest is denitrified. The seaweed water is separate from chloraminated potable water.

*Manure digesters.* 75,000 Lower Yakima Valley dairy cows (assumption) are modeled with daily scraping or flush collection into covered digesters heated from the loop. Each cow avoids 70 kg CH~4~ a year from storage at 80% capture (*63*). Gas tightness is maintained by continuous fence-line methane sensors, quarterly optical gas imaging and drone surveys, and 24-hour repair; residual leakage is 1% of produced methane. The 2026 UC Riverside study shows that a single large leak can erase a digester's benefit (*63*). Upgraded biomethane (3.3 MWh per cow per year) is delivered free to residents through the existing gas network.

*Rejection (v1.6; Table S12).* Heat the uses cannot take is rejected daily, in this order:

1. **Dryers run empty.** The dryers installed for farm drying, lumber kilns and seaweed drying ({{DRYER_MW}} MW in total, sized to their peak drying duty) blow loop-heated air through an empty chamber whenever they are idle. This uses no water and needs about 0.025 kWh of fan power per kWh. The peak rejection need is {{DRYER_NEED}} MW, so dryers sized for drying cannot carry it alone. A five-fold oversize is tested.
2. **Closed in-river liquid-to-liquid exchangers.** Plate or tube bundles on the riverbed at each node, or at the end of the 2–3-km return pipes for Kelso, Woodland and Ridgefield, carry loop water; no river water is pumped or withdrawn. They are limited to each node's daily allowance under WAC 173-201A-602 (below) and are closed when the river is at its criterion. Peak duty is {{HX_MW}} MW. At U = 500 W m^-2^ K^-1^ and a 12-K mean temperature difference this needs about {{HX_HA}} ha of exchanger surface, with anti-fouling design for invasive mussels and fish-safe approach velocities.
3. **Dry coolers.** These carry the rest, mainly on summer days when the rivers are closed. At 60 °C supply they can reject heat in every hour of Washington's climate without water.

*Does a riverbed outfall prevent evaporation?* No. Warm water is buoyant and mixes upward, and the added heat can leave the river only through its surface, by evaporation, conduction and long-wave radiation, or by being carried to the sea. A deep outfall lowers the near-field temperature but not the total heat to be lost. We therefore follow the heat downstream. Surface exchange is linearized, K = 4εσT^3^ + f(U)(de~s~/dT + γ) with f(U) = 9.2 + 0.46U^2^ W m^-2^ mb^-1^ at U = 3 m/s. The latent share f(U)·de~s~/dT ÷ K is about 0.45–0.55. The excess heat decays with time constant τ = ρc~p~h/K. The share dissipated before the Pacific is 1 − exp(−t/τ), using the travel times and mean depths in Table S2:

- {{LOWCOL_DISS}}% at Vancouver;
- {{TRI_DISS}}% at the Tri-Cities;
- {{YAKN_DISS}}% on the shallow Yakima.

Water temperature is approximated by the 30-day mean air temperature plus 1 °C. Heat that reaches the ocean evaporates seawater, which is not a freshwater loss.

**S1.4a Chloraminated hot water.** Potable hot water is delivered at about 55 °C, below the 60 °C storage temperature usually used against *Legionella*. It is therefore dosed with monochloramine at 1–3 mg/L as Cl~2~ in a secondary loop separated from the server loop by double-wall heat exchangers. Hospital programs have used this method to control *Legionella* in hot water (*60, 61*). Conditions are:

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
- *Cannabis:* the low end of the U.S. indoor range (*27*).

These are avoided emissions under the GHG Protocol's comparative-impact guidance (*64*); they are not subtracted from any inventory except in the clearly labelled "net" line.

**S1.4c IT water (Table S10).** Two quantities are reported and never added without saying so. (a) *Freshwater drawn from supply* (wells, springs, utilities, water rights) and consumed to run the IT. (b) *River water evaporated in-stream* by heat from the in-river exchangers (S1.4), which involves no withdrawal and comes from rivers flowing to the Pacific. USGS counts such forced evaporation from once-through cooling as consumption (*67*). We report it separately because it does not draw on a supply that others hold rights to, except on the Yakima, an over-allocated basin where almost all added heat evaporates. DGA's components of (a) are:

- sealed-loop make-up of 0.5 L/MWh of facility energy;
- PV cleaning at 1 gal/MWh (*26*).

Wind and engine radiators consume none. Stratos's figure is the developer's stated 2 gal/MWh for the closed recycle loop (*66*), applied to its generation. The sensitivity applies the median for combined-cycle plants with cooling towers, 198 gal/MWh (*26*). Upstream water for gas, fuels and equipment is excluded for both.

**River allowance: reach rules and discharge order.** Rivers are represented as six segments in the order water flows through them: the Yakima upper and lower segments; the Columbia at the Tri-Cities, where the Yakima joins; the Gorge above Bonneville; the Columbia below Bonneville; and the lower Columbia below the Willamette (`dga_river_map.json`). Criteria follow WAC 173-201A-602 Table 602:

- Yakima mainstem: 21.0 °C one-day maximum (1-DMax), with increments t = 34/(T+9);
- Columbia from the Oregon border to Priest Rapids (Tri-Cities): 20.0 °C 1-DMax, with t = 34/(T+9);
- Columbia from the mouth to the border: 20.0 °C 1-DMax, with the general point-source increment t = 28/(T+7) (WAC 173-201A-200(1)(c)).

For each day and segment, DGA heat discharged upstream raises the background temperature by ΔT~up~ = ΣQ~up~ / (ρc~p~Q). This assumes full mixing and no loss to the atmosphere, which is conservative. The segment allowance is

> Q~allow~ = ρc~p~Q × min[ 0.25 × min( t(T + ΔT~up~), H ), H ],   where H = max(C − T − ΔT~up~, 0),

where C is the criterion. The allowance is shared among a segment's nodes by facility MW. Because each increment is capped at the remaining headroom H, neither a mixing-zone edge nor the fully mixed river can exceed the criterion; at 19.99 °C, for example, the allowance is 10.45 MW per 1,000 m^3^/s.

At or above the criterion no DGA warming is allowed. Table 602 permits up to 0.3 °C when natural conditions exceed the criterion, but EPA disapproved Washington's general allowable-human-contribution provision (WAC 173-201A-200(1)(c)(i)) in November 2021. The central case therefore uses zero; a switch (`river.warm_allowance_enabled`) tests a 0.03 °C share. When propagating heat downstream, each node is assumed to discharge the smaller of its allowance and its mean residual heat. The Yakima's outflow enters the Columbia at the Tri-Cities. Supplemental spawning-period criteria (WAC 173-201A-200(1)(c)(iv); Ecology publication 06-10-038) were not modeled.

**Loop hydraulics.** River water through the exchangers is q = Q~river~ / (ρc~p~ΔT~loop~), with ΔT~loop~ = 5 K. Pumping power is ρgH~p~q/η, with a head H~p~ of 15 m and efficiency η of 0.75, and is added to the hourly load. The loops move a mean of {{LOOP_Q}} m^3^/s (99th percentile {{LOOP_Q99}} m^3^/s) and use {{PUMP}} TWh/yr of pumping electricity. Intakes would need fish screens meeting state and NMFS criteria. Capital costs are screening allowances, not engineering estimates.

**Receiving waters.** Kelso, Woodland and Ridgefield discharge to the Columbia mainstem through 2-, 3- and 3-km return pipes, whose capital cost is included, rather than to the Cowlitz, Lewis or Lake rivers.

**Gauges and temperature metric.** Each segment lists candidate USGS gauges; the first with data is used (Table S5). Washington's criteria are daily maxima, so the model uses USGS daily-maximum temperature (statistic 00001) wherever those files exist. Otherwise it uses the daily mean plus a stated diel offset (0.5 °C for the Columbia, 1.5 °C for the Yakima). Missing days are filled from a 31-day-smoothed day-of-year climatology of the same gauge, and observed shares are reported. In these results the lower Columbia uses {{TEMP_METRIC}}. All river results are screening estimates of physical and regulatory headroom, not permitted discharge allocations. Actual permits depend on mixing-zone studies, TMDL wasteload allocations and Clean Water Act §316(a)/(b).

**Weather record.** The 2010–2025 record is normalized to 365-day years: the four leap days (2012, 2016, 2020, 2024; 96 hours) are omitted, giving 140,160 hours.

**S1.5 Dispatch.** Each hour:

- **Surplus** (renewables above load) charges the battery (round-trip efficiency 88%, four-hour duration), then is exported up to 1,500 MW, then curtailed.
- **Deficit** is met in order from the battery, then digester biogas engines, then firm grid imports (up to 1,200 MW), then engines burning B100 and HVO (1,800 MW of engines in total; annual caps of 40 ML B100 and 600 ML HVO), then pausing flexible computing (up to 50% of facility load). Anything left is unserved.

The sizing grid covers 3–7 GW of wind, 2–12 GW of solar and 4–24 GWh of storage. It selects the lowest annualized cost subject to zero unserved energy in every year and imports of at most 15%. The sensitivities are wind −10%, import capacity halved and fuel caps halved.

**S1.5a Equal service.** The gas comparator and every per-MWh value use the electricity actually dispatched hourly ({{SVC_TWH}} TWh/yr). The headline gap is therefore a pure power-source effect: {{SVC_TWH}} TWh × ({{GAS_KG}} − {{DGA_KG}}) kg/MWh = {{GAP}} Mt/yr. No heat services are credited inside it.

**S1.5b Wind uncertainty.** The portfolio search is repeated from scratch for each alternative wind profile, rather than re-running the central portfolio:

- ERA5 scaled to a 28% capacity factor;
- ERA5 scaled to a 24% capacity factor;
- BPA's observed fleet shape scaled to 32%, once the BPA files are present;
- NREL WIND Toolkit wind at the six areas (2-km resolution, unscaled, 2010–2014), once those files are present.

Results are in Table S7.

**S1.5c Wind validation.** Once BPA files are present, the calibrated ERA5 fleet is compared with BPA balancing-authority wind output. Hourly, daily, monthly and diurnal correlations are reported, with BPA capacity approximated by a rolling 30-day 99.5th percentile. Status: {{BPA}}.

**S1.5d Controlled comparison (Table S6).** Six cells share identical facility electricity (same IT work and PUE) and the same {{HEAT_DEL}} TWh~th~/yr of heat services. *Central* campuses supply that heat in one of two ways: from gas boilers at 90% efficiency (with upstream methane at 1%), or from electric heat pumps with a seasonal COP of 3 (tested at 2.5–3.5). *Distributed* nodes supply it directly from the 60 °C server loop, with no heat pumps and no electricity. Power is either Stratos-type gas (combined cycle, {{GAS_KG}} kg/MWh) or DGA's dispatched portfolio. Community electric loads and EV tailpipe savings are excluded.

**S1.5e Transmission.** The dispatch is a copper-plate energy balance. Power flow, N−1 contingency analysis, congestion and interconnection queues were not modeled. Zero unserved energy is therefore conditional on unconstrained delivery of the modeled resources and imports to the 18 nodes.

A two-zone screen splits the network into West (Lower Columbia, Metro Columbia, Gorge) and East (Yakima Basin, Tri-Cities), with batteries, engines and imports sited with load. The East generates {{EAST_WIND}}% of wind energy, while the West carries {{WEST_LOAD}}% of load. The East-to-West transfer needed is {{TR_MEAN}} MW on average, {{TR_P99}} MW at the 99th percentile and {{TR_MAX}} MW at maximum, and exceeds 1 GW in {{TR_HRS}} of 140,160 hours.

**S1.5f Renewable fuels.** HVO use averages {{HVO_ML}} ML/yr ({{HVO_MGAL}} million gal/yr). That is {{HVO_US}}% of U.S. renewable-diesel capacity (4.97 billion gal/yr on 1 January 2026) and {{HVO_P5}}% of West Coast (PADD 5) capacity (1.827 billion gal/yr). The worst year uses {{HVO_WORST}} ML, and the worst 30 days {{HVO_30}} ML, which sets the on-site storage requirement. Using reference carbon intensities for tallow (18.96 g/MJ), the California average (≈36 g/MJ) and soybean oil with land-use change (52.8 g/MJ), DGA's inventory becomes {{CI_TALLOW}}, {{CI_CA}} and {{CI_SOY}} Mt/yr respectively. Supply interruptions on the West Coast in 2024–2025 show that availability is a real risk.

**S1.6 Pre-dispatch screen.** Until the hourly data are in hand, DGA's carbon is bounded by an annual energy balance. Imports supply 5%, 10% or 15% and renewable fuel 1%, 3% or 5% of energy; the rest comes from wind and solar split 65:35, oversized by 10%. Storage equals two hours of mean load. Life-cycle factors are listed in Table S2.

**S1.7 Gas ledgers.**

- Fuel: E~fuel~ = E~el~ / η~HHV~.
- CO~2~: 52.91 kg/MMBtu.
- Upstream CH~4~: 18.5 kg/MMBtu × L/(1 − L) × 29.8, where L is the leakage rate.
- Non-electric heat: E~fuel~ − E~el~.

The ledgers exclude construction, CCS and pipelines.

**S1.8 Economics.** Capital costs are converted to annual payments with a capital recovery factor at a 7% discount rate over 25 years (8 years for vehicles, 30 for the shelter building). All prices are author assumptions, listed in Table S2. The gas comparator assumes combined-cycle capital of $2,200/kW at a 15% reserve margin, gas at $3.50/MMBtu and O&M of $6/MWh.

# Figure S1

![**Fig. S1. Adequacy.** (**A**) Mean monthly supply, 2010–2025. (**B**) The hardest 14 days.](FigS_adequacy.png){width=95%}

# Figure S2

![**Fig. S2. Permanent operating jobs.** DGA figures are bottom-up assumptions; the Stratos figure is the developer's reported figure.](Figure_6_jobs.png){width=85%}

# Table S5. River reaches: data coverage and limits

{{RIVER_TABLE}}

# Table S6. Controlled comparison (Mt CO2e/yr)

{{DECOMP_TABLE}}

# Table S8. Heat uses sized by the daily linear program (no heat pumps)

{{HEAT_TABLE}}

Sensitivity: doubling every market cap delivers {{HEAT_X2}} TWh/yr ({{HEAT_X2_PCT}}% of recoverable heat) with {{PTES_X2}} TWh of pit storage.

# Table S9. Host-community emissions reductions, DGA versus Stratos

{{COMMUNITY_TABLE}}

Seaweed effect 20–60%: total {{COMM_LO}}–{{COMM_HI}} Mt/yr. Without the seaweed credit: {{COMM_NOSW}} Mt/yr.

# Table S11. Frontier-model training across the 18 nodes (dga_network.py)

{{TRAINING_TABLE}}

*Method.* GPUs per node = IT power ÷ 1.9 kW ({{GPUS}} in total). Fibre runs along the I-5, SR-14, I-84, I-82 and US-97 corridors, with route length equal to the digitized corridor length × 1.10 ({{FIB_KM}} km). Latency is 4.9 µs/km plus 5 µs per switch hop, and each route carries 8 lit pairs × 64 × 800G = {{RING_TB}} Tb/s. Cross-site gradient exchange is a bandwidth-optimal ring all-reduce over the 18 sites in geographic order: 2(S−1)/S × payload ÷ (bottleneck capacity × efficiency), plus 2(S−1) hop latencies. Spectrum-XGS efficiency is 90% of line rate. Off-the-shelf Ethernet is 90%/1.9, the vendor's stated multi-site NCCL advantage (*68*), treated as a claim. Synchronous training overlaps half of the all-reduce with the backward pass. DiLoCo (*69*) islands of ~16k GPUs process 1,000 tokens per GPU per inner step and exchange FP8 pseudo-gradients every 10 or 100 steps, with streaming overlap. Compute uses 5 PFLOPS FP8 dense per GPU at 35% MFU. These are hardware-throughput results. They are not convergence results, which for {{TR_WORKERS}} DiLoCo islands are untested.

# Table S12. Rejection order: water, fan power and heat to the ocean

{{REJECTION_TABLE}}

# Table S10. IT water consumption

{{WATER_TABLE}}

# Table S7. Wind-profile uncertainty (portfolio re-optimized for each profile)

{{WIND_TABLE}}

# Table S1. Digital Gardens of America network

Source: digitalgardens.us network table. The Longview row is inferred from the network totals (651,086 residents; 2,995.00 MW) and the 2020 census count of 37,818; the author should confirm it.

{{NETWORK_TABLE}}

# Table S2. Parameters (dga_parameters.json)

{{PARAM_TABLE}}

# Table S3. Gas ledgers and DGA emissions by source

{{STRATOS_TABLE}}

# Table S4. Screening budget (central case)

{{BUDGET_TABLE}}

# S5. "Free From Fentanyl" recovery-employment program — charter (draft)

**Purpose.** To give people in recovery from opioid use disorder (OUD) and other substance use disorders what most sustains recovery: a job, a home, people who count on them, and a reason to get up in the morning.

**Priority hiring.** Thirty percent of hires at every node are reserved for program participants. The steady-state cohort is about {{PART}} employees, with about {{NEWPART}} new participants each year. Applicants qualify through a certified treatment provider, a recovery community organization, drug court or a self-referral confirmed by a clinician. The job description and wage are the same as for every other hire.

**Staying in priority status.** A participant keeps priority status while they (i) abstain from illicit drugs and from non-prescribed use of controlled medications, and (ii) follow a written recovery plan agreed with their clinician and peer coach. Medications for opioid use disorder (methadone, buprenorphine, naltrexone) taken as prescribed **are** recovery and are never treated as a violation. This is required by the ADA (EEOC 2020; DOJ 2022) and is clinical best practice. Whether cannabis is allowed is decided by the participant's clinical plan, not by the employer. ESSB 5123 bars hiring discrimination based on off-duty cannabis use except for safety-sensitive positions.

**Support.**

- {{COACH}} certified peer recovery coaches (one per 25 participants).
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

**Budget (central).** ${{REC_USD}} million/yr in total, including ${{HOUSE_USD}} million/yr for free supervised housing (range ${{HOUSE_LO}}–{{HOUSE_HI}} million).

*Legal note:* this charter is a design proposal, not legal advice. Preferential hiring of people in recovery, drug-testing rules, the Washington Fair Chance Act and 42 CFR Part 2 should be reviewed by employment counsel in Washington before launch.

# S6. Free supervised recovery housing

- **Size:** {{BEDS}} beds in {{HOUSES}} homes of about 10 beds each. Of these, {{BEDS_P}} are for first-year participants and {{BEDS_C}} are open to other residents in recovery (0.5 per 1,000 residents). There is no rent.
- **Model:** National Alliance for Recovery Residences (NARR) Level III ("supervised"; Washington Type S), which in Washington is a treatment-level setting licensed by the Department of Health. Peer-run Level I homes (Oxford House) and managed Level II homes, accredited by the Washington Alliance for Quality Recovery Residences (WAQRR), serve residents moving on to more independent living.
- **Staffing:** a paid house manager in each home; counseling is linked to the participant's treatment provider. Residents who take MOUD are admitted.
- **Cost:** $1,500 per bed-month all-in (lease, house manager, utilities), range $1,000–2,500. Total ${{HOUSE_USD}} million/yr (range ${{HOUSE_LO}}–{{HOUSE_HI}} million). Heat and hot water come free from the computing loop.
- **Evidence:** randomized trial of Oxford House versus usual aftercare: lower substance use, higher income and lower incarceration at 24 months (Jason et al. 2006).

# S7. Animal shelter and adoption center

- **Facility:** one network center of about 8,000 sq ft, with a clinic, kennels, cattery and adoption rooms. Capital cost ${{SH_CAPEX}} million; heated by the data-center loop.
- **Staff:** one veterinarian (DVM) and one veterinary assistant. If intake exceeds about 1,200 animals a year, a shelter coordinator should be added.
- **Running cost:** ${{SH_USD}} million/yr, including the annualized building cost, about {{SH_ANIMALS}} animals a year at $250 each, and overheads.
- **Volunteers:** Free From Fentanyl participants may volunteer about 2 h/week (≈{{SH_VOL}} people and {{SH_HRS}} h/yr, equivalent to about {{SH_FTE}} full-time staff). Volunteering is never required. Its purpose is responsibility, bonding and routine. Animal-assisted therapy has improved the therapeutic alliance in residential addiction treatment (Wesley et al. 2009), but shelter volunteering itself is untested as a relapse-prevention measure. It will be evaluated within S5.

# S8. LOW CARBON CANNABIS certification standard (draft v1)

![Low Carbon Cannabis certification mark (supplied by the author)](Low_Carbon_Cannabis_Certification_Mark.png){width=40%}

1. **Scope:** dried cannabis flower and products made from it, licensed under Washington Revised Code 69.50 (or the equivalent law of another state where the product is legal).
2. **Ceiling:** at most **300 kg CO~2~e per kg** of dried flower, cradle-to-gate, under ISO 14067. The boundary covers electricity, heat, CO~2~ enrichment, nutrients, growing media, packaging and inbound transport.
3. **Heat:** no fossil fuel may be burned for space heating, dehumidification or drying. Allowed heat sources are waste heat (such as data-center loops), heat pumps, solar thermal or certified biogas.
4. **Electricity:** 100% hourly-matched renewable or low-carbon supply, or the grid factor for the location, whichever is higher in the calculation.
5. **CO~2~ enrichment:** biogenic CO~2~ (digesters or fermentation) or captured CO~2~ only; no CO~2~ from burning fossil gas on site.
6. **Verification:** an annual third-party life-cycle assessment and audit; the certifier may not be the producer. Results are published.
7. **Use of the mark:** licensed by the certifier to compliant lots, which carry lot codes.
8. **Registration route:** the U.S. Patent and Trademark Office refuses federal registration for marks covering marijuana goods (Examination Guide 1-19). Options are Washington state certification-mark registration (Revised Code of Washington 19.77), and a federal filing limited to hemp goods (≤0.3% THC). Counsel should advise; this is not legal advice.

DGA screen: {{CN_KG}} kg CO~2~e/kg ({{CN_T}} t/yr from 10 ha), compared with 2,283–5,184 kg/kg for U.S. indoor production (Summers et al. 2021).

# S9. Digital Gardens & Farms Data Centers certification and consumer insistence

![Digital Gardens & Farms Data Centers certification mark (supplied by the author)](Digital_Gardens_and_Farms_Certification_Mark.png){width=40%}

**What end users see, and the wording.** The mark is intended to be shown to end users of certified AI services: in the app, in an API response header and on invoices. It tells them that the computing serving them reduces rather than increases regional emissions. The current wording, "Decarbonized Community • Fossil Fuel Free • Zero Carbon • Locally Powered", needs qualification. DGA's IT inventory is {{IT_DGA}} Mt CO~2~e/yr ({{DGA_KG}} kg/MWh), not zero. The network becomes net carbon-reducing ({{NET}} Mt/yr) only when audited community reductions ({{COMM}} Mt/yr) are counted, and still is without the seaweed credit ({{NET_NOSW}} Mt/yr). Under the FTC Green Guides (*65*), an unqualified "Zero Carbon" claim would need substantiation that this analysis does not provide. We recommend "Net Carbon-Reducing" or "Carbon-Reducing AI", with a link to the audited annual net figure and its basis. A facility may display the mark only in a year when its audited net is at or below zero.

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

1. **Wind calibration.** ERA5 speeds are scaled uniformly (β = {{WIND_BETA}}). Validation against BPA data is {{BPA_R}}. Site-level wind measurement campaigns are needed before any of the wind areas could be treated as bankable.
1a. **River temperatures.** Daily-maximum records are pending ({{TEMP_METRIC}} used). Yakima temperature records are {{OBS_YAK}}% observed and Tri-Cities records {{OBS_TRI}}%; the rest is climatology. Supplemental spawning-period criteria were not modeled.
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
