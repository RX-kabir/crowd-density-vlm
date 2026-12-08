"""Phase 2: vision-only control. Fine-tune a pretrained ConvNeXt (timm) to classify crowd density (Low/Medium/High).

Same data roles and metrics as the VLM runs: train on `fit`, choose the epoch on `holdout_val`, prior correction fitted on
`holdout_val`; `official_val` is a second check; the test set is evaluated only with --final (once per run folder).

  python finetune/convnext/04_train_convnext.py --smoke                      # 2-minute check that everything runs
  python finetune/convnext/04_train_convnext.py --out finetune/runs/convnext_tiny_s0
  python finetune/convnext/04_train_convnext.py --out finetune/runs/convnext_tiny_s0 --final   # same run, evaluated on the test set
  python finetune/convnext/04_train_convnext.py --weights finetune/runs/convnext_dev_s0/best.pt --final \\
         --out finetune/runs/convnext_dev_s0_test         # score saved weights, no retraining (new --out folder)
"""
import argparse
import copy
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset
import torchvision.transforms.v2 as T

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # finetune/ (common.py, metrics.py)
import common as C  # noqa: E402
import metrics as M  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data-root", default=os.path.expanduser("~/crowd/JHU-CROWD++"))
ap.add_argument("--out", default=str(C.HERE / "runs" / "convnext_tiny_s0"))
ap.add_argument("--model", default="convnext_tiny.fb_in22k_ft_in1k")
ap.add_argument("--size", type=int, default=384)
ap.add_argument("--epochs", type=int, default=12)
ap.add_argument("--bs", type=int, default=32)
ap.add_argument("--lr", type=float, default=1e-4)
ap.add_argument("--wd", type=float, default=0.05)
ap.add_argument("--subset", type=int, default=100, choices=[25, 50, 100])
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--workers", type=int, default=8)
ap.add_argument("--smoke", action="store_true")
ap.add_argument("--final", action="store_true", help="also evaluate on the 1,600 test images (once per run folder)")
ap.add_argument("--allow-repeat", action="store_true")
ap.add_argument("--weights", default=None, help="a saved best.pt: no training, only scores it on every role (with --final also on "
                                                "the test set). Needs the same --model and --size as the run that saved it. Use a NEW --out folder.")
a = ap.parse_args()

out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
marker = C.final_guard(out, a.final, a.allow_repeat)
if a.weights:
    assert Path(a.weights).exists(), f"{a.weights} not found"
torch.manual_seed(a.seed); np.random.seed(a.seed)
dev = "cuda" if torch.cuda.is_available() else "cpu"
if a.smoke:
    a.epochs, a.bs, a.size, a.workers = 1, 8, 224, 0
if a.weights:
    a.epochs = 0   # scoring only, no training (also with --smoke)
C.log(f"device {dev} ({torch.cuda.get_device_name(0) if dev == 'cuda' else 'cpu'}), run folder {out}")

import timm  # noqa: E402

man = C.load_manifest(a.data_root)
rows = C.select_rows(man, a.subset, final=a.final, smoke=a.smoke, seed=a.seed)
C.log({k: len(v) for k, v in rows.items()})
imgs = {k: C.load_images(v.path.tolist(), a.size) for k, v in rows.items()}   # uint8 (N,S,S,3)

MEAN, STD = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1), torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
aug = T.Compose([T.RandomResizedCrop(a.size, scale=(0.6, 1.0), ratio=(0.8, 1.25), antialias=True), T.RandomHorizontalFlip(),
                 T.ColorJitter(0.2, 0.2, 0.1)])


class DS(Dataset):
    def __init__(self, arr, y, train):
        self.arr, self.y, self.train = arr, y, train

    def __len__(self):
        return len(self.arr)

    def __getitem__(self, i):
        x = torch.from_numpy(self.arr[i]).permute(2, 0, 1)
        return (aug(x) if self.train else x), int(self.y[i])


def norm(x):
    return ((x.float() / 255.0) - MEAN.to(x.device)) / STD.to(x.device)


model = timm.create_model(a.model, pretrained=not a.weights, num_classes=3, drop_path_rate=0.1).to(dev)
if a.weights:
    model.load_state_dict(torch.load(a.weights, map_location=dev))
    C.log(f"loaded weights {a.weights} (no training in this run)")
opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=a.wd)
tr = DataLoader(DS(imgs["fit"], rows["fit"].crowd_density.values, True), batch_size=a.bs, shuffle=True, num_workers=a.workers,
                drop_last=len(rows["fit"]) > a.bs, persistent_workers=a.workers > 0)
steps = max(1, a.epochs * len(tr))
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=steps, pct_start=0.1, anneal_strategy="cos")


@torch.no_grad()
def predict(role):
    model.eval()
    dl = DataLoader(DS(imgs[role], rows[role].crowd_density.values, False), batch_size=64, shuffle=False)
    lg = []
    for x, _ in dl:
        with torch.autocast(dev, dtype=torch.bfloat16, enabled=dev == "cuda"):
            lg.append(model(norm(x.to(dev))).float().cpu())
    return C.log_softmax(torch.cat(lg).numpy())


best, best_state, hist = -1, None, []
for ep in range(1, a.epochs + 1):
    model.train()
    tot = 0.0
    for x, y in tr:
        x, y = norm(x.to(dev)), y.to(dev)
        with torch.autocast(dev, dtype=torch.bfloat16, enabled=dev == "cuda"):
            loss = F.cross_entropy(model(x).float(), y, label_smoothing=0.1)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); sched.step()
        tot += loss.item()
    lp = predict("holdout_val")
    r = M.evaluate(rows["holdout_val"].crowd_density.values, lp.argmax(1))
    hist.append({"epoch": ep, "train_loss": tot / len(tr), "holdout_acc": r["accuracy"], "holdout_f1_macro": r["f1_macro"],
                 "holdout_balanced_acc": r["balanced_accuracy"]})
    C.log(f"epoch {ep}/{a.epochs} loss {tot / len(tr):.3f} | holdout acc {r['accuracy']:.1f} macro-F1 {r['f1_macro']:.1f} "
          f"recall L/M/H {r['recall_Low']:.0f}/{r['recall_Medium']:.0f}/{r['recall_High']:.0f}")
    if r["f1_macro"] > best:   # epoch selection on holdout_val only
        best, best_ep, best_state = r["f1_macro"], ep, copy.deepcopy(model.state_dict())
if a.weights:
    best_ep = "loaded weights"
    C.log(f"scoring the saved weights {a.weights} (the holdout figures below must match the run that saved them)")
else:
    json.dump(hist, open(out / "history.json", "w"), indent=1)
    model.load_state_dict(best_state)
    torch.save(best_state, out / "best.pt")
    C.log(f"best epoch {best_ep} (holdout macro-F1 {best:.1f})")

lps = {role: predict(role) for role in rows if role != "fit"}
tag = (f"convnext {a.model} weights {Path(a.weights).parent.name}" if a.weights else
       f"convnext {a.model} subset{a.subset} seed{a.seed}") + (" SMOKE" if a.smoke else "")
C.report(out, lps, rows, tag, extra={"best_epoch": best_ep, "weights": a.weights,
                                     "train_images": "none (weights scored)" if a.weights else len(rows["fit"]),
                                     "image_size": a.size, "test_evaluated": a.final})
if a.final and not a.smoke:
    marker.write_text("test set evaluated\n")
C.log("done")
