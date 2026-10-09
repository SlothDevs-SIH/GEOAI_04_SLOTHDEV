# Shared Contracts: the seams between `soham_backend` and `ayush_backend`

Both packages are built **at the same time and never wait for each other**. They only meet at the
six seams below. **These seams are frozen.** If one must change, tell the other person first and
change it in this file in the same commit.

Packages: [`soham_backend.md`](soham_backend.md) · [`ayush_backend.md`](ayush_backend.md)

---

## Starting point (Stage 1, done)

Both packages branch from the same commit, which contains the working optical pipeline:

| Piece | File | State |
|---|---|---|
| Read and align a before/after pair | `engine/ingest.py` | Done, tested |
| Spectral detector (NDVI / NDBI / NDWI rules) | `engine/change_spectral.py` | Done, tested |
| False-alarm filters with drop counts | `engine/filters.py` | Done, tested |
| Polygons + attributes + tiers | `engine/vectorise.py`, `engine/attributes.py` | Done, tested |
| Exports (GPKG, GeoJSON, CSV, KML, summary, audit) | `engine/export.py` | Done, tested |
| Command-line runner | `engine/run.py` | Done, tested |
| Synthetic test scenes | `tests/synth_s2.py` | Done (**shared, read-only**) |
| Sentinel-2 scene search and area reader | `engine/s2.py` | Works on real data (footprint check added) |
| Radar flood engine (single date) and its API | `engine/radar.py`, `api/main.py` | Built by Ayush, tests pass |

---

## Seam 1: the detector plug-in

Every change detector is one file `engine/change_<name>.py` that exposes **one function**:

```python
def detect(pair: engine.ingest.Pair, params: engine.config.Params) -> engine.change_spectral.Change
```

`Change` (already defined in `engine/change_spectral.py`) has these fields:

| Field | Type | Meaning |
|---|---|---|
| `magnitude` | float32 array (H, W), 0 to 1 | How strongly each pixel changed (a model probability is fine) |
| `type_map` | uint8 array | 0 none, 1 built_up_gain, 2 vegetation_loss, 3 water_gain, 4 water_loss |
| `candidates` | bool array | Pixels the detector says changed, **before** the false-alarm filters |
| `swir_support` | bool array | Used by the seasonal filter; a learned detector may set it all `True` |
| `d_ndvi`, `d_ndbi`, `d_ndwi`, `d_swir` | float arrays | Index differences, used to write the `reason` text |
| `valid` | bool array | Pixels usable in both images |
| `gate` | float | The threshold that was applied (for the summary) |

**How a learned detector fills it:** call `change_spectral.detect(pair, params)` to get the types and
index differences, then **replace** `candidates` and `magnitude` with the model output
(`candidates = prob >= threshold`, `magnitude = prob`). Pixels with no spectral type get
`built_up_gain`. Nothing else in the pipeline changes.

**Who owns what:**
- `soham_backend` owns `engine/detectors.py`, the registry that imports detectors **lazily** and
  skips any that are missing: `{"spectral", "learned", "deep"}`.
- `ayush_backend` owns `engine/change_learned.py` and `engine/change_deep.py`.
- A missing detector must never crash the system: the API reports it as `"unavailable"`.

---

## Seam 2: the radar run

Radar is not optical, so it has its own runner with the **same outputs and return shape** as
`engine.run.run`:

```python
# engine/radar_run.py   (owned by ayush_backend)
def run(before: str, after: str, out_dir: str, preset: str = "flood", **overrides) -> dict
```

- Writes `changes.gpkg`, `changes.geojson`, `raw.geojson`, `field_pack.csv`, `summary.json`, `audit.json`
  into `out_dir`, using `engine.export.write_all` (owned by Soham; Ayush **calls** it, never edits it).
- Returns the same dict shape as `engine.run.run` (Seam 5).
- Polygon properties must follow Seam 4.

`soham_backend` calls it from the API for jobs with `mode="radar"`, and returns `501 not installed`
when `engine.radar_run` is missing.

---

## Seam 3: the evaluation file

`ayush_backend` writes `eval/results.json`. `soham_backend` only **reads** it (for `GET /metrics`
and the Accuracy page). Soham's own ablation output is a **separate** file, `eval/ablation.json`,
so the two never touch the same file.

```json
{
  "generated_utc": "2026-10-09T22:00:00+00:00",
  "commit": "abc1234",
  "seed": 42,
  "oscd": {
    "split": { "train_cities": 11, "val_cities": ["..."], "test_cities": 10 },
    "methods": {
      "naive":    { "precision": {"value": 0.0, "ci95": [0.0, 0.0]}, "recall": {...}, "f1": {...}, "iou": {...} },
      "spectral": { "...same keys..." },
      "learned":  { "...same keys..." }
    },
    "default_method": "spectral",
    "threshold": 0.5,
    "ece": 0.0
  },
  "m8": { "source": "eval/results/m8_sen1floods11_experiments.json", "summary": {} },
  "speed_s_per_km2": { "spectral": 0.0, "learned": 0.0 },
  "notes": ["held-out cities, tuned on validation only"]
}
```

Rules: numbers only come from code that ran; `ci95` is a bootstrap interval; the test cities are used once.

---

## Seam 4: the polygon properties

Every output polygon, from any detector, has exactly these properties (they are what
`engine/attributes.py` already writes):

`id, area_m2, magnitude, confidence, change_type, reason, score, tier, needs_review, review_status,
centroid_lat, centroid_lon`

- `tier` is one of `low, medium, high, critical`. `change_type` is one of `built_up_gain, vegetation_loss, water_gain, water_loss`.
- Radar polygons use `water_gain` and add the extra property `flood_depth_db` (optional).
- Radar's current `area_ha` is kept as an **extra** property; `area_m2` is the required one.

---

## Seam 5: the run summary

`engine.run.run` (and `radar_run.run`) return this dict, which is also written to `summary.json`:

`raw_detections, after_filter, dropped_px {name: pixels}, total_area_m2, by_tier, by_type, mode, preset,
pixel_size_m, magnitude_gate, shift_px, runtime_s, area_km2, s_per_km2, warnings, files`

New keys may be **added** by either side; existing keys are never renamed or removed.

---

## Seam 6: weights and configuration

| Item | Rule |
|---|---|
| Weights | `models/siamunet_oscd.pt`, `models/siamunet_oscd.onnx`, `models/bit_levir.pt`. Not in git: they are release assets (large files). The loaders look in `models/` and fail soft. |
| Config | `engine/config.py` is owned by Soham. Ayush keeps model settings in his own `engine/config_ml.py`. Nobody edits the other's config file. |
| Secrets | `.env` only (git-ignored). `.env.example` lists the names. Ayush owns the Earthdata and GFM token names. |
| Dependencies | Soham owns `requirements.txt` (core). Ayush owns `requirements-ml.txt` (torch, onnx, scikit-learn and the like). Neither edits the other's file. |

---

## File ownership (no overlaps)

| Path | Owner |
|---|---|
| `engine/ingest.py`, `change_spectral.py`, `filters.py`, `vectorise.py`, `attributes.py`, `export.py`, `run.py`, `config.py`, `s2.py` | **Soham** |
| `engine/composite.py`, `persistence.py`, `quality.py`, `impact.py`, `report.py`, `detectors.py` | **Soham** |
| `api/` (all of it, including the existing radar endpoint) | **Soham** |
| `eval/ablation.py`, `eval/ablation.json` | **Soham** |
| `scripts/` , `Dockerfile`, `.github/`, `requirements.txt`, `.env.example` | **Soham** |
| `ml/` (all), `eval/results/`, `eval/results.json`, `eval/metrics.py`, `eval/build_results.py` | **Ayush** |
| `engine/change_learned.py`, `change_deep.py`, `radar.py`, `radar_run.py`, `s1.py`, `config_ml.py`, `engine/weights/` | **Ayush** |
| `requirements-ml.txt`, `models/` | **Ayush** |
| `tests/synth_s2.py`, `tests/test_engine_optical.py` | **Shared, read-only** (add new test files instead) |
| `web/` | Frontend (outside both packages) |
| `docs/` | Each person edits only their own package file and their own notes |

---

## Integration plan (done by Soham, after both packages reach "merge-ready")

| Step | What | Check |
|---|---|---|
| 1 | Merge `ayush_backend` into `soham_backend`, resolve nothing (no shared files) | `pytest` green |
| 2 | Register `learned` and `deep` in `engine/detectors.py`; make `run.py` pick the detector by `--mode` | Run the learned detector on a synthetic pair and on a real scene |
| 3 | Wire `radar_run.run` into the API for `mode=radar` | Radar job returns polygons in the Seam 4 format |
| 4 | `GET /metrics` merges `eval/results.json` and `eval/ablation.json` | Matches the Accuracy page schema |
| 5 | Rebuild the demo assets (`scripts/export_demo_assets.py`) with the final default detector | The static demo folder opens in the web app |
| 6 | Full test run, lint, Docker build, deploy | CI green, health check on the live URL |

**Target times:** both packages merge-ready by **00:00**, integration **00:00 to 02:00**, feature freeze **03:00**.
