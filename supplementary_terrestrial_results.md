---
title: "Heat-sharing AI computing cuts carbon, freshwater use and community emissions versus Stratos"
---

**Authors:** Jonathan Karl Bily^1^\*

^1^Cloud Wash Laundry Corporation, USA. \*Corresponding author. Email: jonathan@cloudwashlaundry.com

**One-sentence summary:** Against Utah's gas-powered Stratos campus, 3 GW of AI computing spread across 18 Washington towns emits 78% less IT carbon, draws 75% less freshwater and, by heating homes, farms and food plants, cuts its host communities' emissions by 3.37 Mt CO~2~e a year.

## Abstract

We compared Digital Gardens of America (DGA), 2,995 MW of AI computing across 18 Washington towns, with Utah's gas-powered Stratos campus over 16 weather years. DGA's IT emits 1.69 Mt CO~2~e/yr, against 7.81 Mt for Stratos-type gas at the same load and 19.55 Mt for Stratos at 7.5 GW. It draws 75% less freshwater from supply and withdraws no river water, though its riverbed heat exchangers evaporate 1.48 million m^3^/yr in-stream. Its 60 °C server loops, with no heat pumps, deliver 59% of recoverable heat to homes, greenhouses, seaweed raceways, dryers and food processors. With free vehicles, fuel and food, this cuts host-community emissions by 3.37 (2.95–4.06) Mt/yr; Stratos documents none. Net, DGA lowers regional emissions by 1.68 Mt/yr but needs a $4.36-billion annual subsidy.

## Introduction

Local opposition has become a binding constraint on data-center construction. At least 75 U.S. projects worth about $130 billion were blocked or delayed in the first quarter of 2026 (*1*), and a further 45 projects worth about $68 billion in the second quarter (*2*). In a March 2026 survey, 71% of Americans opposed construction of an AI data center in their area; opponents mostly cited resource use (*3*).

The Stratos project in Box Elder County, Utah, has become a national example. County commissioners approved it unanimously on 4 May 2026 despite opposition from hundreds of residents (*4*), after consenting to the state Military Installation Development Authority (MIDA) initiating it (*5*). Residents' referendum applications were rejected and are under appeal (*5–7*). A poll found 71% of county voters opposed (*8*), and the water right drew nearly 4,000 protests (*9*). A water-right application describes 11 data-center clusters and fifteen 500-MW natural-gas generating blocks (7.5 GW), with up to 9 GW at full build-out (*10, 11*). The developer states that the campus will not cool by evaporation and will use about two gallons of water per megawatt-hour (*12*).

Digital Gardens of America (DGA) proposes the opposite architecture (*13*). It distributes 2,995 MW of facility capacity (≈2.61 GW of IT load) across 18 Washington communities in proportion to their 651,086 residents. Server heat is a product, not a waste: it heats homes and greenhouses, warms raceways of the red seaweed *Asparagopsis* that scrub nutrients from seafood farms, and dries that seaweed into a cattle supplement that suppresses enteric methane (*14*). The nodes also give residents free produce, seafood, hot water, biogas, electric vehicles or hybrids and charging, and subsidize renewable fuel; and they hire people in recovery first. The author is the proponent of DGA (see Competing interests); every input and the code are public.

We compare DGA with Stratos on three outcomes: (i) the carbon emitted to run the IT, (ii) the water consumed to run the IT and (iii) the change in emissions of the host communities. We also ask how much server heat can be used without heat pumps and whether renewable supply with firm backup can serve the network through 16 real years of weather.

## Approach

The model simulates each of the 140,160 hours of 2010–2025 using ERA5 reanalysis weather at the 18 nodes and six candidate wind areas (*15, 16*) and daily USGS river records (*17*); leap days are omitted. ERA5 underestimates wind in the Columbia Gorge (*18*), so speeds were scaled by 1.77 to reproduce the ≈32% capacity factor of the Northwest fleet (*19*); the portfolio was re-optimized at 28% and 24%. Validation against Bonneville Power Administration records is not yet available.

**Power.** A least-cost search over wind, solar PV and four-hour batteries requires zero unserved energy in every hour, imports of at most 15% of energy, and paused flexible computing (*20*) of no more than 1% of facility energy in any year. Firm backup is 1.2 GW of grid imports and 1.8 GW of engines burning digester biogas, biodiesel (B100) and hydrotreated vegetable oil (HVO).

**Heat without heat pumps.** Warm-water direct liquid cooling delivers 60 °C from 75% of facility energy. Every heat use is fed from this loop directly (Table S8). For each node a daily linear program sizes the elastic uses and a seasonal pit thermal store (*21*) to maximize delivered heat, subject to market and resource caps and to each sized use receiving at least 95% of its annual demand. Caps are documented assumptions: hot water for every household; space heat for 60% of households plus commercial buildings; greenhouses for the free produce and for half the greenhouse-suited vegetables of the 12.9 million other residents of Washington, Oregon and Idaho; seafood farms likewise; *Asparagopsis* for half the region's confined dairy and feedlot cattle at 0.25% of intake; discounted drying of hops, forage and fruit; lumber kilns; and process-water preheat for potato, dairy and fruit processors and two pulp mills. Potable hot water at about 55 °C is protected by monochloramine, which has controlled *Legionella* in hospital hot-water systems (*22, 23*); it is kept out of seafood water because chloramine is toxic to fish. Heat the uses cannot take is rejected in order: first by the installed dryers run empty, then by closed liquid-to-liquid exchangers on the riverbed within Washington's reach-specific temperature limits (*24–27*), then by dry coolers. None of these withdraws or consumes supply water.

**Carbon and water.** Gas emissions include combustion CO~2~ (*28*) and upstream methane (1%; 2.3% high (*29*); GWP~100~ 29.8 (*30*)) at 57% (HHV) efficiency. DGA emissions include life-cycle wind and solar, embodied batteries, imports at 0.25 kg/kWh and renewable fuels. IT carbon is facility electricity times each system's hourly-dispatched intensity. IT water is counted in two separate quantities. (a) Freshwater drawn from supply: DGA's sealed-loop make-up and panel cleaning (*31*), against Stratos's stated 2 gal/MWh (*12*) from a water right in the closed Great Salt Lake basin, with cooling-tower gas plants (*31*) as a sensitivity. (b) River water evaporated in-stream: heat put into a river leaves mainly through its surface, part of it as evaporation, wherever the outfall sits, including on the riverbed. USGS counts this forced evaporation as consumption (*32*). We follow each node's heat downstream. The share lost before the river reaches the Pacific is 1 − exp(−t/τ), where t is the travel time and τ = ρc~p~h/K, with surface exchange K from a linearized heat budget. The latent part of that loss is evaporated freshwater. Heat reaching the ocean evaporates seawater and is not counted. Water used by greenhouses and fish farms grows food and is not counted as IT water.

**Community ledger.** For each free or discounted service, the reduction equals the emissions of what it replaces minus DGA's emissions to provide it (Table S9). *Asparagopsis* is credited at a 35% enteric-methane cut (20–60% tested) against the 45% and 68% measured in steers (*14*). Manure digesters are credited with 80% capture (*33*) and 1% residual leakage under continuous leak detection. These are avoided emissions, reported apart from DGA's inventory as the GHG Protocol requires (*34*). Stratos's filings describe no comparable services, so its community change is zero.

## Results

![**Fig. 1. System map.** The 18 nodes (circle area proportional to facility MW) on the Columbia and Yakima rivers, candidate wind areas, and the dedicated fibre backbone: primary routes along I-5, SR-14 and I-82, and diverse routes along I-84 (Oregon bank) and US-97, with route length, one-way latency and capacity. Geography is schematic.](Fig1_system_map.png){width=100%}

### DGA versus Stratos on IT carbon, IT water and community emissions

DGA's IT emits 1.69 Mt CO~2~e/yr (76 kg/MWh). Stratos-type gas would emit 7.81 Mt for the same load, and Stratos at its 7.5-GW application scale 19.55 Mt (Table 1, Fig. 2A). DGA's IT draws 42 thousand m^3^ of freshwater a year from supply (1.9 L/MWh), 75% less than Stratos's stated rate at the same load (169 thousand m^3^) and 90% less than the 7.5-GW campus (423 thousand m^3^). If Stratos's plants used cooling towers instead, it would consume 41.9 million m^3^. Separately, DGA's in-river exchangers evaporate 1,475 thousand m^3^ a year of river water in-stream, about 6 parts per million of the Columbia's flow (Table S10). Counted together, this is 3.6 times Stratos's claimed use. The host communities' emissions fall by 3.37 Mt/yr (2.95–4.06 across the seaweed range), against none for Stratos. Net of its IT inventory, DGA lowers regional emissions by 1.68 Mt/yr (0.70 Mt without any seaweed credit); Stratos adds 19.55 Mt.

**Table 1.** DGA versus Stratos on the three outcomes (per year). Gas: combustion plus upstream methane. DGA: partial life cycle. Community reductions are avoided emissions, reported separately from inventories (*34*).

| Outcome | DGA (2,995 MW, 18 towns) | Stratos-type gas at DGA's IT load | Stratos, 7.5 GW |
|---|---|---|---|
| IT carbon, Mt CO~2~e | 1.69 | 7.81 | 19.55 |
| IT freshwater drawn from supply, thousand m^3^ | 42 | 169 | 423 |
| River water evaporated in-stream (no withdrawal), thousand m^3^ | 1,475 | 0 | 0 |
| Host-community emissions change, Mt CO~2~e | −3.37 | 0 | 0 |
| Net, Mt CO~2~e | −1.68 | 7.81 | 19.55 |

The carbon gap is mostly a power-source effect. In a controlled comparison that holds computing and 9.8 TWh~th~ of heat services fixed (Fig. 2C, Table S6), distributing the computing saves 2.17 Mt against a renewable-powered central campus heating with gas boilers, and 0.25 Mt against one using heat pumps (COP 3), because DGA's heat needs no electricity at all. The two water quantities are not equivalent. Stratos's water comes from a closed desert basin. DGA's evaporation leaves a river that is flowing to the ocean, and 59% of the heat DGA puts into it reaches the Pacific before dissipating. The exception is the Yakima, a shallow, over-allocated river where almost all added heat evaporates before the confluence (343 thousand m^3^/yr). Routing the three Yakima Basin nodes to dryers and dry coolers would remove that share.

![**Fig. 2. DGA versus Stratos.** (**A**) IT carbon, freshwater from supply, river water evaporated in-stream and host-community emissions reduction. (**B**) Annual inventories under Stratos design variants. (**C**) Controlled comparison at identical computing and heat service: central campuses heat with gas boilers (solid) or heat pumps (dotted); DGA uses loop heat directly.](Fig2_carbon_water_and_control.png){width=95%}

### Firm power through 16 years of weather

The least-cost portfolio is 7.0 GW of wind, 6.0 GW of solar and 8.0 GWh of batteries. It met demand in every hour from 2010 to 2025 without pausing computing (Fig. S1). Imports supplied 13.6% of energy and renewable fuels 1.96 TWh/yr, including 443 million litres of HVO; the network exported 4.81 TWh/yr. The binding events are long, cold, still winter spells; the hardest 14 days ended on 18 December 2011. Halving imports leaves 2,353 GWh unmet over 16 years; halving fuel caps leaves 216 GWh. Re-optimized for 28% wind the system stays feasible for about $331 million/yr more, and at 24% for $0.70 billion/yr more (Table S7).

The backup is substantial. Mean HVO use equals 2.4% of U.S. renewable-diesel capacity and 6.4% of West Coast capacity (*35*), whose supply was interrupted in 2024–2025 (*36*); depending on feedstock (*37*), DGA's inventory ranges from 1.67 to 2.19 Mt/yr. These are adequacy results, not deliverability: 88% of wind lies east of the Cascades and 48% of load west, requiring up to 1,265 MW of transfer.


### Heat used without heat pumps

Sizing uses to the loop raises delivered heat from 12% of recoverable heat in our earlier, heat-pump design to 59%: 9.8 of 16.7 TWh/yr (44% of all facility heat; Fig. 3A, Table S8). The largest uses are *Asparagopsis* raceways and drying (13,961 t dry weight a year on 478 ha, enough for 850,000 cattle), space heat, market greenhouses (160,000 t/yr) and food-processing preheat. Every use reaches its market cap before heat runs out, so seasonal storage is barely used (78 GWh). Utilization is limited by markets, not thermodynamics: doubling every cap raises it to 87%, with 1.41 TWh of pit storage carrying summer heat into winter, and the community reduction to 4.93 Mt/yr. Of the remaining 6.9 TWh/yr, dryers run empty take 0.73, in-river exchangers 4.49 and dry coolers 1.71 TWh, with 0.075 TWh/yr of fan and pump power. The dryers needed for drying total 204 MW, against a peak rejection need of 1,389 MW. Running them empty therefore helps but cannot replace the other paths. Enlarging them five-fold raises their share to 3.34 TWh and is, in effect, a dry cooler shaped like a dryer. Stratos, with no heat customers, would release about 98.0 TWh/yr of heat into Hansel Valley air.

The river rule is steeply seasonal (Fig. 3B): each 1,000 m^3^/s of lower-Columbia flow can take about 2,660 MW at 4 °C and nothing at the 20 °C criterion, which the Columbia below Bonneville reached on 68 days a year. The rivers are closed to DGA heat on those days, which is when the dry coolers carry the load.

![**Fig. 3. Heat.** (**A**) Heat delivered by each use from the 60 °C loop, and heat rejected by empty dryers, in-river exchangers and dry coolers. (**B**) Permissible DGA heat rejection per 1,000 m^3^/s of lower-Columbia flow. (**C**) Heat delivered and rejected at each node, by path.](Fig3_heat_and_river.png){width=85%}

### Training a frontier model across the network

The nodes are joined by 982 km of dedicated fibre (563 km primary), with a longest one-way path of 2.22 ms (Fig. 1). Each route carries 410 Tb/s of DWDM capacity, linked by Spectrum-XGS scale-across Ethernet, which NVIDIA states gives 1.9 times the NCCL performance of off-the-shelf Ethernet across sites (*38*). We modeled a 2-trillion-parameter mixture-of-experts run of 10^27^ FLOP on all 1,371,395 GPUs (Table S11).

- *Fully synchronous training:* the network runs at 17% of single-campus throughput with Spectrum-XGS and 9% with off-the-shelf Ethernet, or 29 versus 51 days. Each GPU would also hold only 47 tokens per step, so the network is not the only limit.
- *DiLoCo* (*39*), in which islands train separately and exchange compressed updates every 10 steps: hardware efficiency is ≈100.0% on either network, and the run takes 4.8 days.

Whether DiLoCo converges with the 84 islands this requires is unproven; the original work demonstrated 8 (*39*). The distributed design therefore suits frontier training only with low-communication algorithms. Spectrum-XGS matters most for synchronous jobs.

### Community services

The community reduction comes from many services (Fig. 4A). The *Asparagopsis* supplement contributes 0.97 Mt/yr and manure digesters 0.12 Mt. Free EVs and charging contribute 0.36 Mt net of charging emissions, 19,533 free hybrids with 20 million gallons of subsidized renewable fuel 0.23 Mt, space heat 0.35 Mt and free hot water 0.18 Mt. Food, seafood, drying and industrial preheat add 0.38 and 0.45 Mt, free biogas 0.05 Mt and Low Carbon Cannabis 0.27 Mt. The seaweed credit is the most uncertain. Asparagopsis is not yet authorized in the United States for methane claims (*40*), its effect may fade or differ in dairy cows, and residues of bromoform and iodine must be monitored. Even without it, DGA's net is −0.70 Mt/yr.

The program also employs people in recovery first. Free From Fentanyl reserves 30% of hires (≈796 employees) for people abstinent from illicit drugs, counts medications for opioid use disorder as recovery (*41*), and funds 724 free supervised-recovery beds and an animal shelter and adoption center where participants volunteer. Together these cost $20.0 million and $0.99 million a year. Recovery housing has randomized support (*42*); shelter volunteering is untested as relapse prevention (*43*). Portugal's decriminalization and Vida-Emprego jobs program are the precedent (*44–48*).

**What end users would see.** Consumer insistence turned Dolphin Safe from a boycott into an industry standard and then federal law (*49, 50*). DGA proposes that AI services display the Digital Gardens & Farms certification mark, telling users that their computing lowers rather than raises regional emissions. The claim must be truthful (*51*). DGA's IT is not zero-carbon (76 kg/MWh); it is net carbon-reducing only once audited community reductions are counted. The mark should therefore state that basis and link to the audited net figure (Supplementary Text).

![**Fig. 4. Host communities.** (**A**) Annual emissions avoided by each free or discounted service (Stratos: none). (**B**) Annual budget of the free services and the recovery, housing and shelter programs.](Fig4_community.png){width=85%}

### Economics

Environmental performance and commercial viability are separate questions. Under the screening assumptions, annual costs are $9.03 billion against revenue of $4.68 billion, including sales of market produce, seafood, seaweed and heat. That leaves a deficit of $4.36 billion. Break-even requires ≈$285 per kW-month of computing, and DGA's power costs $147/MWh against $54/MWh for gas. The $1.01 billion/yr of free goods benefits residents but is not revenue.

## Discussion

Against Stratos, DGA is better on all three outcomes we set out to compare. It emits 91% less IT carbon than the 7.5-GW campus, draws 90% less freshwater, and lowers rather than raises its hosts' emissions, so that the comparison differs by 21.2 Mt CO~2~e a year. The carbon advantage comes mostly from the power source. The community advantage comes from treating server heat as a product. Delivered directly at 60 °C without heat pumps, heat reaches 59% of its recoverable potential, and that figure is set by how much demand can be found, not by physics.

Three cautions apply. First, the community reduction is a counterfactual credit, nearly a third of which rests on a feed additive not yet approved in the United States. Second, the system depends on firm imports and renewable fuel equal to a noticeable share of West Coast supply. Third, it needs a large public or tenant subsidy. Community consent, which stopped many projects (*1–3*), may justify some of that premium. This is a policy question that these results inform but cannot settle.

**Limitations.** Wind rests on a uniform ERA5 calibration pending BPA and NREL validation. Market caps, seaweed productivity and counterfactual footprints are assumptions (Table S2). Monochloramine in household hot water needs Washington Department of Health approval, notice to dialysis patients and aquarium keepers, and nitrification monitoring. River travel times and depths are screening assumptions (Table S2); the training simulation is an analytic step-time model, not a packet-level or convergence study. Transmission was screened, not modeled; costs are not quotations; Pasco has an active moratorium; and Stratos's design and the referendum appeal remain open (*7*).

## Conclusion

Measured on what the computing costs the climate, what it costs in water and what it does for the people who host it, distributed computing that shares its heat outperforms the Stratos gas campus: 1.69 versus 19.55 Mt CO~2~e/yr of IT emissions, 42 versus 423 thousand m^3^ of freshwater drawn from supply (plus 1,475 thousand m^3^ evaporated in-stream from a river flowing to the Pacific), and a 3.37-Mt annual cut in host-community emissions where Stratos offers none. Whether that is worth $4.36 billion a year is the question communities and policymakers now face.

## References and Notes

1. Data Center Watch (10a Labs), Q1 2026 report, as reported by NBC News, June 2026.
2. Data Center Watch, Q2 2026 data, as reported by Bloomberg Government, 21 September 2026.
3. J. M. Jones, Americans oppose AI data centers in their area. *Gallup*, 2026.
4. M. Posner, One Utah county's fight over a $100 billion data center. *Forbes*, 9 June 2026.
5. Box Elder County, Stratos Project records: Resolution 26-11 (MIDA consent); Agreement 26-15; Referendum press release (29 May 2026); Ordinance 654 and 180-day data-center land-use regulation (June 2026). boxeldercountyut.gov/641/Stratos-Project.
6. Utah News Dispatch, Box Elder County residents won't get to vote on data center referendum, 28 May 2026.
7. *Salt Lake Tribune*, Box Elder data center opponents appeal (3 June 2026); MIDA law key arguments (15 September 2026).
8. *Herald Journal* (Logan, UT), BEAR appeals referendum denial (Change Research poll, 28–30 May 2026).
9. Grist, Utah's proposed Stratos data center and natural gas (2026).
10. KSL.com / *Deseret News*, Stratos Project water application reveals new details, 16 October 2026.
11. *Deseret News*, Utah lawmakers target the secrecy behind data center deals, 18 November 2026.
12. KSL.com, Stratos Project water application reveals new details on massive data center (2025), quoting the developer's figure of about two gallons per megawatt-hour and a closed recycle loop.
13. Digital Gardens of America, www.digitalgardens.us (accessed 21 November 2026).
14. B. M. Roque *et al.*, Red seaweed (*Asparagopsis taxiformis*) supplementation reduces enteric methane by over 80 percent in beef steers. *PLoS ONE* **16**, e0247820 (2021).
15. H. Hersbach *et al.*, The ERA5 global reanalysis. *Q. J. R. Meteorol. Soc.* **146**, 1999–2049 (2020).
16. Open-Meteo historical weather API (CC BY 4.0), accessed 2026.
17. U.S. Geological Survey, National Water Information System, daily values.
18. I. Staffell, S. Pfenninger, *Energy* **114**, 1224–1239 (2016).
19. Northwest Power and Conservation Council, Wind power in the Northwest (2017).
20. T. H. Norris, T. Profeta, D. Patino-Echeverri, *Rethinking Load Growth* (Duke University, NI R 25-01, 2025).
21. J. E. Nielsen (PlanEnergi), IEA SHC Task 55 webinar: costs of Danish pit heat storages (Marstal, Dronninglund, Vojens), reported by IEA SHC, 3 June 2019.
22. S. Duda *et al.*, Evaluation of a new monochloramine generation system for controlling *Legionella* in building hot water systems. *Infect. Control Hosp. Epidemiol.* **35**, 1356–1363 (2014).
23. M. A. Coniglio, M. Ferrante, M. H. Yassin, *Int. J. Environ. Res. Public Health* **15**, 1594 (2018).
24. Washington Administrative Code 173-201A-200(1)(c).
25. Washington Administrative Code 173-201A-400.
26. U.S. EPA Region 10, Action on Washington's natural conditions provisions (19 November 2021); Washington Dept. of Ecology, Publication 25-10-38, App. D (2025).
27. Washington Administrative Code 173-201A-602, Table 602 (Columbia River Reaches 1–2; WRIAs 37 and 39, Yakima River).
28. U.S. EPA, 40 CFR Part 98, Table C-1.
29. R. A. Alvarez *et al.*, *Science* **361**, 186–188 (2018).
30. P. Forster *et al.*, in *Climate Change 2021: The Physical Science Basis* (IPCC AR6 WG1, 2021), chap. 7.
31. J. Macknick *et al.*, *Environ. Res. Lett.* **7**, 045802 (2012).
32. T. H. Diehl *et al.*, *Methods for Estimating Water Consumption for Thermoelectric Power Plants in the United States* (USGS SIR 2013-5188, 2013); T. H. Diehl, M. A. Harris, USGS SIR 2014-5184 (2014).
33. University of California, Riverside, California dairy tried to capture its methane. It worked. (2025; *GCB Bioenergy*); Cow manure digesters really cut methane — unless they leak (31 March 2026).
34. World Resources Institute, *Estimating and Reporting the Comparative Emissions Impacts of Products* (GHG Protocol, 2019).
35. U.S. Energy Information Administration, U.S. Renewable Diesel Fuel and Other Biofuels Plant Production Capacity (1 January 2026), as reported by OPIS.
36. Argus Media, Viewpoint: LCFS ambitions lack diesel power (2025).
37. S&P Global Platts, Carbon intensity references for renewable diesel margin indicators (2 January 2026), CARB basis.
38. NVIDIA, Spectrum-X Ethernet networking platform and Spectrum-XGS Ethernet (Hot Chips 2025; accessed 2026); NVIDIA Technical Blog, How to connect distributed data centers into large AI factories with scale-across networking.
39. A. Douillard *et al.*, DiLoCo: Distributed low-communication training of language models. arXiv:2311.08105 (2023); Z. Charles *et al.*, Scaling laws for DiLoCo. arXiv:2503.09799 (2025).
40. AgFunderNews, Symbrosia submits key data to FDA for seaweed-based feed supplements for livestock methane reduction (2025); Sagentia, What's the beef with bromoform? (2026).
41. U.S. EEOC (2020); U.S. DOJ Civil Rights Division (2022), The ADA and opioid use disorder.
42. L. A. Jason, B. D. Olson, J. R. Ferrari, A. T. Lo Sasso, *Am. J. Public Health* **96**, 1727–1729 (2006).
43. M. C. Wesley, N. B. Minatrea, J. C. Watson, *Anthrozoös* **22**, 137–148 (2009).
44. Drug decriminalisation in Portugal. *BMJ* **341**, c4554 (2010).
45. Transform Drug Policy Foundation, Drug decriminalisation in Portugal: setting the record straight (2021).
46. Resolução do Conselho de Ministros n.º 136/98 (Programa VIDA-EMPREGO) (1998).
47. Universidade de Lisboa repository, Programa Vida-Emprego in the Algarve (thesis).
48. UNSW Drug Policy Modelling Program, Was decriminalisation effective in Portugal? (2024).
49. Earth Island Institute, Dolphin Safe tuna; Dolphin Protection Consumer Information Act, 16 U.S.C. §1385 (1990).
50. Global Nonviolent Action Database, United States consumers boycott tuna to protect dolphins, 1988–1990.
51. U.S. Federal Trade Commission, Guides for the Use of Environmental Marketing Claims, 16 CFR Part 260.

**Acknowledgments.** *Funding:* none. *Author contributions:* J.K.B. conceived the study and directed the modeling and writing. *Competing interests:* J.K.B. is the proponent of Digital Gardens of America and of the Digital Gardens & Farms Data Centers and Low Carbon Cannabis certification marks, and is affiliated with Cloud Wash Laundry Corporation. *Data and materials availability:* code, parameters and downloaded data at https://github.com/bcjohnjr/Digital-Gardens-of-America-vs.-Stratos-Hyperscale (MIT licence). *Use of AI tools:* code, analysis and drafting were assisted by Claude (Anthropic); the author reviewed all outputs and takes responsibility for the content.

**Supplementary Materials:** Materials and Methods; Figs. S1–S2; Tables S1–S12; program charters; certification standards; Stratos chronology; limitations register.
