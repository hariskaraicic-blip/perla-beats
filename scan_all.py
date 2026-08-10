#!/usr/bin/env python3
"""FULL MULTI-DEVICE AUDIT — report only, never deletes.
Scans C:, both Google Drive accounts (G:/H:), and the mobile Phone Link copy.
Outputs: full_scan_all_report.json (inventory) + dup_report_all.txt (hash duplicates).

Run with hermes venv python:
  C:/Users/DT User/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe scan_template.py
"""
import os, hashlib, json
from collections import defaultdict
from datetime import datetime

roots = [
    "C:/",
    "G:/My Drive",
    "H:/My Drive",
    "C:/Users/DT User/CrossDevice/Redmi Note 11 Pro 5G",
]

folder_count = 0
file_count = 0
total_bytes = 0
empty_folders = []
ext_count = defaultdict(int)
biggest = []
sizes = defaultdict(list)

def human(n):
    for u in ['B','KB','MB','GB','TB']:
        if n < 1024: return f"{n:.1f}{u}"
        n /= 1024
    return f"{n:.1f}PB"

per_dev = {r: {"folders":0,"files":0,"bytes":0} for r in roots}

print("SCAN START", datetime.now(), flush=True)
for root in roots:
    print("WALKING", root, flush=True)
    for dirpath, dirs, files in os.walk(root):
        if 'node_modules' in dirpath or 'DriveFS' in dirpath or '/.git/' in dirpath.replace('\\','/'):
            continue
        folder_count += 1
        per_dev[root]["folders"] += 1
        if not files and not dirs:
            empty_folders.append(dirpath)
        for f in files:
            file_count += 1
            per_dev[root]["files"] += 1
            p = os.path.join(dirpath, f)
            try: s = os.path.getsize(p)
            except OSError: s = 0
            total_bytes += s
            per_dev[root]["bytes"] += s
            ext_count[os.path.splitext(f)[1].lower() or "(noext)"] += 1
            if s > 50*1024*1024:
                biggest.append((s, p))
            sizes[s].append(p)

print("HASHING DUP CANDIDATES", datetime.now(), flush=True)
hashes = defaultdict(list)
for s, plist in sizes.items():
    if len(plist) > 1:
        for p in plist:
            try:
                h = hashlib.md5()
                with open(p, 'rb') as fh:
                    for chunk in iter(lambda: fh.read(1<<20), b''):
                        h.update(chunk)
                hashes[h.hexdigest()].append(p)
            except OSError:
                pass

dups = {h: ps for h, ps in hashes.items() if len(ps) > 1}
biggest.sort(reverse=True); biggest = biggest[:150]
total_wasted = 0
for ps in dups.values():
    try: total_wasted += os.path.getsize(ps[0])*(len(ps)-1)
    except OSError: pass

report = {
    "scan_time": datetime.now().isoformat(),
    "devices": {
        "C_LOCAL": per_dev["C:/"],
        "G_DRIVE1": per_dev["G:/My Drive"],
        "H_DRIVE2": per_dev["H:/My Drive"],
        "MOBILE_REDMI": per_dev["C:/Users/DT User/CrossDevice/Redmi Note 11 Pro 5G"],
    },
    "total_folders": folder_count, "total_files": file_count,
    "total_bytes": total_bytes, "total_human": human(total_bytes),
    "empty_folder_count": len(empty_folders),
    "duplicate_groups": len(dups), "duplicate_wasted_human": human(total_wasted),
    "top_extensions": sorted(ext_count.items(), key=lambda x:-x[1])[:25],
    "biggest_files": [{"size": human(s), "path": p} for s,p in biggest],
    "empty_folders_sample": empty_folders[:300],
}
with open("C:/Users/DT User/full_scan_all_report.json", "w") as fh:
    json.dump(report, fh, indent=2)

with open("C:/Users/DT User/dup_report_all.txt", "w") as out:
    out.write(f"DUPLICATE REPORT (report only, nothing deleted)\nRoots: {roots}\n")
    out.write(f"Groups: {len(dups)} | Wasted: {human(total_wasted)}\n\n")
    items = list(dups.values())
    def keyf(ps):
        try: return -os.path.getsize(ps[0])*(len(ps)-1)
        except OSError: return 0
    items.sort(key=keyf)
    for ps in items:
        try: sz = os.path.getsize(ps[0])
        except OSError: continue
        out.write(f"\n[{len(ps)} copies | {human(sz)} | wasted {human(sz*(len(ps)-1))}]\n")
        for p in ps: out.write(f"  {p}\n")

print("DONE", datetime.now(), flush=True)
print(f"FOLDERS={folder_count} FILES={file_count} TOTAL={human(total_bytes)}")
print(f"DUP GROUPS={len(dups)} WASTED={human(total_wasted)}")
print("Reports: full_scan_all_report.json + dup_report_all.txt")
