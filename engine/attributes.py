"""Attach the numbers a decision-maker needs to every polygon: area, magnitude, centroid, type,
reason, confidence, score and severity tier.

Areas come from pixel counts on a metric grid, so they are exact for the mask (a simplified
polygon outline would change them slightly).
"""
from __future__ import annotations

import numpy as np

from . import config
from .change_spectral import TYPE_NAMES, Change
from .ingest import Pair

REVIEW_STATUS = "pending"


def tier_of(score: float, tiers) -> str:
    for lower, name in tiers:
        if score >= lower:
            return name
    return tiers[-1][1]


def reason(kind: str, d_ndvi: float, d_ndbi: float, d_ndwi: float, d_swir: float) -> str:
    if kind == "built_up_gain":
        return f"built-up index rose ({d_ndbi:+.2f}) while vegetation index changed {d_ndvi:+.2f}"
    if kind == "vegetation_loss":
        return f"vegetation index fell ({d_ndvi:+.2f}) and SWIR rose ({d_swir:+.2f}), so ground was exposed"
    if kind == "water_gain":
        return f"water index rose ({d_ndwi:+.2f}): new open water"
    if kind == "water_loss":
        return f"water index fell ({d_ndwi:+.2f}): water body shrank or dried"
    return "change detected"


def build(gdf, labels: np.ndarray, change: Change, pair: Pair, params: config.Params | None = None,
          tiers=None):
    """Fill the GeoDataFrame in place order: sorted by score, ranked 1..n. Returns a new GeoDataFrame."""
    params = params or config.Params()
    tiers = tiers or config.tiers_for(pair.pixel_size_m)
    if len(gdf) == 0:
        return gdf.assign(id=[], area_m2=[], magnitude=[], confidence=[], change_type=[], reason=[],
                          score=[], tier=[], needs_review=[], review_status=[],
                          centroid_lat=[], centroid_lon=[])
    n = int(labels.max()) + 1
    flat = labels.ravel()
    counts = np.bincount(flat, minlength=n).astype(np.float64)
    safe = np.where(counts == 0, 1, counts)

    def mean_of(arr: np.ndarray) -> np.ndarray:
        return np.bincount(flat, weights=arr.ravel().astype(np.float64), minlength=n) / safe

    mag = mean_of(change.magnitude)
    d_ndvi, d_ndbi, d_ndwi, d_swir = (mean_of(x) for x in (change.d_ndvi, change.d_ndbi, change.d_ndwi, change.d_swir))
    type_counts = {code: np.bincount(flat[(change.type_map == code).ravel()], minlength=n) for code in TYPE_NAMES}
    codes = np.array(list(TYPE_NAMES))
    dominant = codes[np.argmax(np.stack([type_counts[c] for c in codes]), axis=0)]

    scene_mag = np.sort(change.magnitude[change.valid])
    out = gdf.copy()
    lab = out["label"].to_numpy()
    px_area = pair.pixel_size_m ** 2
    out["area_m2"] = (counts[lab] * px_area).round(1)
    out["magnitude"] = mag[lab].round(3)
    out["confidence"] = (np.searchsorted(scene_mag, mag[lab], side="right") / max(1, scene_mag.size)).round(3)
    out["change_type"] = [TYPE_NAMES[int(dominant[i])] for i in lab]
    out["reason"] = [reason(TYPE_NAMES[int(dominant[i])], d_ndvi[i], d_ndbi[i], d_ndwi[i], d_swir[i]) for i in lab]
    out["score"] = (out["area_m2"] * out["magnitude"]).round(1)
    out["tier"] = [tier_of(s, tiers) for s in out["score"]]
    low, high = params.review_band
    out["needs_review"] = (out["confidence"] >= low) & (out["confidence"] < high)
    out["review_status"] = REVIEW_STATUS
    cen = out.geometry.centroid.to_crs(4326)
    out["centroid_lon"], out["centroid_lat"] = cen.x.round(6), cen.y.round(6)
    out = out.sort_values("score", ascending=False).reset_index(drop=True)
    out["id"] = np.arange(1, len(out) + 1)
    return out.drop(columns=["label"])
