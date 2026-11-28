"""Run the deep (BIT) mode through the whole engine on the real image pairs that ship with the BIT repository.

python scripts/deep_integration_check.py        # needs `python scripts/fetch_bit.py` and torch

Each pair (0.5 m RGB, before / after / expert label) is written as a georeferenced GeoTIFF, analysed with
`run.analyze(mode="deep")` exactly as an upload would be, and the final change mask is scored against the label.
This tests the INTEGRATION (read, detect, filter, vectorise), not accuracy: some of these sample tiles come from the
split BIT was trained on. The held-out figure is eval/results/levir_bit.json. Writes eval/test_runs/deep_integration.json.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import rasterio
from PIL import Image
from rasterio.transform import from_origin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import detectors, run  # noqa: E402

SAMPLES = os.path.join(ROOT, "engine", "weights", "BIT_CD", "samples")


def tif(path, rgb):
    with rasterio.open(path, "w", driver="GTiff", height=rgb.shape[0], width=rgb.shape[1], count=3, dtype="uint8",
                       crs="EPSG:32643", transform=from_origin(500000, 2000000, 0.5, 0.5)) as dst:
        dst.write(rgb.transpose(2, 0, 1))


def main():
    detectors.require("deep")
    names = sorted(os.listdir(os.path.join(SAMPLES, "A")))
    tp = fp = fn = polygons = 0
    per = []
    with tempfile.TemporaryDirectory() as tmp:
        for n in names:
            lab_path = os.path.join(SAMPLES, "label", n)
            if not os.path.exists(lab_path):
                continue
            rgb = {s: np.array(Image.open(os.path.join(SAMPLES, s, n)).convert("RGB")) for s in "AB"}
            gt = np.array(Image.open(lab_path).convert("L")) > 127
            tif(f"{tmp}/a.tif", rgb["A"])
            tif(f"{tmp}/b.tif", rgb["B"])
            res = run.analyze(f"{tmp}/a.tif", f"{tmp}/b.tif", "encroachment", mode="deep")
            pred = res.mask > 0
            t, f_p, f_n = int((pred & gt).sum()), int((pred & ~gt).sum()), int((~pred & gt).sum())
            tp, fp, fn, polygons = tp + t, fp + f_p, fn + f_n, polygons + len(res.gdf)
            per.append({"tile": n, "polygons": len(res.gdf), "gt_pixels": int(gt.sum()), "pred_pixels": int(pred.sum())})
    precision, recall = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
    out = {"pairs": len(per), "polygons": polygons, "precision": round(precision, 3), "recall": round(recall, 3),
           "f1": round(2 * precision * recall / max(precision + recall, 1e-9), 3), "iou": round(tp / max(tp + fp + fn, 1), 3),
           "note": "integration check on the BIT repository's own sample tiles (some come from its training split): not an accuracy claim",
           "commit": subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
           "tiles": per}
    path = os.path.join(ROOT, "eval", "test_runs", "deep_integration.json")
    json.dump(out, open(path, "w"), indent=1)
    print({k: v for k, v in out.items() if k != "tiles"})


if __name__ == "__main__":
    main()
