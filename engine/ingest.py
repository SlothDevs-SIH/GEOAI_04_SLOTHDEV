"""Stage 1 of the pipeline: read a before/after Sentinel-2 pair and make it comparable.

Input files are the 6-band stacks written by `engine.s2.write_stack`:
blue, green, red, nir, swir1 (reflectance x 10000, uint16) and the scene classification layer (SCL).

Steps: read -> put `after` on the `before` grid -> check the co-registration shift ->
normalise radiometry on pixels that did not change. Every problem becomes a warning the user sees;
nothing is silently fixed.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject
from skimage.registration import phase_cross_correlation

from .config import Params

BANDS = ("blue", "green", "red", "nir", "swir1")
GAIN_RANGE = (0.8, 1.25)     # reflectance gain between two dates is close to 1; anything else is a bad fit


@dataclass
class Pair:
    a: np.ndarray            # before reflectance, shape (5, H, W), float32, 0..1.5
    b: np.ndarray            # after reflectance, radiometrically matched to `a`, same shape and grid
    b_raw: np.ndarray        # after reflectance before matching (kept for the naive baseline)
    scl_a: np.ndarray        # scene classification, shape (H, W)
    scl_b: np.ndarray
    transform: rasterio.Affine
    crs: rasterio.crs.CRS
    pixel_size_m: float
    shift_px: tuple[float, float] = (0.0, 0.0)
    warnings: list[str] = field(default_factory=list)
    meta: dict = field(default_factory=dict)


class PairError(ValueError):
    """The two images cannot be compared (the message says why, in plain words)."""


def read_stack(path: str):
    """Read one 6-band stack. Returns (reflectance[5,H,W], scl[H,W], transform, crs, tags)."""
    with rasterio.open(path) as src:
        if src.count < 6:
            raise PairError(f"{path}: expected 6 bands (blue, green, red, nir, swir1, scl), found {src.count}")
        data = src.read()
        refl = data[:5].astype(np.float32) / 10000.0
        scl = data[5].astype(np.uint8)
        return refl, scl, src.transform, src.crs, src.tags()


def _pixel_size_m(transform, crs) -> float:
    size = abs(transform.a)
    if crs is not None and crs.is_geographic:
        raise PairError("the images are in a geographic CRS (degrees); reproject them to a metric UTM zone first")
    return float(size)


def _to_grid(arr: np.ndarray, src_transform, src_crs, dst_transform, dst_crs, shape, resampling) -> np.ndarray:
    out = np.zeros((arr.shape[0], *shape), dtype=arr.dtype) if arr.ndim == 3 else np.zeros(shape, dtype=arr.dtype)
    reproject(arr, out, src_transform=src_transform, src_crs=src_crs,
              dst_transform=dst_transform, dst_crs=dst_crs, resampling=resampling)
    return out


def estimate_shift(a: np.ndarray, b: np.ndarray, valid: np.ndarray) -> tuple[float, float]:
    """Sub-pixel (row, col) shift between the two images, from the NIR band (phase correlation)."""
    ref, mov = a[3].copy(), b[3].copy()
    fill = float(np.median(ref[valid])) if valid.any() else 0.0
    ref[~valid] = fill
    mov[~valid] = fill
    shift, _, _ = phase_cross_correlation(ref, mov, upsample_factor=10, normalization=None)
    return float(shift[0]), float(shift[1])


def normalise_radiometry(a: np.ndarray, b: np.ndarray, valid: np.ndarray, rounds: int = 3) -> np.ndarray:
    """Match `b` to `a` per band with a gain and offset fitted on pixels that look unchanged.

    Histogram matching would erase real change when a big part of the scene changed; fitting only
    the pixels that agree (robust, iterated) removes the lighting and atmosphere difference
    without touching genuine change.
    """
    out = b.copy()
    for k in range(a.shape[0]):
        x, y = b[k][valid], a[k][valid]
        if x.size < 100:
            continue
        keep = np.ones(x.size, bool)
        gain, offset = 1.0, float(np.median(y - x))
        for _ in range(rounds):
            if keep.sum() < 50:
                break
            if np.std(x[keep]) > 0.02:       # enough spread to fit a gain; on flat scenes it is unstable
                gain = float(np.clip(np.polyfit(x[keep], y[keep], 1)[0], GAIN_RANGE[0], GAIN_RANGE[1]))
            offset = float(np.median(y[keep] - gain * x[keep]))
            resid = y - (gain * x + offset)
            mad = np.median(np.abs(resid[keep] - np.median(resid[keep]))) * 1.4826 + 1e-6
            keep = np.abs(resid) < 2.5 * mad
        out[k] = np.clip(gain * b[k] + offset, 0, 1.5)
    return out


def read_pair(before_path: str, after_path: str, params: Params | None = None, normalise: bool = True) -> Pair:
    """Load two stacks, align `after` to `before`, check the shift, and normalise radiometry."""
    params = params or Params()
    a, scl_a, tr_a, crs_a, tags_a = read_stack(before_path)
    b, scl_b, tr_b, crs_b, tags_b = read_stack(after_path)
    warnings: list[str] = []
    size = _pixel_size_m(tr_a, crs_a)

    if crs_a != crs_b or tr_a != tr_b or a.shape != b.shape:
        if _pixel_size_m(tr_b, crs_b) > 4 * size or size > 4 * _pixel_size_m(tr_b, crs_b):
            raise PairError("the two images differ in resolution by more than 4x; use images of the same sensor")
        b = _to_grid(b, tr_b, crs_b, tr_a, crs_a, a.shape[1:], Resampling.bilinear)
        scl_b = _to_grid(scl_b, tr_b, crs_b, tr_a, crs_a, a.shape[1:], Resampling.nearest)
        warnings.append("the after image was resampled onto the before grid")

    valid = ~(np.isin(scl_a, [0, 1]) | np.isin(scl_b, [0, 1])) & (a.sum(0) > 0) & (b.sum(0) > 0)
    if valid.mean() < 0.2:
        raise PairError("less than 20% of the area has usable pixels in both images")

    shift = estimate_shift(a, b, valid)
    if max(abs(shift[0]), abs(shift[1])) > params.shift_warn_px:
        warnings.append(f"the images are misaligned by about ({shift[0]:+.1f}, {shift[1]:+.1f}) pixels (row, col); "
                        "edges may show as false change")

    b_raw = b
    if normalise:
        b = normalise_radiometry(a, b, valid)
    meta = {"before": tags_a, "after": tags_b}
    return Pair(a=a, b=b, b_raw=b_raw, scl_a=scl_a, scl_b=scl_b, transform=tr_a, crs=crs_a, pixel_size_m=size,
                shift_px=shift, warnings=warnings, meta=meta)
