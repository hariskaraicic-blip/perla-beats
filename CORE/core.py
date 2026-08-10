#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WE DO CORE! - jezgro sistema
Jedna tacka istine za sve servise, diskove i stanje.

Upotreba:
    python core.py status     - stanje cijelog sistema
    python core.py health     - samo servisi
    python core.py disk       - samo diskovi
    python core.py heal       - restartuj sto je palo
    python core.py json       - masinski citljivo stanje
"""
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
REGISTRY = os.path.join(BASE, "registry.json")
STATE = os.path.join(BASE, "state.json")
LOGDIR = os.path.join(BASE, "logs")
os.makedirs(LOGDIR, exist_ok=True)

G = "\033[92m"; R = "\033[91m"; Y = "\033[93m"; C = "\033[96m"; B = "\033[1m"; X = "\033[0m"


def load_registry():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)


def probe(port, path, healthy_codes, timeout=3):
    """Vrati (ok, code_or_error)."""
    url = "http://127.0.0.1:%d%s" % (port, path)
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:
        return False, type(e).__name__
    return code in healthy_codes, code


def check_services(reg):
    out = {}
    for key, s in reg["services"].items():
        ok, code = probe(s["port"], s.get("health_path", "/"), s.get("healthy_codes", [200]))
        out[key] = {
            "name": s["name"], "port": s["port"], "up": ok,
            "code": code, "critical": s.get("critical", False),
            "role": s.get("role", ""),
        }
    return out


def check_disks():
    out = {}
    for label, path in (("C", "C:\\"), ("G", "G:\\"), ("H", "H:\\")):
        try:
            t, u, f = shutil.disk_usage(path)
            out[label] = {
                "total_gb": round(t / 1e9, 1),
                "used_gb": round(u / 1e9, 1),
                "free_gb": round(f / 1e9, 1),
                "pct": round(u / t * 100, 1),
            }
        except Exception as e:
            out[label] = {"error": str(e)}
    return out


def check_ollama():
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3) as r:
            data = json.load(r)
        return [{"name": m["name"], "gb": round(m["size"] / 1e9, 1)} for m in data.get("models", [])]
    except Exception:
        return []


def collect():
    reg = load_registry()
    svc = check_services(reg)
    disks = check_disks()
    up = sum(1 for v in svc.values() if v["up"])
    crit_down = [v["name"] for v in svc.values() if v["critical"] and not v["up"]]
    warn = [d for d, v in disks.items() if "pct" in v and v["pct"] >= 85]
    return {
        "brand": reg["brand"],
        "agent": reg["agent"],
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "services": svc,
        "services_up": "%d/%d" % (up, len(svc)),
        "critical_down": crit_down,
        "disks": disks,
        "disks_warning": warn,
        "ollama_models": check_ollama(),
        "healthy": not crit_down,
    }


def save_state(st):
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)


def bar(pct, width=20):
    n = int(pct / 100 * width)
    col = R if pct >= 90 else (Y if pct >= 75 else G)
    return col + "#" * n + X + "." * (width - n)


def cmd_status():
    st = collect()
    save_state(st)
    print()
    print(B + C + "  WE DO CORE!" + X + "   " + st["agent"])
    print("  " + st["timestamp"] + "   servisi: " + B + st["services_up"] + X)
    print("  " + "-" * 56)
    print()
    print(B + "  SERVISI" + X)
    for v in st["services"].values():
        mark = G + "UP  " + X if v["up"] else R + "DOWN" + X
        star = R + " *" + X if (v["critical"] and not v["up"]) else "  "
        print("    %s %-18s :%-6d %s%s" % (mark, v["name"][:18], v["port"], v["code"], star))
    print()
    print(B + "  DISKOVI" + X)
    for d, v in st["disks"].items():
        if "pct" in v:
            print("    %s:  %s %5.1f%%   %6.1f GB slobodno" % (d, bar(v["pct"]), v["pct"], v["free_gb"]))
    print()
    if st["ollama_models"]:
        print(B + "  OLLAMA" + X)
        for m in st["ollama_models"]:
            print("    %-24s %.1f GB" % (m["name"], m["gb"]))
        print()
    if st["critical_down"]:
        print(R + B + "  !! KRITICNO DOLE: " + ", ".join(st["critical_down"]) + X)
        print("     popravi sa:  python core.py heal")
        print()
    elif st["disks_warning"]:
        print(Y + "  ! Diskovi preko 85%: " + ", ".join(st["disks_warning"]) + X)
        print()
    else:
        print(G + "  Sve radi." + X)
        print()
    return 0 if st["healthy"] else 1


def cmd_health():
    st = collect(); save_state(st)
    for v in st["services"].values():
        print("%-20s :%-6d %s" % (v["name"], v["port"], "UP" if v["up"] else "DOWN"))
    return 0 if st["healthy"] else 1


def cmd_disk():
    for d, v in check_disks().items():
        if "pct" in v:
            print("%s: %5.1f%%  %6.1f GB slobodno od %.0f GB" % (d, v["pct"], v["free_gb"], v["total_gb"]))
    return 0


def cmd_heal():
    reg = load_registry()
    svc = check_services(reg)
    down = [(k, v) for k, v in svc.items() if not v["up"]]
    if not down:
        print(G + "Nista nije palo." + X)
        return 0
    log = os.path.join(LOGDIR, "heal.log")
    for key, v in down:
        cmd = reg["services"][key].get("start_cmd")
        print(Y + "Restartujem %s (:%d)..." % (v["name"], v["port"]) + X)
        if not cmd:
            print("  nema start komande u registryju")
            continue
        try:
            subprocess.Popen(cmd, shell=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            with open(log, "a", encoding="utf-8") as f:
                f.write("%s restart %s :: %s\n" % (datetime.now().isoformat(timespec="seconds"), key, cmd))
            print("  pokrenuto")
        except Exception as e:
            print(R + "  greska: %s" % e + X)
    return 0


def cmd_json():
    st = collect(); save_state(st)
    print(json.dumps(st, indent=2, ensure_ascii=False))
    return 0 if st["healthy"] else 1


COMMANDS = {"status": cmd_status, "health": cmd_health, "disk": cmd_disk,
            "heal": cmd_heal, "json": cmd_json}

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "status"
    fn = COMMANDS.get(action)
    if not fn:
        print("Nepoznata komanda: %s" % action)
        print("Dostupno: " + ", ".join(COMMANDS))
        sys.exit(2)
    sys.exit(fn())
