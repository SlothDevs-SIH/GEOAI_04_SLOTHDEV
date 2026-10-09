"""Synthetic Sentinel-2 before/after pairs with a known answer, for the tests.

Band order matches `engine.s2.write_stack`: blue, green, red, nir, swir1. Reflectances are typical
values: vegetation (high NIR, low red), built-up / bare ground (higher red and SWIR), open water
(low NIR and SWIR).
"""
import numpy as np
from rasterio.transform import from_origin
from scipy.ndimage import gaussian_filter

from engine import s2

H = W = 120
TRANSFORM = from_origin(500000, 2000000, 10, 10)    # 10 m pixels, UTM zone 43N (west India)
CRS = "EPSG:32643"

VEG = (0.04, 0.08, 0.05, 0.40, 0.20)
BUILT = (0.15, 0.17, 0.20, 0.25, 0.35)
WATER = (0.05, 0.06, 0.04, 0.02, 0.01)
SENESCENT = (0.05, 0.09, 0.10, 0.30, 0.21)      # leaf colour change: NDVI falls, SWIR barely moves

SQ_BUILT = (40, 60, 40, 60)       # rows r0:r1, cols c0:c1  (20 x 20 px = 40,000 m2)
SQ_WATER = (80, 100, 20, 40)
SQ_SEASONAL = (10, 25, 80, 100)
SQ_CLOUD = (100, 115, 60, 80)      # built-up change hidden under cloud in the after image
SQ_SMALL = (5, 9, 5, 9)            # 4 x 4 px = 1,600 m2


def fill(arr, box, values):
    r0, r1, c0, c1 = box
    for k, v in enumerate(values):
        arr[k, r0:r1, c0:c1] = v


def scene(seed=0, texture=True):
    """A vegetated scene with a smooth random texture (needed so co-registration can be measured)."""
    rng = np.random.default_rng(seed)
    base = np.zeros((5, H, W), np.float32)
    fill(base, (0, H, 0, W), VEG)
    if texture:
        tex = gaussian_filter(rng.normal(size=(H, W)), 3)
        tex = tex / tex.std() * 0.05
        base *= (1 + tex)[None]
    return base


def make_pair(changes=True, haze=0.015, noise=0.003, seed=1):
    """Returns (before, after, scl_before, scl_after). With changes=False only haze and noise differ."""
    rng = np.random.default_rng(seed)
    a = scene(seed=0)
    b = a.copy()
    if changes:
        fill(b, SQ_BUILT, BUILT)
        fill(b, SQ_WATER, WATER)
        fill(b, SQ_SEASONAL, SENESCENT)
        fill(b, SQ_CLOUD, BUILT)
        fill(b, SQ_SMALL, BUILT)
    b = b + haze                                    # atmosphere / lighting difference
    a = a + rng.normal(0, noise, a.shape).astype(np.float32)
    b = b + rng.normal(0, noise, b.shape).astype(np.float32)
    scl_a = np.full((H, W), 4, np.uint8)            # 4 = vegetation
    scl_b = np.full((H, W), 4, np.uint8)
    if changes:
        r0, r1, c0, c1 = SQ_CLOUD
        scl_b[r0:r1, c0:c1] = 9                      # 9 = high-probability cloud
    return np.clip(a, 0, 1.5), np.clip(b, 0, 1.5), scl_a, scl_b


def write_stack(path, refl, scl, transform=TRANSFORM, crs=CRS, **meta):
    s2.write_stack(str(path), refl, scl, transform, crs, meta or {"date": "2025-01-01"})
    return str(path)


def inside(mask, box):
    r0, r1, c0, c1 = box
    return mask[r0:r1, c0:c1]
