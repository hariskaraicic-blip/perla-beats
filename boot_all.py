#!/usr/bin/env python3
"""Hermes war-rig boot: ensure Odysseus (7000), JARVIS (8765) and Kimi
WebBridge (10086) are all up. Idempotent -- only starts what's missing.
Run hidden at Windows login via boot_all.vbs in the Startup folder.
"""
import os
import subprocess
import time

HOME = r"C:\Users\DT User"
LOG = os.path.join(HOME, "HERMES", "boot_all.log")

ODYSSEUS_PY = r"C:\Users\DT User\AppData\Local\Python\pythoncore-3.14-64\python.exe"
JARVIS_PY = r"C:\Users\DT User\AppData\Roaming\uv\python\cpython-3.11.15-windows-x86_64-none\python.exe"
KIMI_BR = r"C:\Users\DT User\.kimi-webbridge\bin\kimi-webbridge.exe"

SERVICES = {
    "Odysseus": {"port": 7000, "start": None},   # filled below
    "JARVIS":   {"port": 8765, "start": None},
    "KimiWB":   {"port": 10086, "start": None},
}


def log(msg):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {msg}\n")
    except Exception:
        pass


def port_up(port):
    out = subprocess.run(
        ["netstat", "-ano"], capture_output=True, text=True
    ).stdout
    needle = f":{port} "
    for line in out.splitlines():
        if "LISTENING" in line and needle in line:
            return True
    return False


def start_detached(cmd, cwd=None):
    subprocess.Popen(
        cmd,
        cwd=cwd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=0x00000008 | 0x00000200,  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        close_fds=True,
    )


def main():
    log("=== boot_all start ===")
    # JARVIS
    if not port_up(8765):
        log("JARVIS down -> starting")
        start_detached([JARVIS_PY, os.path.join(HOME, "HERMES", "jarvis", "server.py")])
    else:
        log("JARVIS up (8765)")
    # Odysseus
    if not port_up(7000):
        log("Odysseus down -> starting")
        start_detached([ODYSSEUS_PY, "app.py"], cwd=os.path.join(HOME, "projects", "active", "odysseus"))
    else:
        log("Odysseus up (7000)")
    # Kimi webbridge
    if not port_up(10086):
        log("KimiWB down -> starting")
        start_detached([KIMI_BR, "start"])
    else:
        log("KimiWB up (10086)")
    # give them a moment, then report
    time.sleep(3)
    for name, info in SERVICES.items():
        log(f"{name}: {'UP' if port_up(info['port']) else 'DOWN'} ({info['port']})")
    log("=== boot_all done ===")


if __name__ == "__main__":
    main()
