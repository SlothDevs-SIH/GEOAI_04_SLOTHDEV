# Package: `ayush_backend` (Models, evaluation and radar flood mode)

**Owner:** Ayush · **Branch to create:** `ayush_backend` (from the Stage 1 commit) · **Size:** about 26 hours of work, shared across the 6 tasks below
**Read first:** [`CONTRACTS.md`](CONTRACTS.md) (the six seams) · **Partner package:** [`soham_backend.md`](soham_backend.md)
**Also read:** [`../M8_RADAR_FLOOD_DATA.md`](../M8_RADAR_FLOOD_DATA.md) (your own data decision) and [`../PRIOR_ART_TECH_STACKS.md`](../PRIOR_ART_TECH_STACKS.md)

---

## 1. What this package is

Everything that **learns or is measured**: the trained change model, the held-out evaluation with
confidence intervals, the high-resolution model, and the radar flood mode with its test on 2026 events.

**You never need the API, the PDF, the impact stage or the deployment to build or test any of this.**
Develop against `tests/synth_s2.py` (read-only), the public datasets and your own scripts. Your detectors
plug in through **Seam 1** and your radar runner through **Seam 2**.

---

## 2. What you own

| Area | Files |
|---|---|
| Data and training | `ml/oscd_data.py`, `ml/train_siamunet.py`, `ml/export_onnx.py`, a Kaggle notebook |
| Evaluation | `eval/metrics.py`, `eval/oscd_baselines.py`, `eval/build_results.py` → `eval/results.json`, `eval/results/` |
| Detectors | `engine/change_learned.py`, `engine/change_deep.py`, `engine/config_ml.py` |
| Radar | `engine/radar.py` (already built), `engine/radar_run.py`, `engine/s1.py`, `ml/m8_calibrate.py`, `eval/m8_opera.py` |
| Dependencies and files | `requirements-ml.txt`, `models/`, `engine/weights/` |

**You do not touch:** `engine/config.py`, `engine/export.py`, `engine/run.py`, `api/`, `scripts/`, `Dockerfile`, `.github/`, `requirements.txt`.

---

## 3. Tasks

### A1. OSCD data and the metric library (about 4 h) → do this first
| Piece | Detail |
|---|---|
| Download | OSCD (Kaggle: `soumikrakshit/onera-satellite-change-detection-dataset`). Official split: **14 train / 10 test cities** |
| `ml/oscd_data.py` | Read the 13-band pairs, pick the 5 bands the engine uses (blue, green, red, nir, swir1 = B02, B03, B04, B08, B11), normalise per band, make **128 px patches** with stride, random flips and 90° rotations. **Hold out 3 train cities as validation** |
| `eval/metrics.py` | Precision, recall, F1, IoU on the change class; **bootstrap 95% confidence intervals** over test tiles with a fixed seed; expected calibration error |
| `eval/oscd_baselines.py` | Run the **naive** (raw difference + Otsu) and **spectral** (`engine.change_spectral`) methods on the 10 test cities → baseline numbers with intervals |
| Tests | Loader shapes and normalisation; validation cities never appear in train; metrics on hand-made arrays (known answers) |
| Done when | `eval/oscd_baselines.json` exists with naive and spectral results |

### A2. Train the Siamese U-Net and decide (about 6 h)
| Step | Detail |
|---|---|
| Model | Lightweight **FC-Siam-diff style U-Net**, about 1 to 2 million parameters, input = the 5 bands from both dates |
| Training | Weighted BCE + Dice loss, AdamW, cosine schedule, early stopping on the **validation cities**; free Kaggle or Colab GPU; fixed seed; record hardware and time |
| Threshold | Choose the probability cut-off on **validation only** |
| **Decision gate** | Run the **test cities once**. If learned beats spectral on test F1, `default_method = "learned"`; otherwise **ship spectral as the default and report both honestly** |
| Output | `models/siamunet_oscd.pt` (release asset, not in git); learned results added to `eval/results.json` |
| Tests | A tiny forward pass on a fixture batch; the saved weights load; output is in [0, 1] |
| Done when | Held-out learned numbers with intervals, and the decision written in `eval/results.json` |

> Expect modest numbers: OSCD is small and hard (published frozen-backbone baselines are roughly F1 41 to 53). Report what you measure.

### A3. Learned detector, ONNX and the high-resolution model (about 6 h)
| Piece | Detail |
|---|---|
| `engine/change_learned.py` | `detect(pair, params) -> Change` (**Seam 1**). Tiled inference with overlap and averaged stitching; weights loaded lazily from `models/`; if missing, import succeeds and `detect` raises a clear `FileNotFoundError` |
| Filling `Change` | Call `change_spectral.detect` for types and index deltas, then replace `candidates` and `magnitude` with the model output |
| `ml/export_onnx.py` | Export to `models/siamunet_oscd.onnx` and a **parity test**: ONNX output matches PyTorch within tolerance on fixture patches (this is what makes the optional in-browser mode possible) |
| `engine/change_deep.py` | Port the BIT loader and tiled inference from `prototype/pipeline.py` (torchvision shim and `safe_globals` loader). For 0.5 m RGB only. Reject other resolutions with a clear message |
| Optional | LEVIR-CD full-test evaluation (`eval/levir_eval.py`). If skipped, the published value is labelled "published, not reproduced" |
| Tests | Learned detector on a synthetic pair returns a valid `Change`; ONNX parity; BIT loads and a sample tile's F1 is within tolerance of the prototype (marked `slow`) |
| Done when | `engine.change_learned.detect` works on a synthetic pair and on a real Sentinel-2 pair |

### A4. Radar: before/after change mode and the test plan (about 7 h)
Data decisions are already made in `M8_RADAR_FLOOD_DATA.md`: calibrate on Planetary Computer, test on NASA OPERA, labels from Sen1Floods11.

| Step | Detail |
|---|---|
| Live checks | **V-M8-1 to V-M8-5** from your doc. V-M8-1 and V-M8-2 first (they need only a laptop and a free Earthdata login); they decide whether the rest is worth doing |
| `engine/s1.py` | Data access: Planetary Computer `sentinel-1-rtc` (`pystac-client` + `planetary-computer`, anonymous token) and OPERA RTC-S1 (`asf_search`, credentials from `.env`). Windowed reads of VV and VH |
| `engine/radar.py` | Add the **before/after** mode: log-ratio (post minus pre, dB) with a pre-event reference from the median of 2 to 3 dry-season scenes of the same orbit; keep the single-date mode as the fallback |
| `ml/m8_calibrate.py` | Fit the event-level parameters on Planetary Computer scenes + Sen1Floods11 labels; **freeze** them in a versioned `engine/params_m8.json`; never tune on a test event |
| `engine/radar_run.py` | `run(before, after, out_dir, preset="flood", **overrides) -> dict` (**Seam 2**). Uses `engine.export.write_all`; polygon properties follow **Seam 4**; summary follows **Seam 5** |
| `eval/m8_opera.py` | Run the frozen parameters on 2 to 3 **OPERA 2026 events**: IoU, precision and recall against GFM and against 200 to 500 hand-checked points; **false alarms per km² on a dry-season pair**; runtime. Output `eval/results/m8_opera_2026_<event>.json` |
| Honesty | Present the output as an **open-water flood extent estimate**. Radar misses flooded vegetation and streets. Quote only numbers that exist in `eval/results/` |
| Tests | Synthetic dB pair with a known dark square gives a polygon there; permanent water and high ground are masked; polygons have all Seam 4 properties; a network test marked `integration` for the data access |
| Done when | `engine.radar_run.run` produces the standard output files on a real scene, and at least one OPERA 2026 test result is saved. **If V-M8-1 or V-M8-2 fail, stop and tell Soham so M8 is dropped cleanly** |

### A5. Results file and handover (about 2 h)
| Piece | Detail |
|---|---|
| `eval/build_results.py` | One command that collects the OSCD results, the speed numbers (seconds per km²) and a pointer to the M8 files into `eval/results.json` using the **Seam 3** schema; records seed and commit |
| Reproduce | A clean-checkout run reproduces the numbers |
| Notes | A short "limits" paragraph (what the numbers do and do not show) at the end of `eval/README.md` |

### A6. Hand-over checklist (about 1 h)
- [ ] `requirements-ml.txt` lists everything the ML side needs (torch, onnx, scikit-learn, asf_search, pystac-client, planetary-computer).
- [ ] `engine/radar.py`, `change_learned.py`, `change_deep.py` import without errors even when weights are missing.
- [ ] Weights uploaded as release assets with a note of the download command.
- [ ] A "what is in this branch" note at the top of this file.

---

## 4. Order and checkpoints

| When | Milestone |
|---|---|
| 18:00 | A1 done (OSCD loader, metrics, baselines); V-M8-1 and V-M8-2 checked; training started on GPU |
| 21:00 | **ML decision gate** (A2): choose the model on validation, test cities once |
| 22:00 | A3 learned detector + ONNX parity working |
| 00:00 | **Merge-ready:** A4, A5, A6 done; tests and lint green |

**Interim rule:** commit small and often; keep `ayush_backend` always green (`pytest` and `ruff`).

---

## 5. Definition of done

- [ ] `eval/results.json` has held-out OSCD numbers with 95% confidence intervals for naive, spectral and learned, and the default is decided on validation only.
- [ ] `engine.change_learned.detect` and `engine.change_deep.detect` follow Seam 1 and fail soft.
- [ ] ONNX export passes the parity test.
- [ ] `engine.radar_run.run` follows Seams 2, 4 and 5, with the before/after mode, or M8 is dropped by decision.
- [ ] At least one OPERA 2026 result is saved, or the reason it could not be done is written down.
- [ ] `ruff` and `pytest` are green; no edits to the partner's files.
