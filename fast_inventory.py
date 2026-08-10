#!/usr/bin/env python3
"""FAST INVENTORY -- sizes only, no hashing (the hashing pass ate 140min before).
Walks C:, G:/My Drive, H:/My Drive, and the CrossDevice phone copy.
Report-only: never deletes. Output: fast_inventory_report.json + fast_inventory.txt
Extensible: add roots to ROOTS, add skip names to SKIP_DIRS -- no other changes.
"""
import os, json
from collections import defaultdict
from datetime import datetime

ROOTS = [
    "C:/",
    "G:/My Drive",
    "H:/My Drive",
    "C:/Users/DT User/CrossDevice/Redmi Note 11 Pro 5G",
]

SKIP_DIRS = {'node_modules', '.git', 'DriveFS', '$RECYCLE.BIN', '.cache',
             '__pycache__', '.venv', 'venv', 'node_modules'}

per_dev = {r: {"folders": 0, "files": 0, "bytes": 0} for r in ROOTS}
ext_count = defaultdict(int)
biggest = []
folder_count = 0
file_count = 0
total_bytes = 0


def human(n):
    for u in ['B', 'KB', 'MB', 'GB', 'TB']:
        if n < 1024:
            return f"{n:.1f}{u}"
        n /= 1024
    return f"{n:.1f}PB"


print("INV START", datetime.now(), flush=True)
for root in ROOTS:
    print("WALK", root, flush=True)
    for dirpath, dirs, files in os.walk(root):
        dp = dirpath.replace('\\', '/')
        if '/DriveFS/' in dp or any(s in dp.split('/')[-1:] for s in SKIP_DIRS):
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        folder_count += 1
        per_dev[root]["folders"] += 1
        for f in files:
            file_count += 1
            per_dev[root]["files"] += 1
            p = os.path.join(dirpath, f)
            try:
                s = os.path.getsize(p)
            except OSError:
                s = 0
            total_bytes += s
            per_dev[root]["bytes"] += s
            ext_count[os.path.splitext(f)[1].lower() or "(noext)"] += 1
            if s > 50 * 1024 * 1024:
                biggest.append((s, p))
    print(f"  DONE {root}: {human(per_dev[root]['bytes'])}", flush=True)

biggest.sort(reverse=True)
biggest = biggest[:200]
report = {
    "scan_time": datetime.now().isoformat(),
    "mode": "sizes-only (fast, no hash)",
    "devices": {
        "C_LOCAL": per_dev["C:/"],
        "G_DRIVE1": per_dev["G:/My Drive"],
        "H_DRIVE2": per_dev["H:/My Drive"],
        "MOBILE_REDMI": per_dev["C:/Users/DT User/CrossDevice/Redmi Note 11 Pro 5G"],
    },
    "total_folders": folder_count,
    "total_files": file_count,
    "total_bytes": total_bytes,
    "total_human": human(total_bytes),
    "top_extensions": sorted(ext_count.items(), key=lambda x: -x[1])[:30],
    "biggest_files": [{"size": human(s), "path": p} for s, p in biggest],
}
OUT = "C:/Users/DT User/fast_inventory_report.json"
with open(OUT, "w") as fh:
    json.dump(report, fh, indent=2)

with open("C:/Users/DT User/fast_inventory.txt", "w") as out:
    out.write(f"FAST INVENTORY (sizes only, report-only, nothing deleted)\n")
    out.write(f"Time: {report['scan_time']}\n")
    out.write(f"TOTAL: {file_count} files, {folder_count} folders, {human(total_bytes)}\n\n")
    out.write("PER DEVICE:\n")
    for k, v in report["devices"].items():
        out.write(f"  {k}: {v['folders']} folders / {v['files']} files / {human(v['bytes'])}\n")
    out.write("\nTOP EXTENSIONS:\n")
    for ext, c in report["top_extensions"]:
        out.write(f"  {ext}: {c}\n")
    out.write("\nBIGGEST FILES:\n")
    for b in report["biggest_files"][:50]:
        out.write(f"  {b['size']}  {b['path']}\n")

print("INV DONE", datetime.now(), flush=True)
print(f"FOLDERS={folder_count} FILES={file_count} TOTAL={human(total_bytes)}")
print(f"Reports: {OUT} + fast_inventory.txt")
