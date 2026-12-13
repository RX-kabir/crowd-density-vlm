"""Count heads with the trained YOLOv8s again, without the 300-detection limit.

Same call as pipeline/Phase4_YOLO_Inference.ipynb (conf=0.25, checkpoint image size),
plus a large max_det. This produced yolo/yolo_predictions.csv; the earlier counts, cut at 300, are
kept in yolo/yolo_predictions_capped300.csv.

    python scripts/rerun_yolo_maxdet.py <best.pt> <test images folder> <output.csv>
"""
import sys
from pathlib import Path

import pandas as pd
import torch
import ultralytics
from ultralytics import YOLO

MAX_DET = 20000  # above the number of candidate boxes, so it never cuts anything off

weights, images, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
files = sorted(images.glob("*.jpg"))
model = YOLO(weights)
print("ultralytics", ultralytics.__version__, "| torch", torch.__version__, "| cuda", torch.cuda.is_available(),
      "| images", len(files), flush=True)

rows = []
for i, path in enumerate(files, 1):
    result = model.predict(source=str(path), conf=0.25, max_det=MAX_DET, verbose=False, save=False)[0]
    rows.append({"image_id": path.stem, "predicted_count": len(result.boxes)})
    if i % 200 == 0:
        print(i, "done", flush=True)

pd.DataFrame(rows).to_csv(out, index=False)
print("saved", out)
