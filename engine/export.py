"""Write the GIS-ready outputs: GeoPackage, GeoJSON, field-pack CSV, KML, summary.json, audit.json."""
from __future__ import annotations

import hashlib
import json
import os
import platform
from dataclasses import asdict, is_dataclass
from datetime import UTC, datetime

import numpy as np

VERSION = "0.1.0"
RAW_LAYER_CAP = 2000   # the raw layer is noise by design; keep the largest blobs so the toggle stays fast


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _clean(obj):
    if is_dataclass(obj):
        obj = asdict(obj)
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    return obj


def maps_link(lat: float, lon: float) -> str:
    return f"https://www.google.com/maps/dir/?api=1&destination={lat:.6f},{lon:.6f}"


def write_all(gdf, raw_gdf, summary: dict, audit: dict, out_dir: str) -> dict[str, str]:
    """Write every output file and return {name: path}."""
    os.makedirs(out_dir, exist_ok=True)
    paths = {}

    p = os.path.join(out_dir, "changes.gpkg")
    if os.path.exists(p):
        os.remove(p)
    gdf.to_file(p, layer="changes", driver="GPKG")          # native metric CRS, for QGIS and ArcGIS
    paths["gpkg"] = p

    p = os.path.join(out_dir, "changes.geojson")
    gdf.to_crs(4326).to_file(p, driver="GeoJSON")           # WGS84, for the web map
    paths["geojson"] = p

    if raw_gdf is not None:
        p = os.path.join(out_dir, "raw.geojson")
        raw_gdf.to_crs(4326).to_file(p, driver="GeoJSON")
        paths["raw_geojson"] = p

    p = os.path.join(out_dir, "field_pack.csv")
    pack = gdf[["id", "tier", "change_type", "area_m2", "centroid_lat", "centroid_lon", "reason"]].copy()
    pack["maps_link"] = [maps_link(a, b) for a, b in zip(pack.centroid_lat, pack.centroid_lon)]
    pack.to_csv(p, index=False)
    paths["csv"] = p

    p = os.path.join(out_dir, "changes.kml")
    try:
        gdf[["id", "tier", "change_type", "area_m2", "reason", "geometry"]].to_crs(4326).to_file(p, driver="KML")
        paths["kml"] = p
    except Exception as exc:        # KML needs the GDAL KML driver; the other formats are enough without it
        summary.setdefault("warnings", []).append(f"KML export skipped: {exc}")

    for name, data in (("summary.json", summary), ("audit.json", audit)):
        p = os.path.join(out_dir, name)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(_clean(data), f, indent=1)
        paths[name.split(".")[0]] = p
    return paths


def build_audit(before: str, after: str, params, mode: str, preset: str, warnings: list[str], meta: dict) -> dict:
    import geopandas
    import rasterio
    return {
        "engine_version": VERSION, "mode": mode, "preset": preset,
        "created_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "inputs": {"before": {"file": os.path.basename(before), "sha256": sha256(before)},
                   "after": {"file": os.path.basename(after), "sha256": sha256(after)}},
        "scene_meta": meta, "parameters": params, "warnings": warnings,
        "software": {"python": platform.python_version(), "numpy": np.__version__,
                     "rasterio": rasterio.__version__, "geopandas": geopandas.__version__},
    }
