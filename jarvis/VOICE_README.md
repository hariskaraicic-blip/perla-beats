# JARVIS GLAS — NVIDIA NeMo (ASR) + edge-tts (TTS)

## Šta je ovo
JARVIS je dobio glas i sluh. Ovo je "oživljavanje" komande iz zadatka:
`https://github.com/NVIDIA-NeMo` → integrisan kao **sluh (ASR)** layer.

- **Sluh (ASR):** NVIDIA NeMo `stt_en_conformer_ctc_small` — prepoznaje govor iz mikrofona.
- **Glas (TTS):** `edge-tts` `bs-BA-GoranNeural` — bosanski izlazni glas (prirodan).
- **Pamet:** NIM `nemotron-super-49b` (reason worker) — tumači komande i odgovara.

## Arhitektura (Komponenta A + C)
- `jarvis_voice.py` — VoiceOut (TTS) + Ear (ASR) + VoiceDaemon (wake-word petlja "Hey JARVIS").
- `CORE/orchestrator.py` — dodan `voice` worker (`speak()` / `listen()`), delegira u `jarvis_voice`.
- `server.py` — endpoint `/api/voice` (start / stop / status / say / listen).
- `dashboard.html` — kartica "JARVIS GLAS — NVIDIA NeMo" s dugmadima.

## Kako upaliti glas
1. Otvori `http://127.0.0.1:8765` (JARVIS dashboard).
2. Scroll do kartice "JARVIS GLAS — NVIDIA NeMo".
3. Klikni **▶ POKRENI GLAS**.
4. Reci: **"Hej Džarvis"** pa komandu, npr:
   - "Hej Džarvis, status" → pročita KPI fokus-projekta
   - "Hej Džarvis, scan" → pročita stanje diska
   - "Hej Džarvis, otvori YouTube" → otvara app
   - "Hej Džarvis, optimizuj" → traži savjet od NIM-a
   - bilo šta drugo → šalje NIM reason workeru na bosanski

Ili CLI:
```
python jarvis_voice.py            # starta daemon direktno
python -c "import jarvis_voice; d=jarvis_voice.get_daemon(); print(d.voice.speak('Zdravo', 'bs'))"
```

## VAŽNE NAPOMENE (pošteno)
- **NeMo ASR nema bosanski model.** Wake-word "Hey JARVIS" i komande rade
  NAJBOLJE na engleskom. Bosanski govor će biti slabo prepoznat (best-effort).
  Za bosanski IZLazni glas koristi se edge-tts (bs-BA) — taj je prirodan.
- **CPU-only box.** NeMo inference je spor: snimanje 4s + ASR obrada =
  komanda 3–30s prije odgovora. Funkcionalno, ali nije real-time.
- **Mikrofon** mora biti dostupan (sounddevice). Provjeri Windows privacy
  postavke za mikrofon za Python.

## Instalacija (jednom)
```
PY="...uv/python/cpython-3.11.15-windows-x86_64-none/python.exe"
PYTHONPATH= "$PY" -m pip install --break-system-packages "nemo_toolkit[asr]" edge-tts
```
(Ne koristi `[tts]` — vuče `pyopenjtalk` koji zahtijeva cmake/C compiler
i ne builda se na ovom Windows boxu. TTS ide preko edge-tts.)

## Status
- server.py: ✓ učitan, /api/voice radi
- orchestrator.py: ✓ 'voice' worker dodan
- dashboard.html: ✓ kartica dodana
- NeMo [asr]: instaliran (torch 2.13 + nemo)
- edge-tts: instaliran (bs-BA glas)
