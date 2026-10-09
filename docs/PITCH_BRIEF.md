# GEOAI 04: Speaker Brief (what we built, what we will build, what we use, and why)

**For:** the team member presenting. **As of:** 9 Oct 2026, about 14:30. **Submission:** 10:00, 10 Oct 2026.
**How to use it:** each module below has a short "Say" script, the facts behind it, and a label for how solid each fact is.

**Labels used throughout:** **[built]** = exists in the repo today · **[measured]** = a number our code produced, saved in a file · **[published]** = a number from someone else's paper, not reproduced by us · **[planned]** = not built yet · **[unverified]** = still needs a check. **Never present a [planned] or [published] item as ours.**

---

## Module 1: The problem and why it matters (about 45 s)

**Say:** "After a flood or a construction boom, agencies compare two satellite images to see what changed. The trouble is that most pixel change is not real: crops grow, seasons turn, the sun moves, clouds pass. A naive comparison floods analysts with false alarms, and a raw pixel mask isn't something a GIS team can act on. The official statement asks us to take a before and an after tile, separate critical change from false alarms, and return attributed polygons in severity tiers on a before/after web map."

**Facts:** the five official requirements (input two co-registered GeoTIFFs; Siamese CNN, pretrained ViT difference or spectral index; morphological filtering and Rasterio polygonisation; polygons with area in m², magnitude and centroid; a GeoPackage or GeoJSON in severity tiers on a split-view web map) are pasted in `docs/PROJECT_PLAN.md` §2.1.

**Why the public cares:** emergency teams need to know **where, how much and what first**, not just that a flood happened. Rescuers know *that* an event occurred; they do not know the extent over hundreds of square kilometres, which roads are cut or how many hectares of farmland are under water.

**Honest limit to say out loud:** 10 m satellite imagery cannot detect people. We **prioritise where to look**; we do not find victims.

---

## Module 2: What we have built (about 1.5 min)

| # | What | Status | Evidence |
|---|---|---|---|
| 1 | **Full plan and documents**: master plan, backend plan, frontend plan, 24-hour schedule, options study, prior-art survey, M8 data decision | **[built]** | `docs/`, `BACKEND_PLAN.md`, `FRONTEND_PLAN.md` |
| 2 | **Prototype change-detection pipeline** for high-resolution images: wrap pair as GeoTIFFs, check, histogram match, change engine (naive baseline and pretrained Siamese BIT), morphological clean-up, vectorise, attributes, severity tiers, GeoPackage and GeoJSON | **[built]**, ran on LEVIR-CD pairs | `prototype/pipeline.py` |
| 3 | **M8 radar flood engine** (Sentinel-1): speckle filter, event-level threshold, region growing, permanent-water removal, polygons with area, confidence, reason and tier | **[built]** by Ayush | `engine/radar.py` |
| 4 | **FastAPI service**: health, results, and a radar analysis endpoint that takes a GeoTIFF and returns flood polygons | **[built]** | `api/main.py` |
| 5 | **Working web prototype**: swipe between optical and radar, false-alarm toggle, ranked polygons, details, accuracy panel, GeoJSON export. Single HTML page; runs locally at `http://127.0.0.1:8000` | **[built]** | `web/index.html` |
| 6 | **Evaluation harness for M8** on the official Sen1Floods11 splits | **[built]** | `ml/m8_experiments.py`, `eval/` |
| 7 | **Sentinel-2 scene search and area reader** for the optical demo scenes | **[built, not yet tested end to end]** | `engine/s2.py` |
| 8 | **Tests**: 14 reported passing (8 engine, 6 API) | **[built]**, reported by Ayush; not re-run by us yet | `tests/` |

**Numbers we can quote (each is [measured] and saved in a file):**

| Result | Value | File |
|---|---|---|
| Prototype, pretrained BIT vs naive difference, F1 | **0.93 vs 0.30** (IoU 0.86 vs 0.17) | README; **7 hand-picked sample tiles, so optimistic** |
| No-change scene: alerts raised | **188 naive, 0 ours** | README; that scene was in the model's training split, so re-test on an unseen pair |
| Speed | about 7 s for 11 tiles on a CPU | README |
| M8 radar, all 68 Assam chips: flood IoU / precision | **0.41 / 0.79** vs naive **0.175 / 0.19** | `eval/results/m8_sen1floods11_india.json` |
| M8 detections | **129,765 raw blobs down to 1,477 polygons** | same file |
| M8 on official test split / unseen Bolivia / India test (flood IoU) | 0.287 / 0.697 / 0.571 vs naive 0.141 / 0.337 / 0.273 | `eval/results/m8_sen1floods11_experiments.json` |

**Say the limits:** "The 0.93 comes from seven sample tiles; the published full-test number for that model is about 0.89, which we did not reproduce. M8 is single-date water mapping because the public labelled set has no pre-event radar, so our measured number is a lower bound. Radar also misses flooded vegetation and flooded streets, so we call the output an open-water flood extent estimate."

**Also tell them how we did the research:** Ayush **cloned and inspected 10 past projects** (stacks, datasets, whether results were real). Finding: **nobody ships the full solution with real results**; several use simulated data or ship no trained weights, and **none reports false alarms per km² or a reason per polygon**. That is where we differentiate. (Source: `docs/PRIOR_ART_TECH_STACKS.md`. It is a team survey, with each claim labelled verified, author-reported or unverified.)

---

## Module 3: What we will build (about 2 min)

**Say:** "We are building a website where an officer opens a scene or uploads two images and gets a before/after swipe map of what truly changed, ranked by severity, with false alarms filtered out, an impact summary, and exports. It is built in layers so that the demo can never fail."

### 3.1 Components to build

| # | Component | What it does | Owner role | Status |
|---|---|---|---|---|
| C1 | **Ingest and validate** (`engine/ingest.py`) | Check CRS, bounds and resolution; reproject; histogram match; sub-pixel shift check | R2 engine | Planned (logic exists in the prototype) |
| C2 | **Spectral engine** (`change_spectral.py`) | NDVI / NDBI / NDWI differences, change-vector magnitude, Otsu; types: built-up gain, vegetation loss, water gain or loss | R2 | Planned |
| C3 | **Temporal composites + persistence** (`composite.py`, `persistence.py`) | Median of several least-cloudy scenes per period; keep a change only if it appears in at least 2 later scenes | R2 | Planned (**our method USP**) |
| C4 | **Learned model** (`change_learned.py`) | Small Siamese U-Net **retrained on OSCD** (real Sentinel-2 change labels) | R1 ML | Planned |
| C5 | **Deep VHR mode** (`change_deep.py`) | Pretrained BIT, only for 0.5 m RGB imagery | R1 | Prototype exists |
| C6 | **False-alarm filters** (`filters.py`) | Seasonal rule, cloud and shadow mask, morphology, minimum area, **drop counts per rule** | R2 | Planned |
| C7 | **Vectorise and attributes** | Rasterio polygons; area in m², magnitude, centroid, type, reason, score, tier, confidence | R2 | Prototype exists |
| C8 | **Impact stage** (`impact.py`) | Hectares changed, **cropland affected** (ESA WorldCover), buildings and roads touched (OpenStreetMap), with sources | R4 data | Planned |
| C9 | **Radar flood mode M8** | Sentinel-1 flood extent that works under monsoon cloud | Ayush | **Engine built; before/after and OPERA test to do** |
| C10 | **Evaluation** (`eval/`) | Held-out OSCD metrics with **95 % confidence intervals**, the **ablation table** (what each rule removed), no-change pair, calibration error, speed | R1 | Planned |
| C11 | **API** (FastAPI) | Demos, live analysis jobs, results, exports, review | R2 | Partly built (radar endpoint) |
| C12 | **Exports** | GeoPackage, GeoJSON, CSV/KML field pack, **one-page PDF with a QR code** | R2 | Planned |
| C13 | **Web app** | See 3.2 | R3 | Prototype page exists; real app planned |
| C14 | **Browser-first engine (optional)** | Runs the spectral engine and the exported small model in the page with a **live sensitivity slider** | R3 + R1 | Planned, optional |
| C15 | **Tests and CI** | pytest, ruff, Vitest, Playwright, GitHub Actions | All | Partly built |
| C16 | **Deployment** | Vercel for the site; a hosted container for the API; static-first demo data | R2 + R3 | Planned |

### 3.2 Frontend parts

| Part | Choice | What it is for |
|---|---|---|
| Framework | **React 19 + Vite + TypeScript** | Fast build and deploy; the team built a React + MapLibre app before |
| Styling | **Tailwind CSS** | Consistent UI without a design system |
| Map | **MapLibre GL JS** | Open source, no key, live filter expressions, polygon layers |
| Swipe compare | **maplibre-gl-compare** (two synced maps) | The before/after split view the statement requires; fallback is an opacity slider |
| Base map | **OpenFreeMap** styles | No key or billing |
| Data fetching | **TanStack Query** | Caching, retries, loading and error states |
| UI state | **Zustand** | Filters, selected polygon, toggle state |
| Routing | **React Router** | Scenes, Result, Analyse, Accuracy, About |
| Evidence panel (**X5**) | Tables and small charts | Ablation table, held-out metrics with intervals, limits box |
| Offline (**X3**) | **vite-plugin-pwa** | The demo works with no network |
| Live sensitivity lab (**X1**, optional) | Web Worker + in-browser compute | Drag the threshold, watch false alarms vanish |
| Permalink + QR | URL state + a QR library | Send a result to a phone with no sign-in |
| PDF export | Server-side **fpdf2** (prebuilt for demos) | One-page report with a QR code |
| Tests | **Vitest, Testing Library, Playwright** | Unit, component and one end-to-end smoke test |
| Hosting | **Vercel** | Free, a preview URL per push |

**Today's reality:** the page running now is a single HTML file by Ayush. It proves the interaction design and the numbers; the React app replaces it.

### 3.3 Order of building (what protects us)
1. **Core (must ship):** static-first demo data, spectral engine, composites and persistence, ablation table, OSCD-trained model, evidence panel, offline PWA, permalink, QR, PDF, tests, deployment.
2. **Optional layer:** browser-first compute with the live slider.
3. **Gated:** M8 integration into the main site, only after the whole pipeline works end to end.
4. **Cut list if behind:** Hindi PDF and language switch, deck.gl, permits and no-build zones, WorldPop, then the PDF as a last resort.

---

## Module 4: What we will be using, and what we considered (about 2.5 min)

**Say:** "For every layer we listed the realistic options, scored them on how unique, reliable and good in results they are, and chose. Where a harder option gives something the easy ones cannot, we picked it as an optional layer and kept a safe fallback."

### 4.1 Backend and architecture

| Option | What it is | Chosen? | Why |
|---|---|---|---|
| **B4 Static-first files** | Precompute results, ship as files; the site just reads them | **Yes, core** | The deployed demo cannot fail, because nothing has to be running |
| **B1 FastAPI + Rasterio + PyTorch** | Python server with the real GIS and ML libraries | **Yes, core** | Handles big scenes and all formats; the engine that produces our numbers |
| **B3 Browser-first compute** | The browser reads the image area and runs the analysis itself (ONNX Runtime Web, WebGPU with WebAssembly fallback) | **Yes, optional layer** | Hard, but gives what a server cannot: a live sensitivity slider, offline use and, for private uploads, imagery that never leaves the machine. It does **not** raise accuracy. Limited to small areas |
| B2 Hosted container (Hugging Face, Render, Cloud Run) | Where the Python server lives | Needed for B1 | **Hugging Face Docker Spaces may now need a paid plan** (docs and July 2026 forum posts conflict), so the host is confirmed first |
| B5 Google Earth Engine | Google's archive and compute | No | Needs an approved account; cannot be reproduced in CI |
| B6 Serverless GPU | Rent a GPU per request | No | We do not need a GPU at serve time |
| B7 Laptop + tunnel | Run the API on a laptop | Backup only | Fragile at a venue |

### 4.2 Storage

| Option | Chosen? | Why |
|---|---|---|
| **Plain files** (GeoJSON, GPKG, COG) | **Yes** | Simple, reliable, opens in QGIS |
| GeoParquet + DuckDB-WASM | Stretch | Judges could query results with SQL in the browser; medium effort |
| SQLite | Only if needed | For review state |
| PMTiles / vector tiles | Only for huge polygon counts | Not needed at our scale |
| **PostGIS** | **No, future work** | A hard option that gives real multi-user, multi-scene spatial queries. Mention it as the answer to "how does this scale to a district?" |

### 4.3 Models and methods

| Option | What it is | Chosen? | Why |
|---|---|---|---|
| **M7 Composites + persistence** | Median of several clear scenes; keep a change only if it repeats | **Yes, core** | Attacks false alarms directly with no deep model; cheap; reliable |
| **M9 Uncertainty + ablation** | Calibrated confidence and a table of what each rule removed | **Yes, core** | Turns "false-alarm-first" from a claim into a measured table |
| **M3 Siamese U-Net on OSCD** | Our own small model on real Sentinel-2 change labels | **Yes, core** | Matches the statement's "lightweight U-Net"; right resolution. OSCD is small, so expect modest numbers |
| **M1 Spectral indices + Otsu** | NDVI/NDBI/NDWI differences | **Yes, core** | Fast, interpretable, the safe fallback |
| **M8 Sentinel-1 radar flood mode** | Radar sees through cloud; new water is a drop in backscatter | **Gated, engine built** | Highest social impact (monsoon floods), and Ayush's survey found no past project ships it. Data sourcing is decided |
| M2 Random forest baseline | Classic ML | Optional | Extra baseline only if time |
| M4 BIT / pretrained VHR | Strong on 0.5 m aerial images | Only for VHR input | Wrong resolution for Sentinel-2 |
| M6 AlphaEarth embeddings | Compare a place's yearly vector between years | Optional case study | Annual only, so it cannot map a flood; no benchmark overlap with OSCD |
| M5 Foundation models (Prithvi) | Huge pretrained model | No | Heavy for 24 h; I found no published OSCD result |

### 4.4 Frontend options

| Option | Chosen? | Why |
|---|---|---|
| **React + MapLibre (F3)** | **Yes** | Reliable, live filter expressions, compare plugin; not unique, so the difference comes from what we put on it |
| Live sensitivity lab (X1) | Optional | Unique and visual; needs the browser engine |
| Evidence panel (X5) | **Yes** | Cheap; makes the honesty visible |
| Offline PWA (X3) | **Yes** | Demo works with no network |
| Permalink, QR, PDF | **Yes (added)** | Phone hand-off with no sign-in; a report an officer can forward |
| Streamlit / Gradio, Leaflet | No | Looks like a notebook demo / weak at filtering many polygons |
| deck.gl, OpenLayers, Cesium, Next.js | No | Unneeded at our scale, steeper, or flashy with no value |

### 4.5 The M8 data decision (Ayush)

| Role | Source | Why |
|---|---|---|
| Train / calibrate | **Microsoft Planetary Computer** `sentinel-1-rtc` (about 2016 to April 2026) | Free, **no account**, already terrain corrected |
| Test | **NASA OPERA RTC-S1** via ASF (free Earthdata login; 2026 scenes) | Has 2026 scenes; a **different processor**, so it tests generalisation |
| Labels | **Sen1Floods11** (public bucket; includes 68 Assam chips) | Hand-labelled ground truth |
| Reference | **Copernicus GFM** | Independent flood map for 2026 events |

Planetary Computer reportedly stopped ingesting new scenes on 17 April 2026 (GitHub issues #473, #472; **[unverified]** by us), so it is used only for training and OPERA for 2026 testing. **Five live checks are still open (V-M8-1 to V-M8-5).**

---

## Module 5: What makes us different (about 1 min)

**Say:** "Most teams will submit React, a map and a pretrained model. We differ in three places that a judge can check: the method, the evidence and the architecture."

1. **Trust layer.** Composites and persistence, calibrated confidence, and an ablation table showing how many false alarms each rule removes, plus an unseen no-change pair that should give about zero polygons.
2. **Honest evidence.** Held-out numbers with 95 % confidence intervals, limits written on the page. A user's own run has no labels, so we show calibrated confidence and data-quality flags, not a made-up F1.
3. **Architecture.** Static-first so the demo never fails; browser-first compute as an optional layer; permalink and QR so a result moves to a phone with no sign-in.
4. **Radar flood mode.** Works under monsoon cloud, the season when optical fails.

---

## Module 6: Timeline and what remains (about 45 s)

| When | Milestone |
|---|---|
| Now (14:30) | Plan merged to `main`; M8 engine and web prototype on `main`; basic site runs locally |
| 18:00 | Checkpoint 1: one real optical scene through the CLI; the React swipe map deployed |
| 21:00 | ML decision gate: choose the model on validation, then test cities **once** |
| 23:00 | Checkpoint 2: the deployed site works with the API off; held-out numbers exist |
| 03:00 | Feature freeze |
| 07:00 | Repo freeze; 08:15 submit; 09:00 to 10:00 buffer |

**Open risks to name honestly:** a clean post-flood Sentinel-2 image is not confirmed; the learned model may not beat the spectral baseline (we then report both); the API host choice; the radar before/after change version is not yet measured.

---

## Likely questions, with short answers

| Question | Answer |
|---|---|
| Why not just let rescuers inspect? | They know *that* it happened, not the extent, access or quantities over hundreds of km². We rank where to go first and how many hectares and buildings are affected. |
| Your F1 of 0.93 looks high | Seven hand-picked tiles, pretrained model. The published full-test value is about 0.89. We also report held-out results on a harder dataset with intervals. |
| Why retrain on OSCD? | The pretrained BIT model is for 0.5 m RGB, not 10 m Sentinel-2. OSCD has real Sentinel-2 change labels. Published frozen-backbone results are roughly F1 41 to 53, so we expect modest numbers and report them honestly. |
| How do you handle seasons and clouds? | Composites of several clear scenes, persistence across more than one later scene, a seasonal-vegetation rule, a cloud and shadow mask, and radar for floods. |
| Does it find victims? | No. It prioritises search zones. 10 m imagery cannot see people. |
| What if the server is down? | The deployed demo uses precomputed files and works offline as a PWA. |
| What about privacy? | Analysis can run in the browser; imagery stays local. Sharing is opt-in and uploads only derived polygons. |
| Is this new? | The ingredients are public. Our contribution is measured false-alarm suppression, a reason per polygon, impact numbers, honest evidence and a working radar flood mode. A 10-repo survey found none that reports false alarms per km². |
| Why not a mobile app? | The statement asks for a web map; a link works on any device with no install. |
| How does it scale to a district? | Tiled and windowed processing now; PostGIS and a job queue as future work. |

---

## Sources behind the claims

- Official statement and datasets: `docs/PROJECT_PLAN.md` §2.1
- Prior-art survey: `docs/PRIOR_ART_TECH_STACKS.md`
- M8 data decision: `docs/M8_RADAR_FLOOD_DATA.md`; measured results: `eval/README.md`, `eval/results/*.json`
- Options and scores: `docs/TECH_OPTIONS.md`
- Published context used in the options study: OSCD frozen-backbone baselines (arXiv 2303.06670), Prithvi-EO-2.0 (arXiv 2412.02732), Sen1Floods11 (CVPRW 2020), ONNX Runtime Web docs, Hugging Face Spaces docs and forum, AlphaEarth Foundations (DeepMind and Earth Engine docs)
