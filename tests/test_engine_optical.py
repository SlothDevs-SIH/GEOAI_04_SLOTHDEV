"""Tests for the optical pipeline: ingest, spectral detection, filters, vectorise, attributes,
export and the end-to-end runner. Every test uses synthetic scenes with a known answer."""
import json
import os
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import rasterio
from rasterio.transform import from_origin

sys.path.insert(0, os.path.dirname(__file__))
import synth_s2 as syn  # noqa: E402

from engine import attributes, change_spectral, config, export, filters, ingest, run, vectorise  # noqa: E402


@pytest.fixture()
def files(tmp_path):
    a, b, sa, sb = syn.make_pair()
    return syn.write_stack(tmp_path / "before.tif", a, sa), syn.write_stack(tmp_path / "after.tif", b, sb)


@pytest.fixture()
def pair(files):
    return ingest.read_pair(*files)


# ---------------------------------------------------------------- ingest
def test_identical_grids_pass_untouched(pair):
    assert pair.a.shape == pair.b.shape == (5, syn.H, syn.W)
    assert pair.warnings == []
    assert pair.pixel_size_m == 10.0


def test_two_pixel_shift_is_detected(tmp_path):
    a, b, sa, sb = syn.make_pair(changes=False)
    b, sb = np.roll(b, 2, axis=2), np.roll(sb, 2, axis=1)
    p = ingest.read_pair(syn.write_stack(tmp_path / "a.tif", a, sa), syn.write_stack(tmp_path / "b.tif", b, sb))
    assert max(abs(p.shift_px[0]), abs(p.shift_px[1])) > 1.0
    assert any("misaligned" in w for w in p.warnings)


def test_different_grid_is_resampled_with_a_warning(tmp_path):
    a, b, sa, sb = syn.make_pair(changes=False)
    moved = from_origin(500050, 2000000, 10, 10)          # 5 pixels east
    p = ingest.read_pair(syn.write_stack(tmp_path / "a.tif", a, sa),
                         syn.write_stack(tmp_path / "b.tif", b, sb, transform=moved))
    assert any("resampled" in w for w in p.warnings)


def test_geographic_crs_is_rejected(tmp_path):
    a, b, sa, sb = syn.make_pair(changes=False)
    tr = from_origin(75.0, 18.0, 0.0001, 0.0001)
    pa = syn.write_stack(tmp_path / "a.tif", a, sa, transform=tr, crs="EPSG:4326")
    pb = syn.write_stack(tmp_path / "b.tif", b, sb, transform=tr, crs="EPSG:4326")
    with pytest.raises(ingest.PairError, match="geographic"):
        ingest.read_pair(pa, pb)


def test_wrong_band_count_is_rejected(tmp_path):
    p = tmp_path / "three.tif"
    with rasterio.open(p, "w", driver="GTiff", height=10, width=10, count=3, dtype="uint16",
                       crs=syn.CRS, transform=syn.TRANSFORM) as d:
        d.write(np.ones((3, 10, 10), np.uint16))
    with pytest.raises(ingest.PairError, match="6 bands"):
        ingest.read_stack(str(p))


def test_haze_offset_is_removed_without_touching_real_change(pair):
    """The after image has +0.015 haze everywhere; after normalisation unchanged ground matches again."""
    still = np.ones((syn.H, syn.W), bool)
    for box in (syn.SQ_BUILT, syn.SQ_WATER, syn.SQ_SEASONAL, syn.SQ_CLOUD, syn.SQ_SMALL):
        r0, r1, c0, c1 = box
        still[r0 - 2:r1 + 2, c0 - 2:c1 + 2] = False
    assert abs(float((pair.b_raw[3] - pair.a[3])[still].mean())) > 0.01     # haze is really there
    assert abs(float((pair.b[3] - pair.a[3])[still].mean())) < 0.004        # and is gone after matching
    r0, r1, c0, c1 = syn.SQ_BUILT
    assert float(pair.a[3, r0:r1, c0:c1].mean() - pair.b[3, r0:r1, c0:c1].mean()) > 0.1   # real change kept


# ---------------------------------------------------------------- spectral
def test_built_up_and_water_squares_are_found(pair):
    ch = change_spectral.detect(pair)
    assert syn.inside(ch.candidates, syn.SQ_BUILT).mean() > 0.9
    assert (syn.inside(ch.type_map, syn.SQ_BUILT) == change_spectral.BUILT_UP_GAIN).mean() > 0.9
    assert syn.inside(ch.candidates, syn.SQ_WATER).mean() > 0.9
    assert (syn.inside(ch.type_map, syn.SQ_WATER) == change_spectral.WATER_GAIN).mean() > 0.9


def test_stable_ground_is_not_flagged(pair):
    ch = change_spectral.detect(pair)
    stable = np.ones_like(ch.candidates)
    for box in (syn.SQ_BUILT, syn.SQ_WATER, syn.SQ_SEASONAL, syn.SQ_CLOUD, syn.SQ_SMALL):
        r0, r1, c0, c1 = box
        stable[r0 - 2:r1 + 2, c0 - 2:c1 + 2] = False
    assert ch.candidates[stable].mean() < 0.005


def test_naive_baseline_raises_many_alerts_on_a_no_change_pair(tmp_path):
    a, b, sa, sb = syn.make_pair(changes=False, haze=0.03)
    p = ingest.read_pair(syn.write_stack(tmp_path / "a.tif", a, sa), syn.write_stack(tmp_path / "b.tif", b, sb))
    _, blobs = change_spectral.naive_mask(p)
    assert blobs > 20


# ---------------------------------------------------------------- filters
def test_cloud_seasonal_and_small_blobs_are_removed_and_counted(pair):
    ch = change_spectral.detect(pair)
    params = config.Params(min_area_m2=2500.0)               # 25 px
    mask, drops = filters.apply(ch, pair, params)
    assert syn.inside(mask, syn.SQ_BUILT).mean() > 0.9        # real change survives
    assert syn.inside(mask, syn.SQ_WATER).mean() > 0.9
    assert syn.inside(mask, syn.SQ_CLOUD).sum() == 0          # hidden under cloud
    assert syn.inside(mask, syn.SQ_SEASONAL).sum() == 0       # leaf colour change only
    assert syn.inside(mask, syn.SQ_SMALL).sum() == 0          # below the minimum mapping unit
    assert drops["cloud_shadow"] > 0 and drops["seasonal"] > 0 and drops["min_area"] > 0


def test_deforestation_with_swir_rise_is_kept(tmp_path):
    a, b, sa, sb = syn.make_pair(changes=False, haze=0.0)
    syn.fill(b, syn.SQ_SEASONAL, (0.06, 0.10, 0.12, 0.28, 0.32))     # NDVI falls AND SWIR rises
    p = ingest.read_pair(syn.write_stack(tmp_path / "a.tif", a, sa), syn.write_stack(tmp_path / "b.tif", b, sb))
    ch = change_spectral.detect(p)
    mask, drops = filters.apply(ch, p, config.Params())
    assert syn.inside(mask, syn.SQ_SEASONAL).mean() > 0.9
    assert drops["seasonal"] == 0


# ---------------------------------------------------------------- vectorise and attributes
def test_square_mask_gives_one_polygon_with_the_right_area():
    mask = np.zeros((syn.H, syn.W), bool)
    r0, r1, c0, c1 = syn.SQ_BUILT
    mask[r0:r1, c0:c1] = True
    gdf, labels = vectorise.vectorise(mask, syn.TRANSFORM, syn.CRS, 10.0)
    assert len(gdf) == 1 and labels.max() == 1
    assert abs(gdf.geometry.iloc[0].area - 40000.0) < 100.0     # within one pixel row of 10 m


def test_tier_boundaries():
    tiers = config.tiers_for(10.0)
    assert attributes.tier_of(150000, tiers) == "critical"
    assert attributes.tier_of(100000, tiers) == "critical"
    assert attributes.tier_of(99999, tiers) == "high"
    assert attributes.tier_of(5000, tiers) == "medium"
    assert attributes.tier_of(100, tiers) == "low"
    assert config.tiers_for(0.5)[-1][1] == "low" and config.tiers_for(0.5) != tiers


def test_attributes_are_complete_and_consistent(pair):
    params = config.Params(min_area_m2=2500.0)
    ch = change_spectral.detect(pair, params)
    mask, _ = filters.apply(ch, pair, params)
    gdf, labels = vectorise.vectorise(mask, pair.transform, pair.crs, pair.pixel_size_m)
    out = attributes.build(gdf, labels, ch, pair, params)
    assert len(out) == 2
    need = {"id", "area_m2", "magnitude", "confidence", "change_type", "reason", "score", "tier",
            "needs_review", "review_status", "centroid_lat", "centroid_lon"}
    assert need <= set(out.columns)
    assert list(out["id"]) == [1, 2] and out["score"].is_monotonic_decreasing
    assert set(out["change_type"]) == {"built_up_gain", "water_gain"}
    assert (abs(out["area_m2"] - 40000.0) < 600).all()
    assert out["centroid_lat"].between(17, 19).all() and out["centroid_lon"].between(74.9, 75.1).all()
    built = out[out["change_type"] == "built_up_gain"].iloc[0]
    assert "built-up index rose" in built["reason"]


# ---------------------------------------------------------------- end to end
def test_run_end_to_end_writes_every_output(files, tmp_path):
    s = run.run(*files, str(tmp_path / "out"), preset="general", min_area_m2=2500.0)
    assert s["after_filter"] == 2 and s["raw_detections"] >= s["after_filter"]
    assert s["dropped_px"]["cloud_shadow"] > 0 and s["dropped_px"]["seasonal"] > 0
    assert set(s["by_type"]) == {"built_up_gain", "water_gain"}
    for name in ("gpkg", "geojson", "raw_geojson", "csv", "summary", "audit"):
        assert os.path.exists(s["files"][name]), name
    g = gpd.read_file(s["files"]["gpkg"], layer="changes")
    assert len(g) == 2 and g.crs.to_epsg() == 32643
    gj = gpd.read_file(s["files"]["geojson"])
    assert gj.crs.to_epsg() == 4326
    pack = pd.read_csv(s["files"]["csv"])
    assert pack["maps_link"].str.startswith("https://www.google.com/maps").all()
    audit = json.load(open(s["files"]["audit"]))
    assert len(audit["inputs"]["before"]["sha256"]) == 64 and audit["parameters"]["min_area_m2"] == 2500.0


def test_no_change_pair_gives_zero_polygons_while_naive_raises_alerts(tmp_path):
    a, b, sa, sb = syn.make_pair(changes=False, haze=0.03)
    pa, pb = syn.write_stack(tmp_path / "a.tif", a, sa), syn.write_stack(tmp_path / "b.tif", b, sb)
    s = run.run(pa, pb, str(tmp_path / "out"))
    assert s["raw_detections"] > 20 and s["after_filter"] == 0


def test_cli_reports_a_clear_error_for_a_bad_input(tmp_path, capsys):
    bad = tmp_path / "bad.tif"
    with rasterio.open(bad, "w", driver="GTiff", height=8, width=8, count=2, dtype="uint16",
                       crs=syn.CRS, transform=syn.TRANSFORM) as d:
        d.write(np.ones((2, 8, 8), np.uint16))
    assert run.main([str(bad), str(bad), "--out", str(tmp_path / "o")]) == 2
    assert "6 bands" in capsys.readouterr().out


def test_high_resolution_input_is_refused_by_the_spectral_runner(tmp_path):
    a, b, sa, sb = syn.make_pair(changes=False)
    tr = from_origin(500000, 2000000, 0.5, 0.5)
    pa = syn.write_stack(tmp_path / "a.tif", a, sa, transform=tr)
    pb = syn.write_stack(tmp_path / "b.tif", b, sb, transform=tr)
    with pytest.raises(ingest.PairError, match="high-resolution"):
        run.run(pa, pb, str(tmp_path / "out"))


def test_export_audit_hashes_change_with_the_input(files, tmp_path):
    assert export.sha256(files[0]) != export.sha256(files[1])
