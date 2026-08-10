#!/usr/bin/env python3
"""
WE DO CORE! — DAILY EXECUTOR (Chief Executive HexHe 1)
Pokrece se ili rucno ili preko cron-a.
Svaki dan: 1 konkretna isporuka za prihod + status svim sistemima.
"""
import subprocess, os, json, datetime

CORE = os.path.dirname(os.path.abspath(__file__))

def run(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
    except Exception as e:
        return type("R",(),{"stdout":str(e),"returncode":-1})()

def status():
    """Provjera svih servisa — koristi core.py"""
    r = run(f'cd "{CORE}" && python core.py status')
    return r.stdout

def daily_task():
    """Generise dnevni zadatak preko NIM-a i biljezi u ledger"""
    today = datetime.date.today().isoformat()
    prompt = (
        f"Danas je {today}. Ti si Chief Executive AI sistema 'We Do Core!' "
        f"ciji je vlasnik muzicki producent iz Sarajeva. Cilj: prvi prihod od beat packa (15/55/90 KM). "
        f"Daj TOCNO 1 zadatak za danas koji vodi ka prodaji. Kratko, bosanski, bez filozofiranja."
    )
    r = run(f'cd "{CORE}" && python nim.py ask "{prompt}" --fast')
    task = r.stdout.strip()
    log = os.path.join(CORE, "daily_tasks.json")
    data = json.load(open(log)) if os.path.exists(log) else {}
    data[today] = task
    json.dump(data, open(log,"w"), ensure_ascii=False, indent=2)
    return task

if __name__ == "__main__":
    print("=== WE DO CORE! DAILY EXECUTOR ===\n")
    print("[1] STATUS SISTEMA")
    print(status())
    print("\n[2] DNEVNI ZADATAK")
    t = daily_task()
    print(t)
