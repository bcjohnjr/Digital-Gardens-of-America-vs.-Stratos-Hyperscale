# DGA vs Stratos — v1.6 change log (28 November 2026)

## Your questions, answered in the model

**1. With liquid-to-liquid exchangers in the river, where does the water use come from?**
None of it is withdrawn. Closed riverbed exchangers pump no river water. Some water is still lost, though. Heat put into a river must leave through its surface (evaporation, conduction, radiation) or be carried to the sea, and the evaporated part is "forced evaporation", which USGS counts as consumption for once-through cooling. v1.5 assumed a flat 50% of all river heat. v1.6 follows each node's heat downstream instead:
- Heat dissipated before the Pacific: Vancouver 19%, Tri-Cities 55%, Yakima 100%.
- Latent share of what is dissipated: about 0.5.
- Net result: 1,475 thousand m3/yr evaporated in-stream, about 6 ppm of Columbia flow.
- 59% of the river heat reaches the ocean.

**2. A deep or riverbed outfall does not stop it.** Warm water rises and mixes, and the heat still has to leave through the surface. A deep outfall changes where and how fast the heat dissipates, not how much.

**3. Dryers run empty instead of dry coolers.** These are now the first rejection path. They take 0.73 TWh/yr, because the dryers sized for drying total 204 MW against a peak rejection need of 1,389 MW. A five-fold oversize takes 3.34 TWh. That is effectively a dry cooler shaped like a dryer, so it is a capital-cost choice rather than a physics gain. The rest goes to:
- in-river exchangers: 4.49 TWh;
- dry coolers: 1.71 TWh, mostly on summer days when the rivers are at their temperature limit.

**4. Freshwater versus river water.** These are now two separate rows everywhere:
- (a) Freshwater drawn from supply: DGA 42 thousand m3/yr; Stratos (developer's 2 gal/MWh) 169 at the same load and 423 at 7.5 GW, from a closed-basin water right.
- (b) River water evaporated in-stream: DGA 1,475 thousand m3/yr; Stratos 0.
- The Yakima is the exception to "it goes to the ocean anyway". It is shallow and over-allocated, almost all added heat evaporates there, and its three nodes account for 343 thousand m3/yr. Routing them to dryers and dry coolers is recommended.
- The title now says "freshwater use".

**5. System map** (Fig. 1): rivers, 18 nodes sized by MW, wind areas, and dedicated fibre on primary routes (I-5, SR-14, I-82) plus diverse routes (I-84 Oregon bank, US-97 ring closure).
- Cable: 982 km.
- Longest one-way latency: 2.22 ms.
- Capacity: 410 Tb/s per route.

**6. Spectrum-XGS training simulation** (`dga_network.py`, Table S11). The reference run is a 2T-parameter MoE of 1e27 FLOP on 1,371,395 GPUs.
- Fully synchronous: 17% of single-campus throughput with Spectrum-XGS vs 9% on off-the-shelf Ethernet (29 vs 51 days).
- DiLoCo low-communication training: about 100.0% hardware efficiency, 4.8 days.
- Caveat: convergence with 84 DiLoCo islands is unproven; 8 have been demonstrated.

## Other changes
- Abstract (125 words), Table 1, Results and Conclusion updated. Adequacy figure moved to the supplement (Fig. S1), keeping 5 display items. New Tables S11–S12. 17 tests pass.
- Unchanged from v1.5: IT carbon 1.69 vs 19.55 Mt, community cut 3.37 Mt, net −1.68 Mt, deficit $4.36B.

## Still open
- River travel times and depths: replace with USACE/BPA data.
- "Zero Carbon" wording on the mark.
- Reviewers; Longview row; repository public status; the `--only v14` / `wtk` downloads.
