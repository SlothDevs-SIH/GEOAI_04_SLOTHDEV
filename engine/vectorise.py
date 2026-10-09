"""Mask to polygons with Rasterio. Each connected blob becomes one polygon with a stable label id."""
from __future__ import annotations

import geopandas as gpd
import numpy as np
from rasterio.features import shapes
from scipy.ndimage import label
from shapely.geometry import shape


def vectorise(mask: np.ndarray, transform, crs, pixel_size_m: float, simplify_px: float = 1.0):
    """Returns (GeoDataFrame with `label`, label raster).

    `label` is the blob id in the returned raster, so per-polygon statistics can be computed by
    pixel counting (exact) instead of by re-rasterising the simplified polygons.
    """
    labels, n = label(mask, structure=np.ones((3, 3)))
    if n == 0:
        return gpd.GeoDataFrame({"label": []}, geometry=[], crs=crs), labels
    rows = []
    for geom, value in shapes(labels.astype(np.int32), mask=labels > 0, transform=transform, connectivity=8):
        poly = shape(geom)
        if simplify_px > 0:
            poly = poly.simplify(simplify_px * pixel_size_m, preserve_topology=True)
        rows.append({"label": int(value), "geometry": poly})
    return gpd.GeoDataFrame(rows, crs=crs), labels
