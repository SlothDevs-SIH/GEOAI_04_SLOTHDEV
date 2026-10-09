"""False-alarm suppression: the part of the pipeline the problem statement cares about most.

Each rule removes candidate pixels and the count is recorded, so the summary can say exactly how
many alarms each rule removed (this feeds the ablation table):

  cloud_shadow  pixels flagged cloud, shadow or cirrus by the Sentinel-2 scene classification (SCL)
                in either image, grown by `cloud_dilate_px` to cover soft edges
  seasonal      vegetation "loss" with no SWIR rise: a leaf-colour change, not exposed ground
  morphology    opening then closing removes specks and joins broken edges
  min_area      blobs smaller than the minimum mapping unit
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import binary_closing, binary_dilation, binary_opening, label

from .change_spectral import VEG_LOSS, Change
from .config import SCL_INVALID, Params
from .ingest import Pair


def cloud_mask(pair: Pair, dilate_px: int) -> np.ndarray:
    bad = np.isin(pair.scl_a, SCL_INVALID) | np.isin(pair.scl_b, SCL_INVALID)
    if dilate_px > 0 and bad.any():
        bad = binary_dilation(bad, structure=np.ones((3, 3)), iterations=dilate_px)
    return bad


def remove_small(mask: np.ndarray, min_pixels: int) -> np.ndarray:
    lab, n = label(mask, structure=np.ones((3, 3)))
    if n == 0:
        return mask
    sizes = np.bincount(lab.ravel())
    keep = sizes >= max(1, min_pixels)
    keep[0] = False
    return keep[lab]


def apply(change: Change, pair: Pair, params: Params | None = None):
    """Run the filters in order. Returns (clean mask, drops) where drops are pixel counts per rule."""
    params = params or Params()
    drops: dict[str, int] = {}
    mask = change.candidates.copy()

    cloudy = cloud_mask(pair, params.cloud_dilate_px)
    drops["cloud_shadow"] = int((mask & cloudy).sum())
    mask &= ~cloudy

    seasonal = mask & (change.type_map == VEG_LOSS) & ~change.swir_support
    drops["seasonal"] = int(seasonal.sum())
    mask &= ~seasonal

    k = 3 if pair.pixel_size_m >= 5 else params.morph_kernel_px
    struct = np.ones((k, k), bool)
    cleaned = binary_closing(binary_opening(mask, structure=struct), structure=struct)
    cleaned &= change.valid
    drops["morphology"] = int(mask.sum() - (mask & cleaned).sum())
    mask = cleaned

    px_area = pair.pixel_size_m ** 2
    min_px = int(np.ceil(params.min_area_m2 / px_area))
    kept = remove_small(mask, min_px)
    drops["min_area"] = int(mask.sum() - kept.sum())
    return kept, drops
