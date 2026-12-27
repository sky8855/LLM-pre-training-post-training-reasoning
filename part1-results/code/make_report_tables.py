# ### [NEW FILE] DDA5001 Part I - optional report helper ####################
# Pure stdlib (csv/json). No GPU, no torch, does NOT touch training code.
# Run AFTER the six runs:   python make_report_tables.py --runs-dir=runs
# Writes runs/report_tables.txt and runs/report_data.csv : the exact numbers
# an agent (or you) needs for the one-page PDF report, with their source.
# The handbook explicitly allows writing your own analysis scripts.
# =====================================================================
"""Collect endpoint numbers from completed runs into report-ready tables."""
import argparse
import csv
import json
from pathlib import Path

LR_FIELD = {"adamw": "learning_rate", "muon": "muon_learning_rate",
            "sgdm": "sgdm_learning_rate"}


def collect(runs_dir):
    rows = []
    for folder in sorted(Path(runs_dir).iterdir()):
        cfg_path = folder / "config.json"
        if not folder.is_dir() or not cfg_path.is_file():
            continue
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
        with (folder / "metrics.csv").open(newline="", encoding="utf-8") as stream:
            metrics = list(csv.DictReader(stream))
        if summary.get("status") != "completed" or not metrics:
            raise ValueError(f"Incomplete run: {folder.name}")
        last = metrics[-1]
        method = cfg["optimizer_name"]
        rate = cfg[LR_FIELD[method]] * cfg.get("lr_multiplier", 1.0)
        rows.append({
            "run": folder.name,
            "optimizer": method,
            "learning_rate": f"{rate:g}",
            "final_step": last["step"],
            "tokens": last["tokens"],
            "final_train_loss": f'{float(last["train_loss"]):.4f}',
            "final_val_loss": f'{float(last["val_loss"]):.4f}',
            "endpoint_val_loss": f'{float(summary["endpoint_scores"]["loss"]):.4f}',
            "best_val_loss": f'{float(summary["best_val_loss"]):.4f}',
            "train_seconds": f'{float(summary["train_seconds"]):.1f}',
            "wall_seconds": f'{float(summary["wall_seconds"]):.1f}',
            "tokens_per_second": f'{float(summary["tokens_per_second"]):.0f}',
            "peak_memory_GiB": f'{float(summary["peak_memory_bytes"]) / 2**30:.2f}',
            "source": f"{folder.name}/summary.json + metrics.csv (last row)",
        })
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs-dir", default="runs")
    args = parser.parse_args()
    runs_dir = Path(args.runs_dir)
    rows = collect(runs_dir)
    if not rows:
        raise ValueError("No completed runs found")
    fields = list(rows[0])
    with (runs_dir / "report_data.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    lines = ["DDA5001 Part I - endpoint numbers (copied from summary.json / metrics.csv)",
             "Use these EXACT numbers in the report; do not let an agent invent values.", ""]
    header = f'{"run":<20}{"optim":<8}{"LR":<10}{"val_loss":<11}{"train_s":<11}{"tokens/s":<10}'
    lines += [header, "-" * len(header)]
    for r in rows:
        lines.append(f'{r["run"]:<20}{r["optimizer"]:<8}{r["learning_rate"]:<10}'
                     f'{r["endpoint_val_loss"]:<11}{r["train_seconds"]:<11}'
                     f'{r["tokens_per_second"]:<10}')
    lines += ["", "Also required in report:",
              "  - training + validation loss curves for all six settings (loss_vs_*.png)",
              "  - one short generated sample + its optimizer and LR (samples.txt)",
              "  - learning-rate effect and any visible crossover",
              "  - main difficulties, solutions, each member's contribution"]
    (runs_dir / "report_tables.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"Saved: {runs_dir / 'report_tables.txt'} and {runs_dir / 'report_data.csv'}")


if __name__ == "__main__":
    main()
