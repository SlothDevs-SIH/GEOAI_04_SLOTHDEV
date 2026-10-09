# Package: `soham_backend` (Product pipeline, service and deployment)

**Owner:** Soham · **Branch to create:** `soham_backend` (from the Stage 1 commit) · **Size:** about 25 hours of work, shared across the 6 tasks below
**Read first:** [`CONTRACTS.md`](CONTRACTS.md) (the six seams) · **Partner package:** [`ayush_backend.md`](ayush_backend.md)

---

## 1. What this package is

Everything **around** the detectors: making the optical method more trustworthy, turning polygons into
impact numbers, producing the files and reports, serving it all through an API, and deploying it.

**You never need the ML model or the radar code to build or test any of this.** Develop against the
spectral detector and the synthetic scenes in `tests/synth_s2.py`. Anything that needs the partner's
work (`mode=learned`, `mode=radar`) returns "not installed" until integration.

---

## 2. What you own

| Area | Files |
|---|---|
| Method hardening | `engine/composite.py`, `engine/persistence.py`, `engine/quality.py` |
| Evidence | `eval/ablation.py` → `eval/ablation.json` |
| Impact | `engine/impact.py` |
| Reports | `engine/report.py` (PDF + QR) |
| Registry | `engine/detectors.py` |
| Service | `api/` (all of it), `scripts/export_demo_assets.py`, `scripts/fetch_demo_scenes.py` |
| Delivery | `Dockerfile`, `.github/workflows/ci.yml`, `requirements.txt`, `.env.example` |
| Already built (Stage 1) | `engine/ingest.py`, `change_spectral.py`, `filters.py`, `vectorise.py`, `attributes.py`, `export.py`, `run.py`, `config.py`, `s2.py` |

**You do not touch:** `ml/`, `engine/change_learned.py`, `change_deep.py`, `radar.py`, `radar_run.py`, `s1.py`, `eval/results.json`.

---

## 3. Tasks

### T1. Real-data run and demo scenes (about 3 h) → first, it unblocks everything
| Step | Detail |
|---|---|
| Fetch | `python scripts/fetch_demo_scenes.py` for `pune-hinjewadi`, `navi-mumbai-airport`, `season-control` (the footprint fix is already in) |
| Run | `python -m engine.run demos/<id>/before.tif demos/<id>/after.tif --out out/<id> --preset encroachment` |
| Look | Open `changes.gpkg` in QGIS; screenshot it. Tune thresholds in `config.Params` **on these scenes only**, write the final values in `config.py` |
| Flood scene | Choose by post-event AOI cloud below 5% and a before date in the same season. Do not fake a flood |
| Done when | Three real scenes run end to end; raw → filtered numbers recorded for each; a QGIS screenshot saved in `docs/img/` |

### T2. Composites, persistence and data-quality flags (about 4 h) → method USP
| Module | What it does |
|---|---|
| `engine/composite.py` | Search several least-cloudy scenes per period (`s2.search` with `bbox_ll`), mask with SCL, take the **per-pixel median** to build the before and after images; record scene ids and dates |
| `engine/persistence.py` | For encroachment, keep a change only if it appears in **at least 2 post-event scenes**. Flood preset skips it (floods are transient) |
| `engine/quality.py` | Per-pair flags: cloud %, co-registration shift, season gap in days, resolution. Returned in `summary.warnings` and a new `summary.quality` key |
| Wiring | `run.py` gets `--composite N` and `--persistence K` options; defaults off so Stage 1 behaviour is unchanged |
| Tests | Synthetic: a one-scene cloud is removed by the median; a change in only 1 of 3 later scenes is dropped by persistence; quality flags fire on a shifted or seasonally mismatched pair |
| Done when | On the Pune scene, composites + persistence lower the raw → filtered false alarms compared with single scenes, and the numbers are in the ablation file (T3) |

### T3. Ablation and false-alarm evidence (about 2 h) → trust USP
| Step | Detail |
|---|---|
| `eval/ablation.py` | For a matched-season pair, a mismatched-season pair and an **unseen no-change pair**: report raw detections and how many pixels and polygons **each rule removes** (histogram match, cloud mask, seasonal rule, composite, persistence, morphology, minimum area). Also **false alarms per km²** |
| Output | `eval/ablation.json` (own file; never edits `results.json`) |
| Done when | One command regenerates the table; the no-change pair gives about zero polygons |

### T4. Impact stage (about 4 h)
| Quantity | Source | Notes |
|---|---|---|
| Hectares changed, by tier and type | The polygons | Always available |
| **Cropland affected (ha)** | **ESA WorldCover 2021** (class 40), windowed read from the open bucket | Cache a crop per demo scene |
| **Buildings and road segments touched** | OpenStreetMap through Overpass, cached as GPKG per scene | Never call Overpass at serve time |
| Output | `impact` block added to `summary.json`: `{cropland_ha, buildings, road_segments, sources: [...]}` |
| Rules | Label values as "estimates from open data", with the source and date. Show "no data" instead of 0 when a layer is missing |
| Tests | A polygon over a known cropland patch and a known building footprint returns the expected numbers |
| Done when | The flood or encroachment demo scene has a filled impact block with sources |

### T5. Reports, API, jobs and static demo export (about 8 h)
| Piece | Detail |
|---|---|
| `engine/report.py` | One-page PDF with **fpdf2** (no system libraries): map snapshot, totals, impact block, top 10 changes, sources, limits, and a **QR code** (`qrcode`) to the permalink |
| API routes | Follow the contract in `BACKEND_PLAN.md` section 6: `GET /health`, `/demos`, `/demos/{id}/result`, `/summary`, `/preview/{side}`, `POST /analyze` (optical), `GET /jobs/{id}`, `/jobs/{id}/result`, `/export`, `PATCH /jobs/{id}/features/{fid}` (idempotent), `GET /metrics` (reads `eval/results.json` + `eval/ablation.json`; returns what exists) |
| Jobs | Thread pool; one JSON state file per job in `runs/<job_id>/`; no database |
| Soft dependencies | `mode=learned` or `mode=deep` → uses `engine/detectors.py`; if missing, return `501` with a plain message. `mode=radar` → calls `engine.radar_run.run` if present, else `501` |
| Keep working | The existing `/api/analyze/radar` endpoint and its tests keep passing until integration |
| `scripts/export_demo_assets.py` | For each demo scene write `web/public/demos/<id>/`: `meta.json`, `before.webp`, `after.webp`, `result_filtered.geojson`, `result_raw.geojson`, `summary.json`, `crops/`, `exports/` (GPKG, GeoJSON, PDF) |
| Tests | API tests with FastAPI's TestClient: health, a demo job to `done`, GeoJSON validity and required properties, every export format downloads, review PATCH twice is a no-op, `/metrics` works when files are missing, `501` for missing detectors |
| Done when | The web app can render a demo from the static folder, and every optical endpoint passes its test |

### T6. Delivery (about 4 h)
| Piece | Detail |
|---|---|
| CI | `.github/workflows/ci.yml`: Python 3.11, install `requirements.txt`, `ruff check .`, `pytest -m "not slow"`; add the web job later |
| `Dockerfile` | `python:3.11-slim`, CPU wheels, `uvicorn api.main:app --host 0.0.0.0 --port 7860`, `/health` check |
| Hosting | **Check first** whether a free Hugging Face Docker Space can be created. If not: Render (spectral only, small memory) or another host. Document the choice in `docs/` |
| CORS and secrets | `ALLOWED_ORIGINS` from the environment; `.env.example` stays free of real values |
| Done when | CI is green on a push, the container builds and answers `/health`, and the URL is in the README |

---

## 4. Order and checkpoints

| When | Milestone |
|---|---|
| 19:00 | T1 done (real scenes run, thresholds tuned); T2 composites working |
| 22:00 | T2, T3 and T4 done; API skeleton with demo routes and tests |
| 00:00 | **Merge-ready:** T5 and T6 done; all tests and lint green; a short "what is in this branch" note at the top of this file |

**Interim rule:** commit small and often; keep `soham_backend` always green (`pytest` and `ruff`).

---

## 5. Definition of done

- [ ] Three real scenes run end to end with recorded raw → filtered numbers; QGIS screenshot saved.
- [ ] Composites and persistence work and are measured in `eval/ablation.json`.
- [ ] The no-change pair gives about zero polygons; false alarms per km² are reported.
- [ ] Impact block with named sources on the demo scenes.
- [ ] PDF with a QR code, GPKG, GeoJSON, CSV/KML downloads.
- [ ] Every optical API route passes its test; missing detectors return `501`, never a crash.
- [ ] `ruff` and `pytest` are green; Docker builds; CI is green; the live `/health` URL works.
- [ ] No edits to the partner's files.
