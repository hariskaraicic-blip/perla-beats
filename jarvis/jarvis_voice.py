#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JARVIS VOICE CORE — NVIDIA NeMo (ASR + TTS) + edge-tts bosanski fallback.
Komponenta A: "Hey JARVIS" voice command center.
Komponenta C: 'voice' worker integracija (ASR -> reason -> TTS).

Radi kao SAMOSTALNI daemon proces. Komunicira sa serverom (localhost:8765)
preko HTTP: cita /api/project/state, poziva /api/project/execute za akcije,
i koristi CORE/orchestrator.py za "pamet" (NIM reason worker).

Preduslovi (instalirano u istom pythonu koji trci server):
    nemo_toolkit[asr]      -> ASR (sluh / wake-word), engleski model
    edge-tts                -> bosanski glas (bs-BA-GoranNeural) — izlaz TTS

NAPOMENA (pošteno): NeMo ASR nema bosanski model. "Hey JARVIS" wake-word i
komande rade NAJBOLJE na engleskom. Bosanski je best-effort (prepoznavanje
ce biti lose). Izlazni glas (TTS) je bosanski preko edge-tts — prirodan.

CPU-only box: NeMo inference je spor (komanda 3-30s obrade). Funkcionalno.
"""
import os
import sys
import time
import json
import queue
import threading
import subprocess
import urllib.request
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.join(os.path.dirname(HERE), "CORE")
JARVIS_URL = "http://127.0.0.1:8765"
PY = sys.executable  # isti interpreter (s nemo + edge-tts)

# ---- glasovi ----
TTS_VOICE_BS = "bs-BA-GoranNeural"   # bosanski (edge-tts) - prirodan
NEMO_TTS_MODEL = "tts_en_lj_native_stochastic"  # NeMo engleski TTS (fallback)

# ---- ASR model (NeMo, engleski; najbolji dostupni za wake-word) ----
NEMO_ASR_MODEL = "stt_en_conformer_ctc_small"  # ~30MB, brz na CPU

WAKE_WORDS = ["hey jarvis", "hey jervis", "jarvis", "dzejvis", "dzevis"]


# ============================================================
#  NEBO  (TTS - govor)
# ============================================================
class VoiceOut:
    """Izlazni glas: edge-tts (bs-BA) primarno, NeMo (en) fallback."""

    def __init__(self):
        self.nemo_tts = None
        self._nemo_lock = threading.Lock()
        self.edge_ok = self._check_edge()

    def _check_edge(self):
        try:
            import edge_tts  # noqa: F401
            return True
        except Exception:
            return False

    def _lazy_nemo_tts(self):
        if self.nemo_tts is not None:
            return self.nemo_tts
        with self._nemo_lock:
            if self.nemo_tts is None:
                try:
                    import nemo.collections.asr as nemo_asr
                    from nemo.core.classes import IterableDataset
                    self.nemo_tts = nemo_asr.models.ASRModel.from_pretrained(
                        model_name=NEMO_TTS_MODEL)
                except Exception as e:
                    print(f"[voice] NeMo TTS fallback nedostupan: {e}")
                    self.nemo_tts = False
            return self.nemo_tts

    def speak(self, text, lang="bs"):
        """Progovori text. Vraca True ako je uspjelo."""
        text = (text or "").strip()
        if not text:
            return False
        if lang.startswith("bs") and self.edge_ok:
            return self._speak_edge(text)
        # engleski ili nema edge -> NeMo
        return self._speak_nemo(text)

    def _speak_edge(self, text):
        try:
            import asyncio
            import edge_tts
            import tempfile
            tmp = os.path.join(tempfile.gettempdir(),
                               f"jarvis_tts_{int(time.time()*1000)}.mp3")
            async def _go():
                comm = edge_tts.Communicate(text, TTS_VOICE_BS)
                await comm.save(tmp)
            asyncio.run(_go())
            self._play(tmp)
            try:
                os.remove(tmp)
            except Exception:
                pass
            return True
        except Exception as e:
            print(f"[voice] edge-tts greska: {e}")
            return False

    def _speak_nemo(self, text):
        tts = self._lazy_nemo_tts()
        if not tts:
            # zadnji fallback: samo print
            print(f"[JARVIS glas] {text}")
            return False
        try:
            import tempfile
            tmp = os.path.join(tempfile.gettempdir(),
                               f"jarvis_nemo_{int(time.time()*1000)}.wav")
            tts.tts(text=text, output_file=tmp)
            self._play(tmp)
            try:
                os.remove(tmp)
            except Exception:
                pass
            return True
        except Exception as e:
            print(f"[voice] NeMo TTS greska: {e}")
            print(f"[JARVIS glas] {text}")
            return False

    def _play(self, path):
        """Reproduciraj audio (Windows: SoundPlayer)."""
        try:
            import subprocess as sp
            # koristi powershell za silent playback
            ps = ('(New-Object Media.SoundPlayer "%s").PlaySync()' % path)
            sp.Popen(["powershell", "-NoProfile", "-Command", ps],
                     stdout=sp.DEVNULL, stderr=sp.DEVNULL)
        except Exception:
            pass


# ============================================================
#  UHO  (ASR - slusanje)
# ============================================================
class Ear:
    """NeMo ASR za prepoznavanje govora iz mikrofona (sounddevice)."""

    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self.asr = None
        self._lock = threading.Lock()
        self._buf = queue.Queue()

    def _lazy_asr(self):
        if self.asr is not None:
            return self.asr
        with self._lock:
            if self.asr is None:
                try:
                    import nemo.collections.asr as nemo_asr
                    print(f"[voice] ucitavam NeMo ASR: {NEMO_ASR_MODEL} ...")
                    self.asr = nemo_asr.models.ASRModel.from_pretrained(
                        model_name=NEMO_ASR_MODEL)
                    print("[voice] NeMo ASR spreman.")
                except Exception as e:
                    print(f"[voice] NeMo ASR greska: {e}")
                    self.asr = False
            return self.asr

    def listen_once(self, duration=4.0):
        """Snimi `duration` sekundi i vrati prepoznati tekst (str)."""
        asr = self._lazy_asr()
        if not asr:
            return ""
        try:
            import sounddevice as sd
            import numpy as np
            print(f"[voice] slusam {duration}s ...")
            rec = sd.rec(int(duration * self.sample_rate),
                         samplerate=self.sample_rate, channels=1,
                         dtype="float32")
            sd.wait()
            audio = np.squeeze(rec)
            # NeMo 3.0 transcribe() vraca listu Hypothesis objekata -> .text
            hyp = asr.transcribe([audio], batch_size=1)
            if not hyp:
                return ""
            first = hyp[0]
            text = first.text if hasattr(first, "text") else str(first)
            text = text.strip().lower()
            print(f"[voice] cujem: '{text}'")
            return text
        except Exception as e:
            print(f"[voice] ASR greska: {e}")
            return ""


# ============================================================
#  POVEZIVANJE SA JARVIS SERVEROM + ORCHESTRATOROM
# ============================================================
def server_get(path):
    try:
        with urllib.request.urlopen(JARVIS_URL + path, timeout=8) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        return {"ok": False, "err": str(e)}


def server_post(path, payload):
    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            JARVIS_URL + path, data=data,
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        return {"ok": False, "err": str(e)}


def ask_reason(prompt):
    """Pozovi NIM reason worker preko CORE/orchestrator.py."""
    orch = os.path.join(CORE, "orchestrator.py")
    if not os.path.exists(orch):
        return "orchestrator.py nije pronaden"
    try:
        r = subprocess.run(f'"{PY}" "{orch}" reason "{prompt}"',
                           shell=True, capture_output=True, text=True,
                           timeout=150, cwd=CORE)
        out = (r.stdout or r.stderr).strip()
        if out and "ERROR" not in out and "HTTP 4" not in out:
            return out
        return out or "prazan odgovor od NIM"
    except Exception as e:
        return f"greska: {e}"


def handle_command(text):
    """Interpretiraj komandu i izvrsi akciju. Vraca odgovor za govor."""
    if not text:
        return None
    t = text.lower()

    # --- direktne komande ---
    if any(w in t for w in ["status", "kako si", "report"]):
        st = server_get("/api/project/state")
        if st.get("ok"):
            proj = st.get("project", {})
            kpi = proj.get("kpi", {})
            return (f"{proj.get('name')}. Prihod: {kpi.get('prihod')} evra, "
                    f"beatova u shopu: {kpi.get('beatova_u_shopu')}, "
                    f"leadova: {kpi.get('leadova')}.")
        return "Ne mogu procitati stanje projekta."

    if any(w in t for w in ["scan", "disk", "prostor"]):
        sc = server_get("/api/scan")
        if sc.get("ok"):
            d = sc.get("disk", {})
            c = d.get("C", {})
            return (f"C disk popunjen {c.get('pct')} posto. "
                    f"Slobodno {round(c.get('free',0)/1e9)} gigabajta.")
        return "Ne mogu skenirati disk."

    if "open" in t or "otvori" in t:
        # otvori prvi poznat app
        apps = server_get("/api/apps").get("cloud", [])
        for a in apps:
            if a["name"].lower() in t:
                res = server_post("/api/open", {"target": a["url"]})
                return f"Otvaram {a['name']}."
        return "Ne znam sta da otvorim."

    if any(w in t for w in ["optimize", "optimizuj", "savjet", "sto da radim"]):
        res = server_post("/api/project/optimize", {})
        if res.get("ok"):
            return res.get("suggestion", "")[:400]
        return "Ne mogu traziti savjet od orkestratora."

    # --- fallback: pitaj reason workera (NIM) ---
    answer = ask_reason(
        f"Si JARVIS, glasovni asistent za 'We Do Care Music'. "
        f"Kratko, bosanski, bez filozofiranja. Korisnik kaze: {text}")
    return answer[:400] or "Nisam razumio."


# ============================================================
#  VOICE DAEMON  (wake-word petlja)
# ============================================================
class VoiceDaemon:
    def __init__(self):
        self.ear = Ear()
        self.voice = VoiceOut()
        self.running = False
        self._thread = None

    def _heard_wake(self, text):
        return any(w in text for w in WAKE_WORDS)

    def loop(self):
        self.running = True
        # pozdrav
        self.voice.speak("JARVIS aktivan. Recite Hej Džarvis pa komandu.",
                         lang="bs")
        while self.running:
            try:
                heard = self.ear.listen_once(duration=4.0)
                if not heard:
                    continue
                if self._heard_wake(heard):
                    # uzmi ostatak izvan wake rijeci kao komandu
                    cmd = heard
                    for w in WAKE_WORDS:
                        cmd = cmd.replace(w, "").strip()
                    if not cmd:
                        # cekaj jos jednu snimku za komandu
                        self.voice.speak("Izvolite.", lang="bs")
                        cmd = self.ear.listen_once(duration=4.0)
                    resp = handle_command(cmd)
                    if resp:
                        self.voice.speak(resp, lang="bs")
                # ako nije wake-word, ignorisi (tiho slusaj dalje)
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"[voice] petlja greska: {e}")
                time.sleep(1)
        self.running = False

    def start(self):
        if self._thread and self._thread.is_alive():
            return False
        self._thread = threading.Thread(target=self.loop, daemon=True)
        self._thread.start()
        return True

    def stop(self):
        self.running = False
        return True


# singleton za server control
_daemon = None


def get_daemon():
    global _daemon
    if _daemon is None:
        _daemon = VoiceDaemon()
    return _daemon


if __name__ == "__main__":
    # direktno pokretanje -> startaj daemon
    d = get_daemon()
    print("=== JARVIS VOICE DAEMON ===")
    d.loop()
