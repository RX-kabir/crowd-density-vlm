# YOLO baseline

The YOLO count serves two purposes: it is the **counting baseline** (MAE 223.84, RMSE 710.56, MAPE 48.98% on the 1,600 test images) and it is the **auxiliary number shown to the model in every Experiment B**.

| File | Content |
|---|---|
| `yolo_predictions.csv` | `image_id`, `predicted_count` — the number of boxes the detector returned for each test image, with no detection limit |
| `yolo_predictions_capped300.csv` | the first run, cut at 300 boxes per image (replaced; kept for reference) |
| `yolo_evaluation.csv` | the same plus `ground_truth`, `error`, `absolute_error` |

Produced by [`../pipeline/Phase4_YOLO_Inference.ipynb`](../pipeline/Phase4_YOLO_Inference.ipynb): `model.predict(source=<image>, conf=0.25)`, count = `len(result.boxes)`. The current counts come from the same call with `max_det=20000` ([`../scripts/rerun_yolo_maxdet.py`](../scripts/rerun_yolo_maxdet.py)). The weights (`best.pt`, 22 MB) are not stored in this repository; add them as a GitHub Release asset or with Git LFS if you want them shared.

## The 300-box limit of the first run (fixed 13 December 2026)
- The notebook calls `predict` **without** `max_det`, and the Ultralytics default is 300 detections per image. In the first run no image had a count above 300, **135** images (8.4%) had exactly 300, and 99.3% of those truly had more than 300 people (median 759).
- Running again without the limit changed **133** counts (the largest is now 1,378) and the baseline: MAE 241.87 → **223.84**, RMSE 737.65 → **710.56**, MAPE 50.64 → **48.98%**.
- YOLO still under-counts dense scenes: it is below the truth on 94.5% of the test images.
- The Experiment B answers of all seven prompted models (Qwen, LLaVA, Gemma 3, Gemma 4, both Claude models and GPT-6.1 Terra) were re-run for the changed images and merged ([`../scripts/yolo_cap_rerun/`](../scripts/yolo_cap_rerun/)).
