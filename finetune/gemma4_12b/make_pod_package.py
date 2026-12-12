"""Builds the small upload packages for the RunPod GPU (run on the laptop, from the repository root):

  python -I finetune/gemma4_12b/make_pod_package.py            # gemma4_pod.zip: code + the training / validation images
  python -I finetune/gemma4_12b/make_pod_package.py --test     # gemma4_pod_test_images.zip: the 1,600 test images (only needed for the final scoring)

Images are squashed to 768x768 here (the same squash the training script does) and saved as JPEG quality 90 under the same
relative paths as the manifest, so the package is a few hundred MB instead of the full dataset. Unzip both packages into the same folder.
"""
import argparse
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
FT = ROOT / "finetune"
ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true", help="package the test images instead of the training / validation images")
ap.add_argument("--size", type=int, default=768)
ap.add_argument("--data-root", default=str(ROOT / "JHU-CROWD++"))
a = ap.parse_args()

man = pd.read_csv(FT / "splits" / "manifest.csv", dtype={"id": str})
man = man[man.role == "test"] if a.test else man[man.role != "test"]


def one(rel):
    with Image.open(Path(a.data_root) / rel) as im:
        im.draft("RGB", (a.size * 2, a.size * 2))
        im = im.convert("RGB").resize((a.size, a.size), Image.BICUBIC)
        b = BytesIO(); im.save(b, "JPEG", quality=90)
        return rel, b.getvalue()


out = ROOT / ("gemma4_pod_test_images.zip" if a.test else "gemma4_pod.zip")
with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z, ThreadPoolExecutor(8) as ex:
    if not a.test:
        for f in ["common.py", "metrics.py", "splits/manifest.csv", "gemma4_12b/06_train_gemma4_lora.py"]:
            z.write(FT / f, f"crowd/finetune/{f}")
    for i, (rel, data) in enumerate(ex.map(one, man.image.tolist()), 1):
        z.writestr(f"crowd/JHU-CROWD++/{rel}", data)
        if i % 500 == 0:
            print(i, "images", flush=True)
print(out, f"{out.stat().st_size / 1e6:.0f} MB,", len(man), "images")
