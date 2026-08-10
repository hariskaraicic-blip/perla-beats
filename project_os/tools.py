#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WE DO CORE! — JARVIS Project OS TOOLS layer.
Svaki tool je STVARNA funkcija koja izvrsava na lokalnoj masini.
Koristi 'python' (3.11, ispravan numpy) za beat-gen.
"""
import os, sys, json, subprocess, shutil, datetime, random

HERE = os.path.dirname(os.path.abspath(__file__))
SHOP = os.path.join(os.path.dirname(HERE), "shop")
CORE = os.path.join(os.path.dirname(HERE), "CORE")
REG = os.path.join(HERE, "registry.json")

# python interpreter s ispravnim numpy-em (3.11)
PY = "python"  # na ovom boxu: Python 3.11.15 + numpy 2.4.3

def _run(cmd, timeout=120):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return {"ok": r.returncode == 0, "out": r.stdout.strip()[-800:], "err": r.stderr.strip()[-400:], "rc": r.returncode}
    except Exception as e:
        return {"ok": False, "err": str(e)}

def ensure_dirs():
    for d in ["beats", "vocals", "mix", "posts"]:
        os.makedirs(os.path.join(SHOP, d), exist_ok=True)

# ---------- TOOLS ----------
def gen_beat(name=None, bpm=140, bars=8, seed=None):
    """Sintetizira trap beat pomocu make_trap_beat.py (numpy)."""
    ensure_dirs()
    name = name or f"beat_{datetime.date.today().isoformat()}_{random.randint(100,999)}"
    out = os.path.join(SHOP, "beats", f"{name}.wav")
    script = os.path.join(os.path.dirname(HERE), "..", "AppData", "Local", "hermes",
                          "skills", "creative", "local-music-audio-gen", "scripts", "make_trap_beat.py")
    if not os.path.exists(script):
        script = os.path.join(HERE, "make_trap_beat.py")
    r = _run(f'{PY} "{script}" "{out}"', timeout=180)
    # STVARNA provjera — nema laziranja
    if r["ok"] and os.path.exists(out) and os.path.getsize(out) > 1000:
        return {"ok": True, "file": out, "msg": f"Beat generisan: {out}"}
    return {"ok": False, "err": (r["err"] or "beat nije napravljen") + f" | out_exists={os.path.exists(out)}"}

def gen_vocal(text="We Do Care Music", voice="bs-BA-GoranNeural", name=None):
    """Bosanski vokal preko edge-tts (besplatno)."""
    ensure_dirs()
    name = name or f"vocal_{datetime.date.today().isoformat()}_{random.randint(100,999)}"
    out = os.path.join(SHOP, "vocals", f"{name}.mp3")
    safe = text.replace('"', "'")
    r = _run(f'edge-tts --voice {voice} --text "{safe}" --write-media "{out}"', timeout=120)
    if r["ok"] and os.path.exists(out) and os.path.getsize(out) > 500:
        return {"ok": True, "file": out, "msg": f"Vokal generisan: {out}"}
    return {"ok": False, "err": (r["err"] or "vokal nije napravljen") + f" | out_exists={os.path.exists(out)}"}

def mix(beat=None, vocal=None, name=None):
    """Mix beat + vocal u finalni MP3 (ffmpeg)."""
    ensure_dirs()
    if not (beat and vocal and os.path.exists(beat) and os.path.exists(vocal)):
        return {"ok": False, "err": "beat ili vocal fajl ne postoji ili nije zadan"}
    name = name or f"mix_{datetime.date.today().isoformat()}_{random.randint(100,999)}"
    out = os.path.join(SHOP, "mix", f"{name}.mp3")
    cmd = (f'ffmpeg -y -i "{beat}" -i "{vocal}" -filter_complex '
           f'"[0:a]volume=0.55[a];[1:a]volume=1.4[b];[a][b]amix=inputs=2:duration=longest" '
           f'-c:a libmp3lame -b:a 224k "{out}"')
    r = _run(cmd, timeout=120)
    if r["ok"] and os.path.exists(out) and os.path.getsize(out) > 500:
        return {"ok": True, "file": out, "msg": f"Mix spreman: {out}"}
    return {"ok": False, "err": r["err"] or "mix nije napravljen"}

def deploy_shop():
    """Deploy shop na Cloudflare Pages."""
    r = _run(f'cd "{SHOP}" && npx --yes wrangler pages deploy . --project-name=perla-beats --commit-dirty=true', timeout=240)
    if "Deployment complete" in r["out"] or "Success" in r["out"]:
        return {"ok": True, "msg": "Shop deployan", "out": r["out"][-300:]}
    return {"ok": False, "err": r["err"] or r["out"]}

def write_social_post(prompt="Novi beat pack We Do Care Music, 15/55/90 KM, 10% ide fondaciji", worker="reason"):
    """Generise IG/TikTok post preko orchestratora (NIM reason, bosanski)."""
    orch = os.path.join(CORE, "orchestrator.py")
    if not os.path.exists(orch):
        return {"ok": False, "err": "orchestrator.py nije pronaden"}
    full = (f"Napisati kratak, hook-ish Instagram/TikTok post na bosanskom za 'We Do Care Music' "
            f"beat pack. Tema: {prompt}. Max 120 rijeci, s emoji, poziv na akciju (link u bio).")
    for attempt in range(3):
        r = _run(f'{PY} "{orch}" {worker} "{full}"', timeout=120)
        if r["ok"] and r["out"] and "ERROR" not in r["out"] and "HTTP 4" not in r["out"]:
            return {"ok": True, "post": r["out"], "msg": "Post generisan (NIM)"}
    return {"ok": False, "err": r["err"] or r["out"] or "prazan odgovor"}

def update_ledger(field="prihod", value=0.0):
    """Azurira KPI u registry-ju (focus_project.kpi)."""
    try:
        data = json.load(open(REG, encoding="utf-8"))
        fp = data["focus_project"]
        proj = data["projects"][fp]
        proj["kpi"][field] = value
        json.dump(data, open(REG, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        return {"ok": True, "kpi": proj["kpi"]}
    except Exception as e:
        return {"ok": False, "err": str(e)}

def log_lead(email="nepoznato", poruka=""):
    """Upis leada u ledger (daily_tasks.json kao temp store)."""
    try:
        log = os.path.join(CORE, "daily_tasks.json")
        data = json.load(open(log)) if os.path.exists(log) else {}
        leads = data.get("_leads", [])
        leads.append({"email": email, "poruka": poruka, "vrijeme": datetime.datetime.now().isoformat()})
        data["_leads"] = leads
        json.dump(data, open(log, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        update_ledger("leadova", len(leads))
        return {"ok": True, "leads": len(leads)}
    except Exception as e:
        return {"ok": False, "err": str(e)}

TOOLS = {
    "gen_beat": gen_beat,
    "gen_vocal": gen_vocal,
    "mix": mix,
    "deploy_shop": deploy_shop,
    "write_social_post": write_social_post,
    "update_ledger": update_ledger,
    "log_lead": log_lead,
}

def run_tool(tool_name, **kwargs):
    if tool_name not in TOOLS:
        return {"ok": False, "err": f"nepoznat tool: {tool_name}"}
    try:
        return TOOLS[tool_name](**kwargs)
    except Exception as e:
        return {"ok": False, "err": str(e)}

if __name__ == "__main__":
    print("Tools available:", list(TOOLS.keys()))
