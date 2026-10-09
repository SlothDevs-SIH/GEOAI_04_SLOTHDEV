"""Run the whole optical pipeline from the command line (the API calls the same `run` function).

    python -m engine.run before.tif after.tif --out out/ --preset encroachment

Inputs are the 6-band stacks written by `scripts/fetch_demo_scenes.py` (blue, green, red, nir,
swir1, scl). Output: changes.gpkg, changes.geojson, raw.geojson, field_pack.csv, changes.kml,
summary.json, audit.json.
"""
from __future__ import annotations

import argparse
import json
import time
from dataclasses import asdict

import geopandas as gpd
import numpy as np

from . import attributes, change_spectral, config, export, filters, ingest, vectorise

MODES = ("auto", "spectral")


def _raw_layer(mask: np.ndarray, pair: ingest.Pair) -> gpd.GeoDataFrame:
    """The unfiltered blobs, biggest first, capped so the web toggle stays instant."""
    gdf, labels = vectorise.vectorise(mask, pair.transform, pair.crs, pair.pixel_size_m, simplify_px=1.0)
    if len(gdf) == 0:
        return gdf
    counts = np.bincount(labels.ravel())
    gdf["area_m2"] = (counts[gdf["label"].to_numpy()] * pair.pixel_size_m ** 2).round(1)
    gdf = gdf.sort_values("area_m2", ascending=False).head(export.RAW_LAYER_CAP).reset_index(drop=True)
    return gdf.drop(columns=["label"])


def run(before: str, after: str, out_dir: str, preset: str = "general", mode: str = "auto", **overrides) -> dict:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}; deep (high-resolution) mode is not in this runner yet")
    t0 = time.time()
    params = config.params_for(preset, **overrides)
    pair = ingest.read_pair(before, after, params)
    if pair.pixel_size_m < 5:
        raise ingest.PairError(
            f"pixel size {pair.pixel_size_m:g} m is high-resolution imagery; "
            "the spectral engine is for 10 m Sentinel-2")

    change = change_spectral.detect(pair, params)
    naive, raw_blobs = change_spectral.naive_mask(pair)
    mask, drops = filters.apply(change, pair, params)

    gdf, labels = vectorise.vectorise(mask, pair.transform, pair.crs, pair.pixel_size_m)
    gdf = attributes.build(gdf, labels, change, pair, params)
    raw_gdf = _raw_layer(naive, pair)

    area_km2 = float(change.valid.sum() * pair.pixel_size_m ** 2 / 1e6)
    runtime = time.time() - t0
    summary = {
        "raw_detections": raw_blobs, "after_filter": int(len(gdf)),
        "dropped_px": drops,
        "total_area_m2": float(gdf["area_m2"].sum()) if len(gdf) else 0.0,
        "by_tier": {t: int((gdf["tier"] == t).sum()) for t in reversed(config.TIER_ORDER)} if len(gdf) else {},
        "by_type": gdf["change_type"].value_counts().to_dict() if len(gdf) else {},
        "mode": "spectral", "preset": preset, "pixel_size_m": pair.pixel_size_m,
        "magnitude_gate": round(change.gate, 4),
        "shift_px": [round(v, 2) for v in pair.shift_px],
        "runtime_s": round(runtime, 2), "area_km2": round(area_km2, 3),
        "s_per_km2": round(runtime / area_km2, 2) if area_km2 else None,
        "warnings": list(pair.warnings),
    }
    audit = export.build_audit(before, after, asdict(params), "spectral", preset, summary["warnings"], pair.meta)
    paths = export.write_all(gdf, raw_gdf, summary, audit, out_dir)
    summary["files"] = paths
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="GEOAI 04: optical change detection on a Sentinel-2 before/after pair")
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--out", default="out")
    ap.add_argument("--preset", default="general", choices=sorted(config.PRESETS))
    ap.add_argument("--mode", default="auto", choices=MODES)
    ap.add_argument("--min-area-m2", type=float, default=None)
    a = ap.parse_args(argv)
    overrides = {"min_area_m2": a.min_area_m2} if a.min_area_m2 is not None else {}
    try:
        s = run(a.before, a.after, a.out, a.preset, a.mode, **overrides)
    except (ingest.PairError, ValueError) as e:
        print(f"error: {e}")
        return 2
    print(json.dumps({k: v for k, v in s.items() if k != "files"}, indent=1))
    print("files:", ", ".join(sorted(s["files"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
