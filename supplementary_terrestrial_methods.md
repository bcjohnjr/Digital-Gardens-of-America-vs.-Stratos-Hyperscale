---
title: "Supplementary Materials for: Computing that feeds, heats and employs its hosts — Digital Gardens of America versus the Stratos hyperscale campus"
---

Jonathan Karl Bily · Cloud Wash Laundry Corporation · jonathan@cloudwashlaundry.com · DGA-STRATOS-v1.6 · hourly status: RUN 2010-2025, 140160 h

**Contents:** Materials and Methods (S1); Table S1 network; Table S2 parameters; Table S3 gas ledgers; Table S4 budget; Tables S5–S7 river reaches, controlled comparison, wind profiles; Table S8 heat uses; Table S9 community carbon; Table S10 IT water (freshwater vs river); Table S11 training simulation; Table S12 rejection order; Figs. S1–S2; Free From Fentanyl charter (S5); recovery housing (S6); animal shelter and adoption center (S7); Low Carbon Cannabis certification standard (S8); Digital Gardens & Farms Data Centers certification and consumer insistence (S9); Stratos chronology (S10); limitations register (S11); how to reproduce (S12).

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
- daily charge, discharge and level of a pit thermal store (34.8 kWh/m^3^ for 60→30 °C; 10% annual loss; US$33/m^3^ (*62*), annualized over 30 years at 7%, so it is built only where the heat it moves is worth more than it costs at US$60/MWh);
- daily rejection.

Must-serve uses (free hot water, connected space heat, free-food greenhouses, free seafood, cannabis, digesters, distillation) are met every day or drawn from a heavily penalized back-up boiler, which was never used. Each elastic use must receive at least 95% of its annual demand, so nothing is oversized. The objective is to maximize delivered heat, less the store's cost. HiGHS solves each node in seconds.

*Asparagopsis.* The market is half of the region's confined dairy and feedlot cattle. That is 500,000 head in Washington (all cattle 1.12 million on 1 January 2025 (*58*)) plus an assumed 1.2 million in Oregon and Idaho. Each animal eats 18 kg of dry matter a day, dosed at 0.25% (*57*). Raceways yield an assumed 8 g dry weight per m^2^ per day and need 400 kWh~th~/m^2^ a year. Drying removes 7.3 t of water per t of dry seaweed at 1.1 MWh~th~/t. The raceways take nutrient-rich effluent from the marine seafood farms. At 4% tissue nitrogen they remove about 0.56 t of N per 1,000 t of seaweed, so they scrub roughly half of the farms' nitrogen; the rest is denitrified. The seaweed water is separate from chloraminated potable water.

*Manure digesters.* 75,000 Lower Yakima Valley dairy cows (assumption) are modeled with daily scraping or flush collection into covered digesters heated from the loop. Each cow avoids 70 kg CH~4~ a year from storage at 80% capture (*63*). Gas tightness is maintained by continuous fence-line methane sensors, quarterly optical gas imaging and drone surveys, and 24-hour repair; residual leakage is 1% of produced methane. The 2026 UC Riverside study shows that a single large leak can erase a digester's benefit (*63*). Upgraded biomethane (3.3 MWh per cow per year) is delivered free to residents through the existing gas network.

*Rejection (v1.6; Table S12).* Heat the uses cannot take is rejected daily, in this order:

1. **Dryers run empty.** The dryers installed for farm drying, lumber kilns and seaweed drying (204 MW in total, sized to their peak drying duty) blow loop-heated air through an empty chamber whenever they are idle. This uses no water and needs about 0.025 kWh of fan power per kWh. The peak rejection need is 1,389 MW, so dryers sized for drying cannot carry it alone. A five-fold oversize is tested.
2. **Closed in-river liquid-to-liquid exchangers.** Plate or tube bundles on the riverbed at each node, or at the end of the 2–3-km return pipes for Kelso, Woodland and Ridgefield, carry loop water; no river water is pumped or withdrawn. They are limited to each node's daily allowance under WAC 173-201A-602 (below) and are closed when the river is at its criterion. Peak duty is 1,224 MW. At U = 500 W m^-2^ K^-1^ and a 12-K mean temperature difference this needs about 20 ha of exchanger surface, with anti-fouling design for invasive mussels and fish-safe approach velocities.
3. **Dry coolers.** These carry the rest, mainly on summer days when the rivers are closed. At 60 °C supply they can reject heat in every hour of Washington's climate without water.

*Does a riverbed outfall prevent evaporation?* No. Warm water is buoyant and mixes upward, and the added heat can leave the river only through its surface, by evaporation, conduction and long-wave radiation, or by being carried to the sea. A deep outfall lowers the near-field temperature but not the total heat to be lost. We therefore follow the heat downstream. Surface exchange is linearized, K = 4εσT^3^ + f(U)(de~s~/dT + γ) with f(U) = 9.2 + 0.46U^2^ W m^-2^ mb^-1^ at U = 3 m/s. The latent share f(U)·de~s~/dT ÷ K is about 0.45–0.55. The excess heat decays with time constant τ = ρc~p~h/K. The share dissipated before the Pacific is 1 − exp(−t/τ), using the travel times and mean depths in Table S2:

- 19% at Vancouver;
- 55% at the Tri-Cities;
- 100% on the shallow Yakima.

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

**Loop hydraulics.** River water through the exchangers is q = Q~river~ / (ρc~p~ΔT~loop~), with ΔT~loop~ = 5 K. Pumping power is ρgH~p~q/η, with a head H~p~ of 15 m and efficiency η of 0.75, and is added to the hourly load. The loops move a mean of 0 m^3^/s (99th percentile 0 m^3^/s) and use 0.00 TWh/yr of pumping electricity. Intakes would need fish screens meeting state and NMFS criteria. Capital costs are screening allowances, not engineering estimates.

**Receiving waters.** Kelso, Woodland and Ridgefield discharge to the Columbia mainstem through 2-, 3- and 3-km return pipes, whose capital cost is included, rather than to the Cowlitz, Lewis or Lake rivers.

**Gauges and temperature metric.** Each segment lists candidate USGS gauges; the first with data is used (Table S5). Washington's criteria are daily maxima, so the model uses USGS daily-maximum temperature (statistic 00001) wherever those files exist. Otherwise it uses the daily mean plus a stated diel offset (0.5 °C for the Columbia, 1.5 °C for the Yakima). Missing days are filled from a 31-day-smoothed day-of-year climatology of the same gauge, and observed shares are reported. In these results the lower Columbia uses daily mean + 0.5 C (no daily-maximum file). All river results are screening estimates of physical and regulatory headroom, not permitted discharge allocations. Actual permits depend on mixing-zone studies, TMDL wasteload allocations and Clean Water Act §316(a)/(b).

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

Results are in Table S7.

**S1.5c Wind validation.** Once BPA files are present, the calibrated ERA5 fleet is compared with BPA balancing-authority wind output. Hourly, daily, monthly and diurnal correlations are reported, with BPA capacity approximated by a rolling 30-day 99.5th percentile. Status: BPA files not present - run: py dga_fetch_wind.py --only bpa.

**S1.5d Controlled comparison (Table S6).** Six cells share identical facility electricity (same IT work and PUE) and the same 9.8 TWh~th~/yr of heat services. *Central* campuses supply that heat in one of two ways: from gas boilers at 90% efficiency (with upstream methane at 1%), or from electric heat pumps with a seasonal COP of 3 (tested at 2.5–3.5). *Distributed* nodes supply it directly from the 60 °C server loop, with no heat pumps and no electricity. Power is either Stratos-type gas (combined cycle, 350 kg/MWh) or DGA's dispatched portfolio. Community electric loads and EV tailpipe savings are excluded.

**S1.5e Transmission.** The dispatch is a copper-plate energy balance. Power flow, N−1 contingency analysis, congestion and interconnection queues were not modeled. Zero unserved energy is therefore conditional on unconstrained delivery of the modeled resources and imports to the 18 nodes.

A two-zone screen splits the network into West (Lower Columbia, Metro Columbia, Gorge) and East (Yakima Basin, Tri-Cities), with batteries, engines and imports sited with load. The East generates 88% of wind energy, while the West carries 48% of load. The East-to-West transfer needed is 438 MW on average, 1,182 MW at the 99th percentile and 1,265 MW at maximum, and exceeds 1 GW in 13,877 of 140,160 hours.

**S1.5f Renewable fuels.** HVO use averages 443 ML/yr (117 million gal/yr). That is 2.4% of U.S. renewable-diesel capacity (4.97 billion gal/yr on 1 January 2026) and 6.4% of West Coast (PADD 5) capacity (1.827 billion gal/yr). The worst year uses 566 ML, and the worst 30 days 141 ML, which sets the on-site storage requirement. Using reference carbon intensities for tallow (18.96 g/MJ), the California average (≈36 g/MJ) and soybean oil with land-use change (52.8 g/MJ), DGA's inventory becomes 1.67, 1.93 and 2.19 Mt/yr respectively. Supply interruptions on the West Coast in 2024–2025 show that availability is a real risk.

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

| Segment (discharge order) | Criterion / increment | Flow gauge | Temp. gauge | Metric | Temp. observed | Mean flow m3/s | Days/yr at/above criterion | Days/yr closed by upstream DGA | Max upstream DGA warming (C) | Facility MW |
|---|---|---|---|---|---|---|---|---|---|---|
| Yakima upper | 21.0 C; t = 34/(T+9) | 12484500 | 12500450 | daily mean + 1.5 C (no daily-maximum file) | 8% | 68 | 3 | 0.0 | 0.00 | 446 |
| Yakima lower | 21.0 C; t = 34/(T+9) | 12508990 | 12507573 | daily mean + 1.5 C (no daily-maximum file) | 8% | 91 | 69 | 5.8 | 1.66 | 103 |
| Columbia Tri-Cities | 20.0 C; t = 34/(T+9) | 12472800 | 12514400 | daily mean + 0.5 C (no daily-maximum file) | 39% | 3,280 | 46 | 0.4 | 0.03 | 1,019 |
| Columbia Gorge (above Bonneville) | 20.0 C; t = 28/(T+7) | 14105700 | 14105700 | daily mean + 0.5 C (no daily-maximum file) | 100% | 4,868 | 75 | 0.0 | 0.05 | 22 |
| Columbia below Bonneville | 20.0 C; t = 28/(T+7) | 14105700 | 453439122223900 | daily mean + 0.5 C (no daily-maximum file) | 36% | 4,868 | 68 | 0.4 | 0.05 | 1,081 |
| Columbia lower (below Willamette) | 20.0 C; t = 28/(T+7) | 14144700 | 453439122223900 | daily mean + 0.5 C (no daily-maximum file) | 36% | 4,705 | 68 | 0.4 | 0.08 | 324 |

# Table S6. Controlled comparison (Mt CO2e/yr)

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

# Table S11. Frontier-model training across the 18 nodes (dga_network.py)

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

*Method.* GPUs per node = IT power ÷ 1.9 kW (1,371,395 in total). Fibre runs along the I-5, SR-14, I-84, I-82 and US-97 corridors, with route length equal to the digitized corridor length × 1.10 (982 km). Latency is 4.9 µs/km plus 5 µs per switch hop, and each route carries 8 lit pairs × 64 × 800G = 410 Tb/s. Cross-site gradient exchange is a bandwidth-optimal ring all-reduce over the 18 sites in geographic order: 2(S−1)/S × payload ÷ (bottleneck capacity × efficiency), plus 2(S−1) hop latencies. Spectrum-XGS efficiency is 90% of line rate. Off-the-shelf Ethernet is 90%/1.9, the vendor's stated multi-site NCCL advantage (*68*), treated as a claim. Synchronous training overlaps half of the all-reduce with the backward pass. DiLoCo (*69*) islands of ~16k GPUs process 1,000 tokens per GPU per inner step and exchange FP8 pseudo-gradients every 10 or 100 steps, with streaming overlap. Compute uses 5 PFLOPS FP8 dense per GPU at 35% MFU. These are hardware-throughput results. They are not convergence results, which for 84 DiLoCo islands are untested.

# Table S12. Rejection order: water, fan power and heat to the ocean

| Rejection order | Dryers run empty, TWh | In-river exchangers, TWh | Dry coolers, TWh | Fans/pumps, TWh | River water evaporated before the Pacific, thousand m3 | River heat reaching the Pacific, TWh |
|---|---|---|---|---|---|---|
| dry coolers only (v1.5) | 0.00 | 0.00 | 6.93 | 0.139 | 0 | 0.00 |
| empty dryers -> dry coolers | 0.73 | 0.00 | 6.20 | 0.142 | 0 | 0.00 |
| empty dryers -> in-river HX -> dry coolers (central) | 0.73 | 4.49 | 1.71 | 0.075 | 1,475 | 2.65 |
| in-river HX -> empty dryers -> dry coolers | 0.16 | 5.06 | 1.71 | 0.063 | 1,749 | 2.79 |
| dryers oversized x5 -> in-river HX -> dry coolers | 3.34 | 2.49 | 1.10 | 0.118 | 626 | 1.71 |

# Table S10. IT water consumption

| Case | (a) Freshwater drawn from supply, m3/yr | (b) River water evaporated in-stream, m3/yr | Withdrawal from rivers |
|---|---|---|---|
| DGA (sealed loop, PV cleaning; dryers, in-river exchangers, dry coolers) | 42,229 | 1,475,297 | none |
| Stratos-type gas at DGA's IT load, developer claim 2 gal/MWh | 168,835 | 0 | n/a |
| Stratos 7.5 GW, developer claim | 422,793 | 0 | n/a |
| Stratos 7.5 GW if NGCC cooling towers (sensitivity) | 41,856,480 | 0 | n/a |

# Table S7. Wind-profile uncertainty (portfolio re-optimized for each profile)

| Wind profile | Mean CF | Feasible | Wind GW | Solar GW | Storage GWh | Imports | Mt CO2e/yr | Central portfolio unserved (GWh, 16 yr) |
|---|---|---|---|---|---|---|---|---|
| ERA5 scaled to 32% (central) | 0.32 | yes | 7 | 6 | 8 | 13.6% | 1.77 | 0 |
| ERA5 scaled to 28% | 0.28 | yes | 7 | 8 | 8 | 13.6% | 1.87 | 6.6 |
| ERA5 scaled to 24% CF | 0.24 | yes | 6 | 10 | 16 | 12.2% | 1.87 | 81 |
| BPA observed shape | pending download (`--only v14`) | | | | | | | |
| NREL WIND Toolkit (site-level) | pending download (`--only wtk`) | | | | | | | |

# Table S1. Digital Gardens of America network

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

# Table S2. Parameters (dga_parameters.json)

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

# Table S3. Gas ledgers and DGA emissions by source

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

# Table S4. Screening budget (central case)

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

![Low Carbon Cannabis certification mark (supplied by the author)](Low_Carbon_Cannabis_Certification_Mark.png){width=40%}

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

![Digital Gardens & Farms Data Centers certification mark (supplied by the author)](Digital_Gardens_and_Farms_Certification_Mark.png){width=40%}

**What end users see, and the wording.** The mark is intended to be shown to end users of certified AI services: in the app, in an API response header and on invoices. It tells them that the computing serving them reduces rather than increases regional emissions. The current wording, "Decarbonized Community • Fossil Fuel Free • Zero Carbon • Locally Powered", needs qualification. DGA's IT inventory is 1.69 Mt CO~2~e/yr (76 kg/MWh), not zero. The network becomes net carbon-reducing (−1.68 Mt/yr) only when audited community reductions (3.37 Mt/yr) are counted, and still is without the seaweed credit (−0.70 Mt/yr). Under the FTC Green Guides (*65*), an unqualified "Zero Carbon" claim would need substantiation that this analysis does not provide. We recommend "Net Carbon-Reducing" or "Carbon-Reducing AI", with a link to the audited annual net figure and its basis. A facility may display the mark only in a year when its audited net is at or below zero.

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
