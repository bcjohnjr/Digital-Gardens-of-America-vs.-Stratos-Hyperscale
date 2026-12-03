---
title: "Heat-sharing AI computing cuts carbon, freshwater use and community emissions versus Stratos"
---

**Authors:** Jonathan Karl Bily^1^\*

^1^Cloud Wash Laundry Corporation, USA. \*Corresponding author. Email: jonathan@cloudwashlaundry.com

**One-sentence summary:** Against Utah's gas-powered Stratos campus, 3 GW of AI computing spread across 18 Washington towns emits {{IT_RED}}% less IT carbon, draws {{W_RED}}% less freshwater and, by heating homes, farms and food plants, cuts its host communities' emissions by {{COMM}} Mt CO~2~e a year.

## Abstract

We compared Digital Gardens of America (DGA), 2,995 MW of AI computing across 18 Washington towns, with Utah's gas-powered Stratos campus over 16 weather years. DGA's IT emits {{IT_DGA}} Mt CO~2~e/yr, against {{IT_GAS}} Mt for Stratos-type gas at the same load and {{IT_S75}} Mt for Stratos at 7.5 GW. It draws {{W_RED}}% less freshwater from supply and withdraws no river water, though its riverbed heat exchangers evaporate {{W_RIVER}} million m^3^/yr in-stream. Its 60 °C server loops, with no heat pumps, deliver {{HEAT_UTIL}}% of recoverable heat to homes, greenhouses, seaweed raceways, dryers and food processors. With free vehicles, fuel and food, this cuts host-community emissions by {{COMM}} ({{COMM_LO}}–{{COMM_HI}}) Mt/yr; Stratos documents none. Net, DGA lowers regional emissions by {{NET_ABS}} Mt/yr but needs a ${{DEFICIT}}-billion annual subsidy.

## Introduction

Local opposition has become a binding constraint on data-center construction. At least 75 U.S. projects worth about $130 billion were blocked or delayed in the first quarter of 2026 (*13*), and a further 45 projects worth about $68 billion in the second quarter (*14*). In a March 2026 survey, 71% of Americans opposed construction of an AI data center in their area; opponents mostly cited resource use (*15*).

The Stratos project in Box Elder County, Utah, has become a national example. County commissioners approved it unanimously on 4 May 2026 despite opposition from hundreds of residents (*4*), after consenting to the state Military Installation Development Authority (MIDA) initiating it (*51*). Residents' referendum applications were rejected and are under appeal (*5, 6, 51*). A poll found 71% of county voters opposed (*7*), and the water right drew nearly 4,000 protests (*8*). A water-right application describes 11 data-center clusters and fifteen 500-MW natural-gas generating blocks (7.5 GW), with up to 9 GW at full build-out (*9, 10*). The developer states that the campus will not cool by evaporation and will use about two gallons of water per megawatt-hour (*66*).

Digital Gardens of America (DGA) proposes the opposite architecture (*45*). It distributes 2,995 MW of facility capacity (≈{{IT_GW}} GW of IT load) across 18 Washington communities in proportion to their 651,086 residents. Server heat is a product, not a waste: it heats homes and greenhouses, warms raceways of the red seaweed *Asparagopsis* that scrub nutrients from seafood farms, and dries that seaweed into a cattle supplement that suppresses enteric methane (*57*). The nodes also give residents free produce, seafood, hot water, biogas, electric vehicles or hybrids and charging, and subsidize renewable fuel; and they hire people in recovery first. The author is the proponent of DGA (see Competing interests); every input and the code are public.

We compare DGA with Stratos on three outcomes: (i) the carbon emitted to run the IT, (ii) the water consumed to run the IT and (iii) the change in emissions of the host communities. We also ask how much server heat can be used without heat pumps and whether renewable supply with firm backup can serve the network through 16 real years of weather.

## Approach

The model simulates each of the {{HOURS}} hours of 2010–2025 using ERA5 reanalysis weather at the 18 nodes and six candidate wind areas (*16, 17*) and daily USGS river records (*19*); leap days are omitted. ERA5 underestimates wind in the Columbia Gorge (*49*), so speeds were scaled by {{WIND_BETA}} to reproduce the ≈32% capacity factor of the Northwest fleet (*48*); the portfolio was re-optimized at 28% and 24%. Validation against Bonneville Power Administration records is {{BPA_R}}.

**Power.** A least-cost search over wind, solar PV and four-hour batteries requires zero unserved energy in every hour, imports of at most 15% of energy, and paused flexible computing (*50*) of no more than 1% of facility energy in any year. Firm backup is 1.2 GW of grid imports and 1.8 GW of engines burning digester biogas, biodiesel (B100) and hydrotreated vegetable oil (HVO).

**Heat without heat pumps.** Warm-water direct liquid cooling delivers 60 °C from 75% of facility energy. Every heat use is fed from this loop directly (Table S8). For each node a daily linear program sizes the elastic uses and a seasonal pit thermal store (*62*) to maximize delivered heat, subject to market and resource caps and to each sized use receiving at least 95% of its annual demand. Caps are documented assumptions: hot water for every household; space heat for 60% of households plus commercial buildings; greenhouses for the free produce and for half the greenhouse-suited vegetables of the 12.9 million other residents of Washington, Oregon and Idaho; seafood farms likewise; *Asparagopsis* for half the region's confined dairy and feedlot cattle at 0.25% of intake; discounted drying of hops, forage and fruit; lumber kilns; and process-water preheat for potato, dairy and fruit processors and two pulp mills. Potable hot water at about 55 °C is protected by monochloramine, which has controlled *Legionella* in hospital hot-water systems (*60, 61*); it is kept out of seafood water because chloramine is toxic to fish. Heat the uses cannot take is rejected in order: first by the installed dryers run empty, then by closed liquid-to-liquid exchangers on the riverbed within Washington's reach-specific temperature limits (*21, 22, 52, 53*), then by dry coolers. None of these withdraws or consumes supply water.

**Carbon and water.** Gas emissions include combustion CO~2~ (*23*) and upstream methane (1%; 2.3% high (*24*); GWP~100~ 29.8 (*25*)) at 57% (HHV) efficiency. DGA emissions include life-cycle wind and solar, embodied batteries, imports at 0.25 kg/kWh and renewable fuels. IT carbon is facility electricity times each system's hourly-dispatched intensity. IT water is counted in two separate quantities. (a) Freshwater drawn from supply: DGA's sealed-loop make-up and panel cleaning (*26*), against Stratos's stated 2 gal/MWh (*66*) from a water right in the closed Great Salt Lake basin, with cooling-tower gas plants (*26*) as a sensitivity. (b) River water evaporated in-stream: heat put into a river leaves mainly through its surface, part of it as evaporation, wherever the outfall sits, including on the riverbed. USGS counts this forced evaporation as consumption (*67*). We follow each node's heat downstream. The share lost before the river reaches the Pacific is 1 − exp(−t/τ), where t is the travel time and τ = ρc~p~h/K, with surface exchange K from a linearized heat budget. The latent part of that loss is evaporated freshwater. Heat reaching the ocean evaporates seawater and is not counted. Water used by greenhouses and fish farms grows food and is not counted as IT water.

**Community ledger.** For each free or discounted service, the reduction equals the emissions of what it replaces minus DGA's emissions to provide it (Table S9). *Asparagopsis* is credited at a 35% enteric-methane cut (20–60% tested) against the 45% and 68% measured in steers (*57*). Manure digesters are credited with 80% capture (*63*) and 1% residual leakage under continuous leak detection. These are avoided emissions, reported apart from DGA's inventory as the GHG Protocol requires (*64*). Stratos's filings describe no comparable services, so its community change is zero.

## Results

![**Fig. 1. System map.** The 18 nodes (circle area proportional to facility MW) on the Columbia and Yakima rivers, candidate wind areas, and the dedicated fibre backbone: primary routes along I-5, SR-14 and I-82, and diverse routes along I-84 (Oregon bank) and US-97, with route length, one-way latency and capacity. Geography is schematic.](Fig1_system_map.png){width=100%}

### DGA versus Stratos on IT carbon, IT water and community emissions

DGA's IT emits {{IT_DGA}} Mt CO~2~e/yr ({{DGA_KG}} kg/MWh). Stratos-type gas would emit {{IT_GAS}} Mt for the same load, and Stratos at its 7.5-GW application scale {{IT_S75}} Mt (Table 1, Fig. 2A). DGA's IT draws {{W_DGA}} thousand m^3^ of freshwater a year from supply ({{W_LMWH}} L/MWh), {{W_RED}}% less than Stratos's stated rate at the same load ({{W_GAS}} thousand m^3^) and {{W_RED75}}% less than the 7.5-GW campus ({{W_S75}} thousand m^3^). If Stratos's plants used cooling towers instead, it would consume {{W_TOWER}} million m^3^. Separately, DGA's in-river exchangers evaporate {{W_RIVER_K}} thousand m^3^ a year of river water in-stream, about {{W_RIVER_PPM}} parts per million of the Columbia's flow (Table S10). Counted together, this is {{W_TOT_X}} times Stratos's claimed use. The host communities' emissions fall by {{COMM}} Mt/yr ({{COMM_LO}}–{{COMM_HI}} across the seaweed range), against none for Stratos. Net of its IT inventory, DGA lowers regional emissions by {{NET_ABS}} Mt/yr ({{NET_NOSW_ABS}} Mt without any seaweed credit); Stratos adds {{IT_S75}} Mt.

**Table 1.** DGA versus Stratos on the three outcomes (per year). Gas: combustion plus upstream methane. DGA: partial life cycle. Community reductions are avoided emissions, reported separately from inventories (*64*).

| Outcome | DGA (2,995 MW, 18 towns) | Stratos-type gas at DGA's IT load | Stratos, 7.5 GW |
|---|---|---|---|
| IT carbon, Mt CO~2~e | {{IT_DGA}} | {{IT_GAS}} | {{IT_S75}} |
| IT freshwater drawn from supply, thousand m^3^ | {{W_DGA}} | {{W_GAS}} | {{W_S75}} |
| River water evaporated in-stream (no withdrawal), thousand m^3^ | {{W_RIVER_K}} | 0 | 0 |
| Host-community emissions change, Mt CO~2~e | −{{COMM}} | 0 | 0 |
| Net, Mt CO~2~e | {{NET}} | {{IT_GAS}} | {{IT_S75}} |

The carbon gap is mostly a power-source effect. In a controlled comparison that holds computing and {{HEAT_DEL}} TWh~th~ of heat services fixed (Fig. 2C, Table S6), distributing the computing saves {{DEC_ARCH_R}} Mt against a renewable-powered central campus heating with gas boilers, and {{DEC_HP_R}} Mt against one using heat pumps (COP 3), because DGA's heat needs no electricity at all. The two water quantities are not equivalent. Stratos's water comes from a closed desert basin. DGA's evaporation leaves a river that is flowing to the ocean, and {{REJ_OCEAN_PCT}}% of the heat DGA puts into it reaches the Pacific before dissipating. The exception is the Yakima, a shallow, over-allocated river where almost all added heat evaporates before the confluence ({{YAK_EVAP}} thousand m^3^/yr). Routing the three Yakima Basin nodes to dryers and dry coolers would remove that share.

![**Fig. 2. DGA versus Stratos.** (**A**) IT carbon, freshwater from supply, river water evaporated in-stream and host-community emissions reduction. (**B**) Annual inventories under Stratos design variants. (**C**) Controlled comparison at identical computing and heat service: central campuses heat with gas boilers (solid) or heat pumps (dotted); DGA uses loop heat directly.](Fig2_carbon_water_and_control.png){width=95%}

### Firm power through 16 years of weather

The least-cost portfolio is {{WIND_GW}} GW of wind, {{PV_GW}} GW of solar and {{BATT}} GWh of batteries. It met demand in every hour from 2010 to 2025 without pausing computing (Fig. S1). Imports supplied {{IMP_SH}}% of energy and renewable fuels {{FUEL_TWH}} TWh/yr, including {{HVO_ML}} million litres of HVO; the network exported {{EXPORT}} TWh/yr. The binding events are long, cold, still winter spells; the hardest 14 days ended on {{STRESS_END}}. Halving imports leaves {{SIMP_UNS}} GWh unmet over 16 years; halving fuel caps leaves {{SFUEL_UNS}} GWh. Re-optimized for 28% wind the system stays feasible for about ${{LOW_DCOST}} million/yr more, and at 24% for ${{W24_DCOST}} billion/yr more (Table S7).

The backup is substantial. Mean HVO use equals {{HVO_US}}% of U.S. renewable-diesel capacity and {{HVO_P5}}% of West Coast capacity (*54*), whose supply was interrupted in 2024–2025 (*56*); depending on feedstock (*55*), DGA's inventory ranges from {{CI_TALLOW}} to {{CI_SOY}} Mt/yr. These are adequacy results, not deliverability: {{EAST_WIND}}% of wind lies east of the Cascades and {{WEST_LOAD}}% of load west, requiring up to {{TR_MAX}} MW of transfer.


### Heat used without heat pumps

Sizing uses to the loop raises delivered heat from {{V14_CASCADE}}% of recoverable heat in our earlier, heat-pump design to {{HEAT_UTIL}}%: {{HEAT_DEL}} of {{HEAT_REC}} TWh/yr ({{HEAT_ALL}}% of all facility heat; Fig. 3A, Table S8). The largest uses are *Asparagopsis* raceways and drying ({{SW_T}} t dry weight a year on {{SW_HA}} ha, enough for {{SW_HEAD}} cattle), space heat, market greenhouses ({{MG_T}} t/yr) and food-processing preheat. Every use reaches its market cap before heat runs out, so seasonal storage is barely used ({{PTES}} GWh). Utilization is limited by markets, not thermodynamics: doubling every cap raises it to {{HEAT_X2_PCT}}%, with {{PTES_X2}} TWh of pit storage carrying summer heat into winter, and the community reduction to {{COMM_X2}} Mt/yr. Of the remaining {{HEAT_DUMP}} TWh/yr, dryers run empty take {{REJ_DRY}}, in-river exchangers {{REJ_RIV}} and dry coolers {{REJ_DC}} TWh, with {{REJ_FAN}} TWh/yr of fan and pump power. The dryers needed for drying total {{DRYER_MW}} MW, against a peak rejection need of {{DRYER_NEED}} MW. Running them empty therefore helps but cannot replace the other paths. Enlarging them five-fold raises their share to {{OV5_DRY}} TWh and is, in effect, a dry cooler shaped like a dryer. Stratos, with no heat customers, would release about {{S75_AIR}} TWh/yr of heat into Hansel Valley air.

The river rule is steeply seasonal (Fig. 3B): each 1,000 m^3^/s of lower-Columbia flow can take about {{RIV4}} MW at 4 °C and nothing at the 20 °C criterion, which the Columbia below Bonneville reached on {{COL_DAYS}} days a year. The rivers are closed to DGA heat on those days, which is when the dry coolers carry the load.

![**Fig. 3. Heat.** (**A**) Heat delivered by each use from the 60 °C loop, and heat rejected by empty dryers, in-river exchangers and dry coolers. (**B**) Permissible DGA heat rejection per 1,000 m^3^/s of lower-Columbia flow. (**C**) Heat delivered and rejected at each node, by path.](Fig3_heat_and_river.png){width=85%}

### Training a frontier model across the network

The nodes are joined by {{FIB_KM}} km of dedicated fibre ({{FIB_PRIM}} km primary), with a longest one-way path of {{FIB_MS}} ms (Fig. 1). Each route carries {{RING_TB}} Tb/s of DWDM capacity, linked by Spectrum-XGS scale-across Ethernet, which NVIDIA states gives 1.9 times the NCCL performance of off-the-shelf Ethernet across sites (*68*). We modeled a 2-trillion-parameter mixture-of-experts run of 10^27^ FLOP on all {{GPUS}} GPUs (Table S11).

- *Fully synchronous training:* the network runs at {{TR_SX}}% of single-campus throughput with Spectrum-XGS and {{TR_SO}}% with off-the-shelf Ethernet, or {{TR_DAYS_SX}} versus {{TR_DAYS_SO}} days. Each GPU would also hold only {{TR_MICRO}} tokens per step, so the network is not the only limit.
- *DiLoCo* (*69*), in which islands train separately and exchange compressed updates every 10 steps: hardware efficiency is ≈{{TR_DX}}% on either network, and the run takes {{TR_DAYS_D}} days.

Whether DiLoCo converges with the {{TR_WORKERS}} islands this requires is unproven; the original work demonstrated 8 (*69*). The distributed design therefore suits frontier training only with low-communication algorithms. Spectrum-XGS matters most for synchronous jobs.

### Community services

The community reduction comes from many services (Fig. 4A). The *Asparagopsis* supplement contributes {{C_SW}} Mt/yr and manure digesters {{C_MAN}} Mt. Free EVs and charging contribute {{C_EV}} Mt net of charging emissions, {{HYB}} free hybrids with {{FUEL_MGAL}} million gallons of subsidized renewable fuel {{C_HYB}} Mt, space heat {{C_SPACE}} Mt and free hot water {{C_DHW}} Mt. Food, seafood, drying and industrial preheat add {{C_FOOD}} and {{C_IND}} Mt, free biogas {{C_BIO}} Mt and Low Carbon Cannabis {{C_CN}} Mt. The seaweed credit is the most uncertain. Asparagopsis is not yet authorized in the United States for methane claims (*59*), its effect may fade or differ in dairy cows, and residues of bromoform and iodine must be monitored. Even without it, DGA's net is {{NET_NOSW}} Mt/yr.

The program also employs people in recovery first. Free From Fentanyl reserves 30% of hires (≈{{PART}} employees) for people abstinent from illicit drugs, counts medications for opioid use disorder as recovery (*42*), and funds {{BEDS}} free supervised-recovery beds and an animal shelter and adoption center where participants volunteer. Together these cost ${{REC_USD}} million and ${{SH_USD}} million a year. Recovery housing has randomized support (*40*); shelter volunteering is untested as relapse prevention (*44*). Portugal's decriminalization and Vida-Emprego jobs program are the precedent (*34–37, 39*).

**What end users would see.** Consumer insistence turned Dolphin Safe from a boycott into an industry standard and then federal law (*31, 32*). DGA proposes that AI services display the Digital Gardens & Farms certification mark, telling users that their computing lowers rather than raises regional emissions. The claim must be truthful (*65*). DGA's IT is not zero-carbon ({{DGA_KG}} kg/MWh); it is net carbon-reducing only once audited community reductions are counted. The mark should therefore state that basis and link to the audited net figure (Supplementary Text).

![**Fig. 4. Host communities.** (**A**) Annual emissions avoided by each free or discounted service (Stratos: none). (**B**) Annual budget of the free services and the recovery, housing and shelter programs.](Fig4_community.png){width=85%}

### Economics

Environmental performance and commercial viability are separate questions. Under the screening assumptions, annual costs are ${{COST}} billion against revenue of ${{REV}} billion, including sales of market produce, seafood, seaweed and heat. That leaves a deficit of ${{DEFICIT}} billion. Break-even requires ≈${{BREAKEVEN}} per kW-month of computing, and DGA's power costs ${{DGA_EN}}/MWh against ${{GAS_EN}}/MWh for gas. The ${{INKIND}} billion/yr of free goods benefits residents but is not revenue.

## Discussion

Against Stratos, DGA is better on all three outcomes we set out to compare. It emits {{IT_RED75}}% less IT carbon than the 7.5-GW campus, draws {{W_RED75}}% less freshwater, and lowers rather than raises its hosts' emissions, so that the comparison differs by {{NET_ADV}} Mt CO~2~e a year. The carbon advantage comes mostly from the power source. The community advantage comes from treating server heat as a product. Delivered directly at 60 °C without heat pumps, heat reaches {{HEAT_UTIL}}% of its recoverable potential, and that figure is set by how much demand can be found, not by physics.

Three cautions apply. First, the community reduction is a counterfactual credit, nearly a third of which rests on a feed additive not yet approved in the United States. Second, the system depends on firm imports and renewable fuel equal to a noticeable share of West Coast supply. Third, it needs a large public or tenant subsidy. Community consent, which stopped many projects (*13–15*), may justify some of that premium. This is a policy question that these results inform but cannot settle.

**Limitations.** Wind rests on a uniform ERA5 calibration pending BPA and NREL validation. Market caps, seaweed productivity and counterfactual footprints are assumptions (Table S2). Monochloramine in household hot water needs Washington Department of Health approval, notice to dialysis patients and aquarium keepers, and nitrification monitoring. River travel times and depths are screening assumptions (Table S2); the training simulation is an analytic step-time model, not a packet-level or convergence study. Transmission was screened, not modeled; costs are not quotations; Pasco has an active moratorium; and Stratos's design and the referendum appeal remain open (*6*).

## Conclusion

Measured on what the computing costs the climate, what it costs in water and what it does for the people who host it, distributed computing that shares its heat outperforms the Stratos gas campus: {{IT_DGA}} versus {{IT_S75}} Mt CO~2~e/yr of IT emissions, {{W_DGA}} versus {{W_S75}} thousand m^3^ of freshwater drawn from supply (plus {{W_RIVER_K}} thousand m^3^ evaporated in-stream from a river flowing to the Pacific), and a {{COMM}}-Mt annual cut in host-community emissions where Stratos offers none. Whether that is worth ${{DEFICIT}} billion a year is the question communities and policymakers now face.

## References and Notes

1. A. Knox, A. Cabrera, Renderings show vision for massive data center proposed in Utah. *Utah News Dispatch*, 20 May 2026.
2. Axios Salt Lake City, 3 things to know about Utah's massive proposed data center, 4 May 2026.
3. CNN, Why Utah residents are protesting a massive AI data center project, 9 May 2026.
4. M. Posner, One Utah county's fight over a $100 billion data center. *Forbes*, 9 June 2026.
5. Utah News Dispatch, Box Elder County residents won't get to vote on data center referendum, 28 May 2026.
6. *Salt Lake Tribune*, Box Elder data center opponents appeal (3 June 2026); MIDA law key arguments (15 September 2026).
7. *Herald Journal* (Logan, UT), BEAR appeals referendum denial (Change Research poll, 28–30 May 2026).
8. Grist, Utah's proposed Stratos data center and natural gas (2026).
9. KSL.com / *Deseret News*, Stratos Project water application reveals new details, 16 October 2026.
10. *Deseret News*, Utah lawmakers target the secrecy behind data center deals, 18 November 2026.
11. *Christian Science Monitor*, Utah planned the world's biggest data center. Then came the bipartisan pushback, 1 September 2026.
13. Data Center Watch (10a Labs), Q1 2026 report, as reported by NBC News, June 2026.
14. Data Center Watch, Q2 2026 data, as reported by Bloomberg Government, 21 September 2026.
15. J. M. Jones, Americans oppose AI data centers in their area. *Gallup*, 2026.
16. H. Hersbach *et al.*, The ERA5 global reanalysis. *Q. J. R. Meteorol. Soc.* **146**, 1999–2049 (2020).
17. Open-Meteo historical weather API (CC BY 4.0), accessed 2026.
18. Bonneville Power Administration, Wind generation and total load in the BPA balancing authority, 2007–present.
19. U.S. Geological Survey, National Water Information System, daily values.
20. U.S. EPA Region 10, Columbia and Lower Snake Rivers Temperature TMDL (2020; reissued 2021).
21. Washington Administrative Code 173-201A-200(1)(c).
22. Washington Administrative Code 173-201A-400.
23. U.S. EPA, 40 CFR Part 98, Table C-1.
24. R. A. Alvarez *et al.*, *Science* **361**, 186–188 (2018).
25. P. Forster *et al.*, in *Climate Change 2021: The Physical Science Basis* (IPCC AR6 WG1, 2021), chap. 7.
26. J. Macknick *et al.*, *Environ. Res. Lett.* **7**, 045802 (2012).
27. H. M. Summers, E. Sproul, J. C. Quinn, *Nat. Sustain.* **4**, 644–650 (2021).
28. E. Mills, *Energy Policy* **46**, 58–67 (2012).
29. U.S. Patent and Trademark Office, Examination Guide 1-19 (2019).
30. Washington State Legislature, ESSB 5123 (2023); Initiative Measure No. 502 (2012).
31. Earth Island Institute, Dolphin Safe tuna; Dolphin Protection Consumer Information Act, 16 U.S.C. §1385 (1990).
32. Global Nonviolent Action Database, United States consumers boycott tuna to protect dolphins, 1988–1990.
33. C. E. Hughes, A. Stevens, *Br. J. Criminol.* **50**, 999–1022 (2010).
34. Drug decriminalisation in Portugal. *BMJ* **341**, c4554 (2010).
35. Transform Drug Policy Foundation, Drug decriminalisation in Portugal: setting the record straight (2021).
36. Resolução do Conselho de Ministros n.º 136/98 (Programa VIDA-EMPREGO) (1998).
37. Universidade de Lisboa repository, Programa Vida-Emprego in the Algarve (thesis).
38. H. Sumnall, A. Brotherhood, EMCDDA Insights 13 (2012).
39. UNSW Drug Policy Modelling Program, Was decriminalisation effective in Portugal? (2024).
40. L. A. Jason, B. D. Olson, J. R. Ferrari, A. T. Lo Sasso, *Am. J. Public Health* **96**, 1727–1729 (2006).
41. Washington State Health Care Authority, Recovery residences fact sheet.
42. U.S. EEOC (2020); U.S. DOJ Civil Rights Division (2022), The ADA and opioid use disorder.
43. USAFacts, Drug overdose deaths in Washington state (CDC data, 2024).
44. M. C. Wesley, N. B. Minatrea, J. C. Watson, *Anthrozoös* **22**, 137–148 (2009).
45. Digital Gardens of America, www.digitalgardens.us (accessed 21 November 2026).
46. J. K. Bily, Digital Gardens vs. Wonder Valley (manuscript, 2026).
47. NREL, Life Cycle Assessment Harmonization project.
48. Northwest Power and Conservation Council, Wind power in the Northwest (2017).
49. I. Staffell, S. Pfenninger, *Energy* **114**, 1224–1239 (2016).
50. T. H. Norris, T. Profeta, D. Patino-Echeverri, *Rethinking Load Growth* (Duke University, NI R 25-01, 2025).
51. Box Elder County, Stratos Project records: Resolution 26-11 (MIDA consent); Agreement 26-15; Referendum press release (29 May 2026); Ordinance 654 and 180-day data-center land-use regulation (June 2026). boxeldercountyut.gov/641/Stratos-Project.
52. U.S. EPA Region 10, Action on Washington's natural conditions provisions (19 November 2021); Washington Dept. of Ecology, Publication 25-10-38, App. D (2025).
53. Washington Administrative Code 173-201A-602, Table 602 (Columbia River Reaches 1–2; WRIAs 37 and 39, Yakima River).
54. U.S. Energy Information Administration, U.S. Renewable Diesel Fuel and Other Biofuels Plant Production Capacity (1 January 2026), as reported by OPIS.
55. S&P Global Platts, Carbon intensity references for renewable diesel margin indicators (2 January 2026), CARB basis.
56. Argus Media, Viewpoint: LCFS ambitions lack diesel power (2025).
57. B. M. Roque *et al.*, Red seaweed (*Asparagopsis taxiformis*) supplementation reduces enteric methane by over 80 percent in beef steers. *PLoS ONE* **16**, e0247820 (2021).
58. USDA National Agricultural Statistics Service, Northwest Regional Field Office, Cattle (Washington, 1 January 2025), posted 31 January 2025.
59. AgFunderNews, Symbrosia submits key data to FDA for seaweed-based feed supplements for livestock methane reduction (2025); Sagentia, What's the beef with bromoform? (2026).
60. S. Duda *et al.*, Evaluation of a new monochloramine generation system for controlling *Legionella* in building hot water systems. *Infect. Control Hosp. Epidemiol.* **35**, 1356–1363 (2014).
61. M. A. Coniglio, M. Ferrante, M. H. Yassin, *Int. J. Environ. Res. Public Health* **15**, 1594 (2018).
62. J. E. Nielsen (PlanEnergi), IEA SHC Task 55 webinar: costs of Danish pit heat storages (Marstal, Dronninglund, Vojens), reported by IEA SHC, 3 June 2019.
63. University of California, Riverside, California dairy tried to capture its methane. It worked. (2025; *GCB Bioenergy*); Cow manure digesters really cut methane — unless they leak (31 March 2026).
64. World Resources Institute, *Estimating and Reporting the Comparative Emissions Impacts of Products* (GHG Protocol, 2019).
65. U.S. Federal Trade Commission, Guides for the Use of Environmental Marketing Claims, 16 CFR Part 260.
66. KSL.com, Stratos Project water application reveals new details on massive data center (2025), quoting the developer's figure of about two gallons per megawatt-hour and a closed recycle loop.
67. T. H. Diehl *et al.*, *Methods for Estimating Water Consumption for Thermoelectric Power Plants in the United States* (USGS SIR 2013-5188, 2013); T. H. Diehl, M. A. Harris, USGS SIR 2014-5184 (2014).
68. NVIDIA, Spectrum-X Ethernet networking platform and Spectrum-XGS Ethernet (Hot Chips 2025; accessed 2026); NVIDIA Technical Blog, How to connect distributed data centers into large AI factories with scale-across networking.
69. A. Douillard *et al.*, DiLoCo: Distributed low-communication training of language models. arXiv:2311.08105 (2023); Z. Charles *et al.*, Scaling laws for DiLoCo. arXiv:2503.09799 (2025).

**Acknowledgments.** *Funding:* none. *Author contributions:* J.K.B. conceived the study and directed the modeling and writing. *Competing interests:* J.K.B. is the proponent of Digital Gardens of America and of the Digital Gardens & Farms Data Centers and Low Carbon Cannabis certification marks, and is affiliated with Cloud Wash Laundry Corporation. *Data and materials availability:* code, parameters and downloaded data at https://github.com/bcjohnjr/Digital-Gardens-of-America-vs.-Stratos-Hyperscale (MIT licence). *Use of AI tools:* code, analysis and drafting were assisted by Claude (Anthropic); the author reviewed all outputs and takes responsibility for the content.

**Supplementary Materials:** Materials and Methods; Figs. S1–S2; Tables S1–S12; program charters; certification standards; Stratos chronology; limitations register.
