"""Spectral change engine for Sentinel-2 (10 m): index differences, rules, change magnitude.

Indices (all from reflectance 0..1):
  NDVI = (nir - red) / (nir + red)        green vegetation
  NDBI = (swir1 - nir) / (swir1 + nir)    built-up and bare ground
  NDWI = (green - nir) / (green + nir)    open water

A pixel is a change *candidate* when a rule fires (built-up gain, vegetation loss, water gain or
loss). Rules are thresholds on the index differences, set in `config.Params`. Every candidate also
carries a continuous change magnitude (length of the change vector in index space, 0..1), used
for ranking and for the confidence value. The false-alarm filters (`engine.filters`) then decide
which candidates are real.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.ndimage import label
from skimage.filters import threshold_otsu

from .config import Params
from .ingest import Pair

EPS = 1e-6
NONE, BUILT_UP_GAIN, VEG_LOSS, WATER_GAIN, WATER_LOSS = 0, 1, 2, 3, 4
TYPE_NAMES = {BUILT_UP_GAIN: "built_up_gain", VEG_LOSS: "vegetation_loss",
              WATER_GAIN: "water_gain", WATER_LOSS: "water_loss"}
NAME_TO_CODE = {v: k for k, v in TYPE_NAMES.items()}
MIN_MAGNITUDE = 0.10      # absolute floor for the magnitude gate (index units)


@dataclass
class Change:
    magnitude: np.ndarray      # 0..1, float32
    type_map: np.ndarray       # uint8 codes above, 0 = no rule fired
    candidates: np.ndarray     # bool: rule fired AND magnitude gate passed AND type is wanted
    swir_support: np.ndarray   # bool: SWIR rose enough to confirm exposed ground
    d_ndvi: np.ndarray
    d_ndbi: np.ndarray
    d_ndwi: np.ndarray
    d_swir: np.ndarray
    valid: np.ndarray          # bool: usable in both images
    gate: float                # magnitude threshold that was applied


def index(refl: np.ndarray, kind: str) -> np.ndarray:
    blue, green, red, nir, swir = refl
    if kind == "ndvi":
        return (nir - red) / (nir + red + EPS)
    if kind == "ndbi":
        return (swir - nir) / (swir + nir + EPS)
    if kind == "ndwi":
        return (green - nir) / (green + nir + EPS)
    raise ValueError(kind)


def valid_mask(pair: Pair) -> np.ndarray:
    """Pixels with data in both images (clouds are handled later, so that the filter can count them)."""
    return ~(np.isin(pair.scl_a, [0, 1]) | np.isin(pair.scl_b, [0, 1])) & (pair.a.sum(0) > 0) & (pair.b.sum(0) > 0)


def robust_gate(mag: np.ndarray, valid: np.ndarray, z: float) -> float:
    """Scene-adaptive magnitude threshold: median + z robust sigmas, never below MIN_MAGNITUDE."""
    v = mag[valid]
    if v.size == 0:
        return MIN_MAGNITUDE
    med = float(np.median(v))
    sigma = 1.4826 * float(np.median(np.abs(v - med)))
    return max(MIN_MAGNITUDE, med + z * sigma)


def detect(pair: Pair, params: Params | None = None) -> Change:
    params = params or Params()
    ndvi_a, ndvi_b = index(pair.a, "ndvi"), index(pair.b, "ndvi")
    ndbi_a, ndbi_b = index(pair.a, "ndbi"), index(pair.b, "ndbi")
    ndwi_a, ndwi_b = index(pair.a, "ndwi"), index(pair.b, "ndwi")
    d_ndvi, d_ndbi, d_ndwi = ndvi_b - ndvi_a, ndbi_b - ndbi_a, ndwi_b - ndwi_a
    d_swir = pair.b[4] - pair.a[4]
    valid = valid_mask(pair)

    mag = np.clip(np.sqrt(d_ndvi ** 2 + d_ndbi ** 2 + d_ndwi ** 2), 0, 1).astype(np.float32)
    gate = robust_gate(mag, valid, params.mag_z)

    types = np.zeros(mag.shape, np.uint8)
    water_gain = (ndwi_b > params.ndwi_water) & (d_ndwi >= params.d_ndwi_water)
    water_loss = (ndwi_a > params.ndwi_water) & (d_ndwi <= -params.d_ndwi_water)
    built = (d_ndbi >= params.d_ndbi_built) & (ndvi_b <= params.after_ndvi_max_built) & ~water_gain
    veg = (d_ndvi <= params.d_ndvi_veg_loss) & (ndvi_a >= params.before_ndvi_dense) & ~water_gain & ~built
    # later assignments win, so order from weakest to strongest evidence
    types[veg] = VEG_LOSS
    types[built] = BUILT_UP_GAIN
    types[water_loss] = WATER_LOSS
    types[water_gain] = WATER_GAIN

    wanted = np.isin(types, [NAME_TO_CODE[t] for t in params.keep_types])
    candidates = valid & wanted & (mag >= gate)
    return Change(magnitude=mag, type_map=types, candidates=candidates,
                  swir_support=d_swir >= params.d_swir_veg_support,
                  d_ndvi=d_ndvi, d_ndbi=d_ndbi, d_ndwi=d_ndwi, d_swir=d_swir, valid=valid, gate=gate)


def naive_mask(pair: Pair) -> tuple[np.ndarray, int]:
    """The baseline a careless tool would use: raw difference of all bands + Otsu, no filters.

    Returns (mask, number of connected blobs). This is the "raw detections" count in the summary,
    so the raw to filtered comparison is measured, not assumed.
    """
    valid = valid_mask(pair)
    diff = np.linalg.norm(pair.a - pair.b_raw, axis=0)
    if not valid.any() or float(diff[valid].std()) < 1e-6:
        return np.zeros(diff.shape, bool), 0
    mask = valid & (diff > threshold_otsu(diff[valid]))
    _, n = label(mask, structure=np.ones((3, 3)))
    return mask, int(n)
