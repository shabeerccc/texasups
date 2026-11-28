# Story queue

The daily run takes stories from the top of this list first (1–2 per run), before looking for
new ones. When a story is published, move its line to **Done** with the brief's slug. When a
story can't be sourced well enough to pass Stage 2, move it to **Dropped** with the reason.

Every claim still needs its own opened source page, and every brief still needs a clean
Stage 2 pass. These lines are leads from the owner's research, not sources.

## Up next

1. **The PC chip war nobody is watching (Q3 2026).** Five chipmakers fight over a market that
   shrank 20.1% in Q3 (IDC: 62.7M units). x86: Intel ~69.7% / AMD 30.3% of x86 client CPUs
   (AMD's first time above 30%, up from 24.1%; Mercury Research). Arm: ~14.4% of PCs, almost all
   Apple; Qualcomm is tiny despite years of Snapdragon laptops (~1% is the OWNER'S ESTIMATE,
   not a published figure: label it as analysis or find a sourced number). Nvidia's RTX Spark
   (20-core Arm CPU with MediaTek, Blackwell GPU, up to 128GB unified memory, ~300 GB/s reported)
   enters vs Apple M5 Max (up to 614 GB/s), AMD Ryzen AI Max+ 395 (256 GB/s), Intel Core Ultra
   X9 388H. Mechanism to explain: x86 vs Arm, why unified-memory bandwidth decides local AI,
   CUDA as Nvidia's moat, and Intel moving fab capacity from PC chips to Xeon (data center
   revenue +78% to $7.3bn; client revenue $8.1bn, -5%; Intel expects 2026 PC units ~-12%).
   Link to the memory-price story: higher memory/component costs are a stated cause of the drop.
   Maps to: pumping-station (primary), tap. Rules: leaked benchmarks stay out unless clearly
   labelled as unverified; market-share blends are our analysis; no stock talk.
   Leads (owner's research PDF, Nov 28 2026): IDC Q3 2026 preliminary results; Mercury Research
   via Tom's Hardware; Intel Q3 2026 earnings release; Apple Newsroom (M5 Max); AMD; Nvidia
   newsroom (RTX Spark). notebookcheck.net and my.idc.com refuse automated readers: use
   www.idc.com press releases, Tom's Hardware, and Intel's own release on www.intc.com. Strong candidate for an AI Stack episode.
   Sites this story needs (owner adding to the allowlist): www.tomshardware.com, www.idc.com,
   my.idc.com, www.intc.com, www.businesswire.com, www.apple.com, www.amd.com,
   www.notebookcheck.net, 9to5mac.com, www.qualcomm.com (nvidianews.nvidia.com already allowed).
   Test each with one polite request first. If the core sources (IDC shipments, Mercury share via
   Tom's Hardware, Intel's Q3 release) are still blocked, leave this item at #1 untouched and move
   on to #2; don't publish a thinner version.
   Handling: (a) Qualcomm ~1% is the owner's estimate: find a published figure, otherwise put it
   in the analysis box labelled as ours. (b) RTX Spark benchmarks are unverified leaks: keep them
   out, or mark them clearly as unverified; compare on published specs (memory bandwidth, cores,
   unified memory). (c) Intel results only for what they show about factory capacity and market
   shifts (client -5%, data center +78%), never stock or valuation talk. (d) Overall share blends
   (Intel ~60%, AMD ~25%, Apple ~13%) are derived numbers: label them as our analysis.
2. **Memory chip revenue up 369% while shipments grew ~4% (Q3 2026).** AI buyers lock up DRAM/HBM
   supply, so the jump is price, not volume, and it is already pushing up phone and laptop prices.
   Maps to: pumping-station, water-tower. Lead: TechRadar Pro citing Counterpoint Research,
   https://www.techradar.com/pro/memory-price-skyrockets-as-demand-for-ai-data-centers-drives-369-percent-year-over-year-surge
   (prefer Counterpoint's own release if reachable).
3. **Gas turbine bottleneck: three makers, a 2031 delivery date.** Only GE Vernova, Siemens Energy
   and Mitsubishi build large gas turbines; global capacity ~60–70 GW/yr vs ~110 GW of orders. A
   heavy-duty turbine ordered today arrives ~2031. US heavy-duty demand rose from 6.1 GW (2020) to
   ~40 GW (2025, McCoy data via Mitsubishi). Wood Mackenzie: ~63 GW of US gas additions 2026–2030,
   prices ~$600/kW by end-2027; one large turbine >$250M, up ~300% in three years. GE Vernova
   backlog + slot reservations 122 GW (64 firm, 58 reserved); data centers ~20% of its gas customers.
   Side box: buying existing plants (~$730–743/kW, e.g. Vistra's Cogentrix and Lotus deals) vs a new
   combined-cycle plant at $2,000–2,500/kW. Maps to: reservoir (primary), financial-plumbing.
   Leads (owner's research PDF 'AI Hardware Supply Chain', Nov 28 2026; its sections 8–10 and all stock, ETF, analyst-target and earnings-guidance content are OFF-LIMITS): GE Vernova Q3 2026 release; Power Engineering (Mitsubishi demand); Public Power / Wood
   Mackenzie turbine report; POWER magazine (backlogs); Turbomachinery; Latitude Media (turbine prices).
4. **Texas becomes the data center state.** Baxtel: Texas has 32% of US data center capacity under
   construction vs 10% for Virginia; Bloomberg projects Texas >40 GW by 2028 (~30% of US demand).
   ERCOT saw ~474 GW of large-load requests (~90% data centers), more than five times its record peak;
   ERCOT load growth 4–6%/yr also comes from reshoring, electrification and population. Reported:
   Gov. Abbott effectively paused new data center projects pending a statewide grid audit (source was
   Fox: needs ERCOT, the Governor's office, the PUC or Texas Tribune before it can run). Mechanism:
   Texas's separate grid lets buyers deal directly with generators; most requested connections won't
   be built. Ties to SpaceX's Starbase campus and the turbine story. Maps to: reservoir, regulation,
   water-tower. No company stock angles. Leads (owner's research PDF 'AI Hardware Supply Chain', Nov 28 2026; its sections 8–10 and all stock, ETF, analyst-target and earnings-guidance content are OFF-LIMITS): Baxtel; ERCOT; Houston Public Media (legislature
   hearing); Bloomberg (via other reporting).
5. **Light moves inside the chip package (co-packaged optics), plus Marvell's Photonic Fabric.**
   The stages: copper (still viable inside the rack through 2028 per Broadcom's CEO) → pluggable
   optics (shipping today) → co-packaged optics → glass substrates with fully integrated optics
   (nothing in volume; Intel's own glass deployment ~2030, Samsung Electro-Mechanics after 2027).
   TSMC COUPE hybrid-bonds a 6nm electronic chip to a 65nm photonic chip; Nvidia Spectrum-X and
   Broadcom Tomahawk 6-Davisson use it. Lasers need indium phosphide (silicon can't emit light
   efficiently), which makes laser makers a chokepoint. CPO still costs ≥10% more than pluggables.
   Industry consolidation: Marvell agreed (Nov 2, 2026) to acquire Lumentum, closing expected H1 2028,
   NOT completed. No share prices or analyst views. Fold in Marvell's Supercomputing 2026 Photonic
   Fabric (primary): https://investor.marvell.com/news-events/press-releases/detail/1043/marvell-scales-connectivity-to-address-ai-infrastructures-next-bottleneck-at-supercomputing-2026
   pr.tsmc.com refuses automated readers: cite TSMC's COUPE role through Tom's Hardware,
   TrendForce or Taiwan News reporting instead.
   Maps to: pumping-station (primary), mains. Leads (owner's research PDF 'AI Hardware Supply Chain', Nov 28 2026; its sections 8–10 and all stock, ETF, analyst-target and earnings-guidance content are OFF-LIMITS): Marvell/Lumentum SEC Form 425; TSMC; Taiwan News
   (test and alignment tools); Tom's Hardware (glass roadmap); TrendForce; Creative Strategies.
6. **Transformer shortage, and Tesla's solid-state alternative.** Generator step-up transformer
   demand +274% (2019–2025), substation power transformers +116%; Wood Mackenzie sees a 15% shortage
   of power transformers and 8% of substations in 2026; GSU lead times passed 160 weeks by Q1 2026;
   US data center capacity ~24 GW now → 110 GW by 2030 (Wood Mackenzie). Executive Order 14420 on
   Chinese equipment could widen deficits (>$22B of imports exposed). Then Tesla Powercore (RE+,
   Nov 17): transformer + breaker + inverter in one unit, grid power straight to 800V DC.
   pv-tech.org refuses automated readers: use Tesla's own page or Electrek for Powercore.
   Maps to: mains (primary), reservoir. Leads (owner's research PDF 'AI Hardware Supply Chain', Nov 28 2026; its sections 8–10 and all stock, ETF, analyst-target and earnings-guidance content are OFF-LIMITS): Reuters via Kitco (transformer demand); Wood Mackenzie;
   GreenTech Lead; Utility Dive.
7. **SpaceX's $74B+ AI compute campuses: Starbase, TX (>$24B, self-generated power) and Cochise
   County, AZ (~$50B).** Gigawatts, on-site power, jobs. Maps to: reservoir, water-tower.
   Lead was a stock-news site: find SpaceX's own announcement, Reuters, or other primary reporting.
8. **SK hynix MARS: several AI servers share one pool of conversation (KV-cache) memory
   (Supercomputing 2026, Nov 20).** Maps to: pumping-station, treatment.
   Lead: https://news.skhynix.com/en/sc26-ai-hpc-exhibition/
9. **Ciena + Internet2: 800 Gb/s over 2,104 km of installed fibre with a pluggable optic.**
   Maps to: mains. Lead:
   https://www.telecomtv.com/content/access-evolution/ciena-and-internet2-reach-industry-record-for-longest-terrestrial-800-gbit-s-coherent-pluggable-link-56704/

## Maybe (only with a stronger source)

- US licences for 879,000+ AI chips to China: source to the House committee records. (regulation, pumping-station)
- Starlink direct-to-cell live in Mongolia via Mobicom: needs Starlink's or Mobicom's own announcement. (mains, tap)
- Tesla AI5 chip goes to Optimus, not cars: one Musk post; needs more numbers. (tap, pumping-station)
- Italy approves Tesla supervised FSD (12th EU country): needs the regulator or Reuters. (regulation, tap)
- What a gigawatt of AI compute earns (from the Oct 25 Scenario Map): strip every price target,
  rating and probability; keep capacity and revenue-per-GW mechanics. (water-tower, reservoir)
- Glass substrates slip to ~2030 for Intel: fold into the co-packaged optics brief as 'what comes next' unless new news makes it stand alone. (pumping-station)

## Done

- 2026-11-28-fcc-starmind-million-orbital-data-centers
- 2026-11-28-spacex-declines-bead-subsidies
- 2026-11-28-tesla-cybercab-orders-subscription

## Dropped

- Starlink in every Tesla by 2027 (single claim, weak source)
- FSD v14.3 update (incremental)
- Nvidia quarterly revenue (earnings framing)
- Tesla–SpaceX merger committees; JPMorgan S&P 500 note (investment framing)
- Starshield speed cap in Ukraine (military topic, partisan sourcing)
- From the AI Hardware Supply Chain PDF: ETF list, analyst targets, six-stock comparison, hedge-fund flows, P/E and earnings guidance (investment content, banned)
