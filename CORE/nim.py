#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WE DO CORE! - NIM most (NVIDIA build.nvidia.com)
Besplatan cloud inference: 40 zahtjeva/min, bez naplate po tokenu.
Rusi GT 1030 zid - 49B modeli bez vlastitog GPU-a.

Kljuc se NE upisuje ovdje. Cita se iz Documents/myfile ili NVIDIA_API_KEY.

    python nim.py ask "pitanje"
    python nim.py ask "pitanje" --fast     najbrzi model
    python nim.py ask "pitanje" --heavy    najjaci model
    python nim.py test                     provjeri koji modeli su zivi
"""
import json
import os
import re
import sys
import time
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
API = "https://integrate.api.nvidia.com/v1"

MODELS = {
    "fast":  "nvidia/nemotron-3-nano-30b-a3b",
    "main":  "nvidia/llama-3.3-nemotron-super-49b-v1.5",
    "heavy": "meta/llama-3.3-70b-instruct",
}
TIMEOUTS = {"fast": 60, "main": 120, "heavy": 180}

G = "\033[92m"; R = "\033[91m"; Y = "\033[93m"; X = "\033[0m"


def get_key():
    k = os.environ.get("NVIDIA_API_KEY", "")
    if k.startswith("nvapi-"):
        return k
    d = os.path.join(os.path.expanduser("~"), "Documents", "myfile")
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            fp = os.path.join(d, f)
            if not os.path.isfile(fp):
                continue
            try:
                found = re.findall(r"nvapi-[A-Za-z0-9_\-]{40,}",
                                   open(fp, encoding="utf-8", errors="ignore").read())
            except Exception:
                continue
            if found:
                return found[0]
    return None


def ask(prompt, tier="main", max_tokens=800, system=None):
    """Vrati (tekst, sekunde). Baci RuntimeError ako padne."""
    key = get_key()
    if not key:
        raise RuntimeError("Nema nvapi- kljuca (NVIDIA_API_KEY ili Documents/myfile)")
    msgs = []
    if system:
        msgs.append({"role": "system", "content": system})
    msgs.append({"role": "user", "content": prompt})
    body = json.dumps({"model": MODELS[tier], "messages": msgs,
                       "max_tokens": max_tokens, "temperature": 0.3}).encode()
    req = urllib.request.Request(API + "/chat/completions", data=body,
                                 headers={"Authorization": "Bearer " + key,
                                          "Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=TIMEOUTS[tier]) as r:
        data = json.load(r)
    msg = data["choices"][0]["message"]
    txt = msg.get("content")
    if not txt:
        # Reasoning modeli (nemotron-super-49b) vracaju content=None i sve
        # guraju u reasoning_content - ukljucujuci glasno razmisljanje na
        # engleskom. Uzmi finalni odgovor, ne cijeli tok misli.
        rc = (msg.get("reasoning_content") or "").strip()
        txt = _final_answer(rc)
    return txt.strip(), time.time() - t


def _final_answer(rc):
    """Izvuci zavrsni odgovor iz reasoning toka."""
    if not rc:
        return ""
    for marker in ("</think>", "Final answer:", "Konacan odgovor:"):
        if marker in rc:
            return rc.split(marker)[-1].strip()
    # Inace: zadnji suvisli pasus (razmisljanje je na pocetku).
    paras = [p.strip() for p in rc.split("\n\n") if p.strip()]
    return paras[-1] if paras else rc


def cmd_ask(argv):
    tier = "main"
    if "--fast" in argv:
        tier = "fast"; argv.remove("--fast")
    if "--heavy" in argv:
        tier = "heavy"; argv.remove("--heavy")
    if not argv:
        print("Upotreba: python nim.py ask \"pitanje\" [--fast|--heavy]")
        return 2
    try:
        txt, sec = ask(" ".join(argv), tier)
    except Exception as e:
        print(R + "Greska: %s" % e + X)
        return 1
    print("%s[%s  %.1fs]%s\n" % (Y, MODELS[tier], sec, X))
    print(txt)
    return 0


def cmd_test(_):
    key = get_key()
    if not key:
        print(R + "Nema kljuca." + X)
        return 1
    print("Kljuc: %s...%s\n" % (key[:12], key[-4:]))
    ok = 0
    for tier, model in MODELS.items():
        try:
            _, sec = ask("Reci samo: radi", tier, max_tokens=12)
            print("%s ZIV %s %-45s %.1fs%s" % (G, X, model, sec, ""))
            ok += 1
        except Exception as e:
            print("%s PAO %s %-45s %s" % (R, X, model, str(e)[:40]))
    print("\nZivih: %d/%d" % (ok, len(MODELS)))
    return 0 if ok else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    cmds = {"ask": cmd_ask, "test": cmd_test}
    fn = cmds.get(a[0])
    if not fn:
        print("Nepoznata komanda. Dostupno: ask, test")
        sys.exit(2)
    sys.exit(fn(a[1:]))
