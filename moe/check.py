#!/usr/bin/env python3
"""Check this PC before downloading anything.

    moe check                 this PC's capability, and which uncensored
                              models fit, stream, or need more RAM/disk
    moe check --json          the same, as machine-readable JSON
    moe check --all           every model the engine supports, not just uncensored

No model is downloaded and nothing is installed: the hardware is measured
(setup_hw), the catalog is sized against it (setup_catalog), and each model's
speed is the same estimate `moe setup --list` prints. The verdicts use the
RAM that is free *now*, because that is the budget that matters while you
work: a model that fits the total but not the free RAM streams its experts
from the disk until something closes.

Exit code 0 when at least one listed model can run on this PC, 1 when none
can (more RAM or disk needed first).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "c"))

GB = 1_000_000_000


def verdict(entry, total_ram_gb, free_ram_gb, disk_free_gb):
    """(status, reason) for one catalog entry on this PC.

    status is "fits" (the whole expert set can sit in the RAM that is free
    now), "streams" (it runs, with experts read from the disk as the router
    asks), or "no" (this PC cannot run it as it stands).
    """
    if entry.disk_gb > disk_free_gb:
        return "no", f"needs {entry.disk_gb:.0f} GB of disk, {disk_free_gb:.0f} GB free"
    if entry.ram_good_gb <= free_ram_gb:
        return "fits", f"fits in RAM ({entry.ram_good_gb:.0f} GB good, {free_ram_gb:.0f} GB free)"
    if entry.ram_good_gb <= total_ram_gb:
        return "streams", (f"fits the {total_ram_gb:.0f} GB total but not the free RAM; "
                           "experts stream while other apps hold memory")
    if entry.ram_min_gb <= total_ram_gb:
        return "streams", (f"runs with {entry.ram_min_gb:.0f} GB resident; "
                           "the rest streams from the disk")
    return "no", f"needs at least {entry.ram_min_gb:.0f} GB of RAM, this PC has {total_ram_gb:.0f} GB"


def gpu_label(hw):
    """One line for the GPU, whatever shape the detection returned."""
    for key in ("windows_video", "gpu", "nvidia"):
        value = hw.get(key)
        if not value:
            continue
        if isinstance(value, list):
            names = [str(item.get("name") or item) if isinstance(item, dict) else str(item)
                     for item in value]
            names = [name for name in names if name and name != "None"]
            if names:
                return ", ".join(names[:3])
        elif isinstance(value, dict):
            name = value.get("name")
            if name:
                return str(name)
        elif value not in (True,):
            return str(value)
    return "none detected (CPU only is fine — the planner decides per model)"


def collect(only_group="uncensored"):
    """(hardware summary, per-model rows) for this PC. No downloads."""
    import setup_catalog
    import setup_flow
    import setup_hw

    root = setup_flow.models_root_for(None, None)
    hw = setup_hw.detect(root)
    memory = hw.get("memory") or {}
    total_gb = (memory.get("total") or 0) / GB
    free_gb = (memory.get("available") or 0) / GB
    disk_free_gb = setup_hw.disk_free(root) / GB

    rows = setup_flow._recommend_for(hw, None, "auto", only_group=only_group)
    estimated = {row["entry"].id: row for row in rows}

    entries = [entry for entry in setup_catalog.catalog()
               if only_group == "*" or getattr(entry, "group", "") == only_group]
    models = []
    for entry in entries:
        status, reason = verdict(entry, total_gb, free_gb, disk_free_gb)
        row = estimated.get(entry.id) or {}
        est = row.get("est") or {}
        models.append({
            "id": entry.id,
            "name": entry.name,
            "download_gb": entry.disk_gb,
            "family": entry.family,
            "verdict": status,
            "reason": reason,
            "est_tok_s": est.get("tok_s"),
            "backend": est.get("backend"),
            "where": est.get("where"),
            "recommended": bool(row.get("recommended")),
        })

    cpu = hw.get("cpu") or {}
    pc = {
        "os": (hw.get("os") or {}).get("pretty_name") or sys.platform,
        "cpu": cpu.get("name") or "unknown CPU",
        "physical_cores": cpu.get("physical_cores"),
        "logical_cores": cpu.get("logical_cores"),
        "ram_total_gb": round(total_gb, 1),
        "ram_free_gb": round(free_gb, 1),
        "disk_free_gb": round(disk_free_gb, 1),
        "models_root": root,
        "gpu": gpu_label(hw),
    }
    return pc, models


BADGE = {"fits": "fits in RAM", "streams": "streams from disk", "no": "cannot run yet"}


def render(pc, models):
    lines = [
        "MoE Uncensored AI — PC capability check (nothing downloaded)",
        "",
        f"  OS        {pc['os']}",
        f"  CPU       {pc['cpu']} ({pc['physical_cores']} physical cores)",
        f"  RAM       {pc['ram_total_gb']:.0f} GB total, {pc['ram_free_gb']:.0f} GB free right now",
        f"  GPU       {pc['gpu']}",
        f"  Disk      {pc['disk_free_gb']:.0f} GB free at {pc['models_root']}",
        "",
        "  models for this PC (the estimate is the setup planner's, before any download):",
    ]
    width = max((len(model["id"]) for model in models), default=10)
    for model in models:
        speed = (f"~{model['est_tok_s']:g} tok/s {model['backend']}"
                 if model["est_tok_s"] is not None else "measure with moe compare")
        mark = "*" if model["recommended"] else " "
        lines.append(f"  {mark} {model['id']:<{width}}  {model['download_gb']:>6.0f} GB  "
                     f"{BADGE[model['verdict']]:<18} {speed}")
        lines.append(f"      {model['reason']}")
    runnable = [model for model in models if model["verdict"] != "no"]
    picked = next((model for model in models if model["recommended"]), None)
    lines.append("")
    if picked is not None:
        lines.append(f"recommended for this PC: {picked['id']}")
        lines.append(f"  download and start it with:  moe setup --model {picked['id']}")
    elif runnable:
        best = runnable[0]
        lines.append(f"this PC can run {len(runnable)} model(s) (streaming where noted). "
                     "Closest to a comfortable fit:")
        lines.append(f"  moe setup --model {best['id']}")
        lines.append("close the heaviest apps first if you want experts in RAM instead of streamed.")
    else:
        lines.append("no listed model runs on this PC as it stands: free RAM or disk first,")
        lines.append("then re-run `moe check`. Any GGUF on Hugging Face can also be sized")
        lines.append("with `moe setup --hf REPO --quant Q` after downloading it.")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--all", action="store_true",
                        help="every model the engine supports, not only the uncensored catalog")
    args = parser.parse_args(argv)

    pc, models = collect("*" if args.all else "uncensored")
    if args.json:
        print(json.dumps({"pc": pc, "models": models}, indent=2))
    else:
        sys.stdout.write(render(pc, models))
    return 0 if any(model["verdict"] != "no" for model in models) else 1


if __name__ == "__main__":
    sys.exit(main())
