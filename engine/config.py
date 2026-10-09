"""All tunable numbers in one place. Nothing else in the engine hardcodes a threshold."""
from dataclasses import dataclass, field

# Severity: score = area_m2 * magnitude, first matching lower bound wins.
TIERS = [(1000.0, "critical"), (300.0, "high"), (120.0, "medium"), (0.0, "low")]

# Sentinel-2 (10 m): score = area_m2 * magnitude. First matching lower bound wins.
# Tiers must follow pixel size: one 10 m pixel is 100 m2, so the 0.5 m VHR tiers above never reach "low".
TIERS_S2 = [(100000.0, "critical"), (20000.0, "high"), (5000.0, "medium"), (0.0, "low")]
TIER_ORDER = ("low", "medium", "high", "critical")


def tiers_for(pixel_size_m: float):
    """Tier table for the image resolution: coarse (>= 5 m) imagery uses TIERS_S2, finer uses TIERS."""
    return list(TIERS_S2 if pixel_size_m >= 5.0 else TIERS)


# Sentinel-2 Scene Classification Layer values treated as invalid.
# 0 no data, 1 saturated/defective, 3 cloud shadow, 8 cloud medium, 9 cloud high, 10 cirrus.
SCL_INVALID = (0, 1, 3, 8, 9, 10)


@dataclass
class Params:
    mode: str = "auto"               # auto | spectral | deep
    min_area_m2: float = 20.0
    morph_kernel_px: int = 5         # deep mode; spectral uses 3 (10 m pixels)
    prob_threshold: float = 0.5      # deep mode
    # spectral rules (reflectance-index differences)
    d_ndbi_built: float = 0.10       # NDBI rise for built-up gain
    after_ndvi_max_built: float = 0.25
    d_ndvi_veg_loss: float = -0.20
    before_ndvi_dense: float = 0.45  # vegetation loss only counts on dense vegetation
    ndwi_water: float = 0.0          # NDWI above this is water
    d_ndwi_water: float = 0.20
    d_swir_veg_support: float = 0.05  # vegetation loss needs a SWIR rise (exposed soil); NDVI-only drops are seasonal
    mag_z: float = 3.0               # magnitude gate: median + mag_z * robust sigma of the scene
    cloud_dilate_px: int = 2         # grow the SCL cloud / shadow mask to cover soft edges
    shift_warn_px: float = 1.0       # warn when the estimated co-registration shift exceeds this
    keep_types: tuple = ("built_up_gain", "water_gain", "water_loss", "vegetation_loss")
    review_band: tuple = (0.5, 0.7)  # confidence in this band -> needs_review
    tiers: list = field(default_factory=lambda: list(TIERS))


PRESETS = {
    "encroachment": dict(keep_types=("built_up_gain", "water_loss"), min_area_m2=300.0),
    "flood": dict(keep_types=("water_gain",), min_area_m2=500.0),
    "deforestation": dict(keep_types=("vegetation_loss",), min_area_m2=500.0),
    "general": dict(),
}


def params_for(preset: str = "general", **overrides) -> Params:
    p = Params(**PRESETS.get(preset, {}))
    for k, v in overrides.items():
        setattr(p, k, v)
    return p
