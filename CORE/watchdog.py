#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WE DO CORE! watchdog
Tih kad je sve dobro. Javi se SAMO kad nesto pukne.
Namijenjen za cron (no_agent=True): prazan stdout = nema poruke korisniku.
"""
import json
import os
import subprocess
import sys
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

import core  # noqa: E402

LOG = os.path.join(BASE, "logs", "watchdog.log")
os.makedirs(os.path.dirname(LOG), exist_ok=True)


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("%s  %s\n" % (datetime.now().isoformat(timespec="seconds"), msg))


def main():
    reg = core.load_registry()
    svc = core.check_services(reg)
    disks = core.check_disks()

    problems = []
    restarted = []

    # servisi
    for key, v in svc.items():
        if v["up"]:
            continue
        cmd = reg["services"][key].get("start_cmd")
        if cmd:
            try:
                subprocess.Popen(cmd, shell=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                restarted.append(v["name"])
                log("RESTART %s (:%d)" % (v["name"], v["port"]))
            except Exception as e:
                problems.append("%s (:%d) pao, restart neuspjesan: %s" % (v["name"], v["port"], e))
                log("FAIL %s :: %s" % (v["name"], e))
        else:
            problems.append("%s (:%d) pao, nema start komande" % (v["name"], v["port"]))

    # diskovi - javi tek na 95%, da ne dosadjuje na 90%
    for d, v in disks.items():
        if "pct" in v and v["pct"] >= 95:
            problems.append("Disk %s: %.1f%% pun, samo %.1f GB slobodno" % (d, v["pct"], v["free_gb"]))

    # snimi stanje uvijek
    try:
        core.save_state(core.collect())
    except Exception:
        pass

    # izlaz: prazno = tisina
    if restarted:
        print("WE DO CORE! - restartovano: " + ", ".join(restarted))
    if problems:
        print("WE DO CORE! - PROBLEM:")
        for p in problems:
            print("  - " + p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
