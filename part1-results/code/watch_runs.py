# ### [NEW FILE] DDA5001 Part I - READ-ONLY training monitor ###############
# Pure stdlib. No torch, no GPU, no writes into runs/. Safe to run WHILE a
# training job is active. The handbook explicitly allows separate analysis
# scripts. An agent can read this snapshot to spot a diverging / stalled run
# early, without touching train.py, any config, or the checkpoints.
#   python watch_runs.py --runs-dir=runs                (one snapshot)
#   python watch_runs.py --runs-dir=runs --interval=60  (refresh every 60s)
# NEVER edit a learning rate while its run is still in progress.
# =====================================================================
"""Read-only progress snapshot of the six runs."""
import argparse
import csv
import json
import time
from pathlib import Path

LR_FIELD = {"adamw": "learning_rate", "muon": "muon_learning_rate",
            "sgdm": "sgdm_learning_rate"}


def snapshot(folder):
    cfg_path = folder / "config.json"
    if not cfg_path.is_file():
        return None
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    metrics_path = folder / "metrics.csv"
    rows = []
    if metrics_path.is_file():
        try:
            with metrics_path.open(newline="", encoding="utf-8") as stream:
                rows = [r for r in csv.DictReader(stream) if r.get("step")]
        except (OSError, csv.Error, UnicodeDecodeError):
            rows = []
    summary = {}
    sp = folder / "summary.json"
    if sp.is_file():
        try:
            summary = json.loads(sp.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            summary = {}
    status = summary.get("status", "running" if rows else "starting")
    last = rows[-1] if rows else {}
    vals = []
    for r in rows[-4:]:
        try:
            vals.append(float(r["val_loss"]))
        except (KeyError, ValueError, TypeError):
            pass
    trend = "-"
    if vals and any(v != v for v in vals):
        trend = "NONFINITE?"
    elif len(vals) >= 2:
        delta = vals[-1] - vals[0]
        trend = "falling" if delta < -0.01 else ("rising" if delta > 0.01 else "flat")
    method = cfg.get("optimizer_name", "?")
    rate = cfg.get(LR_FIELD.get(method, "learning_rate"), 0) * cfg.get("lr_multiplier", 1.0)
    tokens = int(last.get("tokens", 0)) if last else 0
    budget = int(cfg.get("max_tokens", 0))
    progress = f"{100.0 * tokens / budget:.1f}%" if budget else "-"
    try:
        val_loss = f'{float(last["val_loss"]):.4f}'
    except (KeyError, ValueError, TypeError):
        val_loss = "-"
    return {"run": folder.name, "optimizer": method, "lr": f"{rate:g}",
            "step": last.get("step", "0"), "val_loss": val_loss,
            "trend": trend, "status": status, "progress": progress}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-dir", default="runs")
    ap.add_argument("--interval", type=int, default=0,
                    help="refresh every N seconds; 0 = print one snapshot and exit")
    args = ap.parse_args()
    runs_dir = Path(args.runs_dir)
    while True:
        rows = [s for f in sorted(runs_dir.iterdir()) if f.is_dir()
                for s in [snapshot(f)] if s]
        head = (f"{'run':<20}{'optim':<8}{'LR':<9}{'step':<8}"
                f"{'val_loss':<11}{'trend':<12}{'progress':<10}status")
        print(head)
        print("-" * len(head))
        for r in rows:
            print(f"{r['run']:<20}{r['optimizer']:<8}{r['lr']:<9}{r['step']:<8}"
                  f"{r['val_loss']:<11}{r['trend']:<12}{r['progress']:<10}{r['status']}")
        print("Read-only snapshot. Do NOT change a LR while its run is in progress.\n",
              flush=True)
        if not args.interval:
            break
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
