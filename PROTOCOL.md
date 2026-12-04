# Research protocol and pre-registration: The New Genesis (Project Universe XXV)

**Protocol version:** `v5.0-protocol` (symmetric adaptive 1:1 focal carrying capacity `72 → 1,000`, exact $O(N)$ spatial hash indexing, emergent worn footpaths, and Two-Tier 1:1 3D LOD; built on `v4.0-protocol` Late Pleistocene 100,000-individual 1:1 vectorized metapopulation + Gurven & Kaplan 2007 vital-rate calibration, zero artificial refugia)  
**Principal investigator:** Dr. Sergio Buedo Martínez ([ORCID: 0000-0002-2964-1771](https://orcid.org/0000-0002-2964-1771) · [LinkedIn](https://www.linkedin.com/in/sergio-buedo-mart%C3%ADnez/))  
**Permanent DOI (Zenodo):** https://doi.org/10.5281/zenodo.24637313 (Concept DOI: `10.5281/zenodo.24637312`)  
**License:** GNU AGPL-3.0-only  
**Repository and open data:** https://github.com/sergiobuedo/the-new-genesis  
**Public observatory:** https://agobac-ia.es  

---

## 1. Aim of the study
This project tests whether autonomous, mortal software agents operating without human language cues or external intervention develop shared vocal symbols, cooperative habits, and cumulative material practices that improve survival compared with an instinct-only control population living under the same environment.

## 2. Pre-registered hypotheses
All inferential tests are evaluated across $N \ge 20$ independent random-seed paired runs (`Live` vs. `Null`) using the frozen `v4.0-protocol` codebase:

- **H1 (Survival under cultural transmission):** Populations with episodic memory, phonetic communication, social learning, and autonomous deliberation (`Live`) will retain more living individuals and suffer fewer extinctions than matched instinct-only controls (`Null`) across seasonal stress ($\alpha = 0.05$, one-tailed paired test).
- **H2 (Spontaneous lexical convergence):** Under lexical isolation (no human words allowed on the public acoustic channel), `Live` populations will converge on shared phonetic terms above zero across independent seeds.
- **H3 (Non-linear discovery order):** Because the simulation contains no fixed technology tree, the sequence in which populations discover core survival practices (for example, planting seeds versus controlling fire) will vary across independent runs rather than following a single human historical order.

## 3. Experimental setup and controls
1. **Planetary and biological parameters:** The environment uses Earth's physical dimensions ($R = 6{,}371\text{ km}$, surface area $510{,}072{,}000\text{ km}^2$, $23.4^\circ$ axial tilt, 24-hour days, 365-day years, and 270-day gestation) within an eight-planet solar system model (lunar tides and long-term orbital variation). Agents occupy real `(lat, lon)` regions alongside 42 fauna species, 22 flora species, and a continuous material-combination model (`backend/world/combinatorics.py`).
2. **One-to-one population accounting:** Every individual reported in the interface or in the dataset corresponds directly to one simulated agent recorded in `SQLite-WAL` and hashed in `event_chain.jsonl` (`SHA-256`). No population multipliers are applied.
3. **Epistemic isolation:** Automated tests (`tests/test_scientific_purity.py`, 13/13 passing) verify that agent prompts exclude simulation terms, human historical labels (`BCE`/`CE`), and modern material names. Time is tracked simply as planetary year and day.
4. **Equalized causal control, paleodemographic vital rates, and zero artificial refugia (`v4.0-protocol`):** Both `Live` and `Null` populations share the exact same physical and biological survival rules: authentic human ontogeny (founders aged 18–24 years; infants 0–1 year carried by caregivers; reproductive maturity at $\ge 14$ years), area-proportional ecological food productivity, human-calibrated immunocompetence and predator encounter intervals (aligned with empirical hunter-gatherer vital rates; Gurven & Kaplan, 2007), maternal nursing, parental provisioning, group huddling for warmth, instinctive use of healing plants, shelter-seeking in bad weather, equalized cross-lineage mating, and hunting when hungry. Artificial continental refugia and re-biogenesis are strictly disabled (`allow_refugia = False`) in both arms so extinction is 100% real. The only variable switched off in `Null` is symbolic cognition (LLM deliberation, phonetic language, cross-generational teaching, barter, and intentional material experimentation).
5. **Multi-scale 1:1 architecture (Era II Longitudinal Genesis, `seed = 4202`):** To reconcile realistic paleodemographic scale (Late Pleistocene effective metapopulation of $\approx 100{,}000$ individuals across Africa and Eurasia; Li & Durbin, 2011; Hu et al., 2023) with rich 3D LLM deliberation without using fake multipliers, `v4.0-protocol` couples two strictly 1:1 layers:
   - **Macro layer (`backend/world/metapopulation.py`):** 100,000 real, individually tracked agents in vectorized NumPy arrays across six continental macro-regions (real natural selection on heritable vitality, density-dependent fertility, seasonal mortality, and inter-continental migration; strictly zero cultural skill in `Null`).
   - **Micro focal layer (`agobac-ia.es` 3D microscope):** A Dunbar-scale focal band (45 initial adult founders, 15 per enclave) observed in full 3D with LLM cognition, phonetic lexicon, and progressive architecture.
   - **Historical archive:** Earlier pilot phases (`v1.0`–`v3.0`, including Era I longitudinal `seed = 4201` and the `v3_allee21` / `v3_dunbar45` calibration benchmarks) remain openly archived in git history and `live-telemetry` for full methodological transparency.
6. **Organic urban scalability (`v5.0-protocol`, longitudinal cut at Year 104 · Day 37,669):** To allow the 1:1 3D focal band to transition naturally from hunter-gatherer camps (`~72` individuals) into villages (`~180`), towns (`~400`), and cities (`up to 1,000` real 1:1 simulated citizens) without introducing any *Deus Ex Machina* or decorative sprites:
   - **Symmetric achievement-driven focal capacity (`compute_adaptive_focal_cap`):** Applied identically to both `Live` and `Null`. Base capacity remains `72`; societies organically unlock additional 1:1 focal capacity only through real crops planted, animals domesticated, standing structures built, and discoveries achieved (clamped to `[72, 1000]`). An instinct-only `Null` band with zero agriculture or architecture naturally remains at `72`.
   - **Exact $O(N)$ spatial hashing (`backend/world/spatial_grid.py`):** Neighbor lookups for structures, fauna, and mortal remains use cell-indexed exact Euclidean radius queries mathematically equivalent to brute-force scans.
   - **Two-Tier 1:1 3D LOD and emergent footpaths (`frontend/index.html`):** The closest `72` living individuals to the camera render as full animated `humanoid.glb` rigs; individuals `73..1,000` render at their exact `SQLite-WAL` `(x, y)` coordinates via a single-draw-call `THREE.InstancedMesh` colored by real lineage. High-traffic movement tiles organically wear into visible dirt and stone footpaths, and multi-story structures illuminate warmly at night.

## 4. Methodological limitations
- **Hybrid architecture (ABM + LLM):** Core physiology and ecology are governed by explicit Python rules, whereas higher-level social and cultural decisions rely on a local language model (`qwen2.5:1.5b`). The study therefore evaluates emergent dynamics in hybrid multi-agent systems, not biological evolution from scratch.
- **Residual model priors:** Even when lexical filters strip human terminology from prompts and speech, a pre-trained language model retains general reasoning patterns from its training corpus.
- **Longitudinal observatory cut:** The continuous public run (`seed = 4201`) received a biological bug fix (`v23.4`) at Day 2,692 to correct leftover day thresholds for infant care and mentorship. Formal statistical claims therefore rely on the frozen multi-seed benchmark (`chronicles/benchmark_results.csv`) rather than on the single longitudinal run.

## 5. Data availability
Raw replicate outputs are published in open tabular format (`chronicles/benchmark_results.csv` and `chronicles/benchmark_summary.json`) so any researcher can replicate the statistical analysis in R, SPSS, or Python.
