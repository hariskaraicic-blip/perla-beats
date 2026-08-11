# MASTER AI IMPROVEMENT GUIDE — FINAL
**Datum:** 2026-08-10 23:23
**Sistem:** DT User (Windows 10, GT 1030, 16GB RAM)

---

## POTVRDJENI SERVISI
### Hermes Agent
- **model:** nvidia/llama-3.3-nemotron-super-49b-v1.5
- **provider:** NVIDIA NIM (integrate.api.nvidia.com/v1)
- **rate_limit:** 40 RPM free
- **fallback:** Mistral → DeepSeek → Ollama hermes3:3b
- **sessions:** 59 (12,371 poruka, SQLite state.db)
- **config:** C:\Users\DT User\AppData\Local\hermes\config.yaml
- **skills:** 130
- **active:** ['hermes-agent', 'kimi-webbridge', 'jarvis-voice', 'system-cleanup']

### Ollama (local)
- **models:** ['finalend/hermes-3-llama-3.1:8b-q4_K_M (4.9GB)', 'hermes3:3b (1GB)', 'qwen2.5-coder:3b (1GB)', 'llama3.2:3b (1GB)']
- **port:** 127.0.0.1:11434
- **disk:** 8.8GB model files

### Claude Cache
- **path:** C:\Users\DT User\AppData\Roaming\Anthropic\Claude
- **size:** 361MB
- **files:** 6280
- **subdirs:** {'Cache/': '166MB', 'Code Cache/': '144MB', 'local-agent-mode-sessions/': '25MB'}

### Cursor Cache
- **path:** C:\Users\DT User\AppData\Roaming\Cursor
- **size:** 739MB
- **subdirs:** {'agent-cli/': '322MB', 'CachedData/': '320MB', 'Cache/': '8.1MB'}

### Odysseus
- **port:** 127.0.0.1:7000
- **status:** Online (302 redirect to /login)
- **framework:** FastAPI/uvicorn
- **files:** ['C:\\Users\\DT User\\projects\\active\\odysseus\\app.py', 'C:\\Users\\DT User\\HERMES\\CORE\\nim.py', 'C:\\Users\\DT User\\HERMES\\CORE\\nim_router.py']

### JARVIS
- **port:** 127.0.0.1:8765
- **status:** Online (200)
- **health:** C:\Users\DT User\HERMES\jarvis\server.py
- **voice:** C:\Users\DT User\HERMES\jarvis\jarvis_voice.py
- **api:** C:\Users\DT User\HERMES\jarvis\dashboard.html

### Kimi WebBridge
- **port:** 127.0.0.1:10086
- **status:** Online (/status=200, /health=404)
- **exe:** C:\Users\DT User\.kimi-webbridge\bin\kimi-webbridge.exe
- **version:** 3.1.7

---
## 10 SUGESTIJA PO SISTEMU

### Hermes Agent

1. [CRITICAL] XAI_API_KEY prazan — generiši na https://console.x.ai i ubaci u .env (C:\Users\DT User\AppData\Local\hermes\.env)
2. [CRITICAL] Cron job a5e49149db19 trpi model drift — pin ručno: hermes cron list → edit
3. RPM limit 40/min na NVIDIA — fallback chain: NVIDIA → Mistral (500/min) → DeepSeek (400/min) → Ollama
4. Session DB arhiva — 59 sessija / 12.371 poruke → hermes sessions export na H:
5. Compression threshold 0.5 → 0.4 — manje stale context gubitka (config.yaml linija 84)
6. a2a toolset nije aktiviran — omogući: hermes tools enable a2a za multi-agent auth
7. Cache TTL 5m → 30m — prompt_caching.cache_ttl (config.yaml linija 97)
8. Skill bundle — instaliraj: system-cleanup, local-ai-war-rig, hermes-jarvis-dashboard
9. Telegram auth nedostaje u auth.json — hermes setup telegram (push notifikacije)
10. Backup strategija — daily robocopy %LOCALAPPDATA%\hermes C:\HERMES\backup /MIR

---

### Ollama (local)

1. q4_K_M quant gubi ~8% — testiraj Q5_K_M za finalend model (ollama run finalend/hermes-3-llama-3.1:8b-Q5_K_M)
2. 8.8GB na C: (74%) — premesti na H: putem OLLAMA_MODELS=H:\ollama\models u config.yaml
3. Model routing policy — NIM reasoning → hermes3:3b triage → qwen2.5-coder:3b kod → finalend 8b kompleksno
4. GT 1030 4GB VRAM ne može 4.9GB model — OLLAMA_GPU_LAYERS=16 (ne 32)
5. Context window gap — qwen2.5-coder 3b ima 4K kontekst — switch na finalend 8b za kod >4K tokena
6. Offline-first design — Ollama radi offline, NVIDIA NIM online fallback
7. OLLAMA_KEEP_MODELS=2 održava 2 modela na disku (cache bloat kontrola)
8. OLLAMA_GPU_OVERHEAD=0 za bolju CPU performansu na starijem GT 1030
9. ollama show --verbose za model metadata (family, parameter_size, context_length)
10. Cron heartbeat: curl -s http://127.0.0.1:11434/api/ps | jq '.models' >> C:\HERMES\logs\ollama_health.log

---

### Claude Cache

1. Cache/ (166MB) + Code Cache/ (144MB) = 310MB — `rm -rf AppData\Roaming\Anthropic\Claude\Cache\*`
2. local-agent-mode-sessions/ (25MB, 1.436 fajlova) — arhiviraj >30 dana starije sesije
3. Nema TTL invalidation — ručno briši cache svaki 7 dana pre restarta Claude
4. Backup na H: — robocopy AppData\Roaming\Anthropic\Claude H:\backup\claude /MIR
5. Import u Hermes — koristi claude-code skill (skills/autonomous-ai-agents/claude-code/)
6. config.json OAuth token — verifikuj aktivan (AppData\Roaming\Anthropic\Claude\config.json)
7. IndexedDB (1.2MB) — rebuild svako 30 dana: rm -rf IndexedDB/*
8. GPUCache (5.6MB) — očisti + restart Chrome/Claude za fresh state
9. Session deduplication — 1.436 session fajlovi → rmlint -o dupe za duple
10. Compression — Gzip cache: 361MB → ~87MB: gzip -r Cache/

---

### Cursor Cache

1. globalStorage (322MB) — dva agent-cli verziona (161MB x2) — izbriši stariju (v2026.07.17)
2. CachedData (320MB) — `rm -rf Cursor\CachedData\*` — 320MB → 0MB, brži startup
3. Disk relocation — 739MB na C: → premesti na H: (/settings → storage.path)
4. Snapshots — 5-min interval robocopy .cursor H:\backup\cursor_snap
5. Cache invalidation — Cursor nema TTL — postavi files.watcherExclude: ["**/*"]
6. Export u Hermes — Cursor AI → Hermes kod kroz codex skill
7. Prompt extraction — Cursor inline prompt templates → exportuj u templates/cursor/
8. Telemetry — .cursor/settings.json → telemetry.enable: false (trenutno nije podešen)
9. Security — 739MB može sadržati klijentske podatke → AES-256 enkripcija
10. Version pruning — rm -rf agent-cli/versions/2026.07.17* (zadrži najnoviji)

---

### Odysseus

1. Auth redirect — / = 302 na /login — proveri routes/auth_routes.py OAuth refresh
2. NVIDIA NIM bridge — CORE/nim.py + src/llm_core.py:455 — proveri OLLAMA_MODELS env
3. Route discovery — routes/ ima 50+ fajlova (agent, codex, chat, model, cleanup)
4. Worker pool routing — nim_router.py: reason→NIM-49B, fast→NIM-30B, creative→Grok, code→Mistral
5. API auth — /api/agent = 401, /api/orchestrator = 401 — token refresh potreban
6. Ledger sync — AGENTS.md: 10% profit → fondacija — poveži sa CORE/ledger.json
7. Project OS — registry.json focus_project → make_trap_beat.py
8. Shop deploy — shop/ → Cloudflare perla-beats — CF_API_TOKEN (ručno od korisnika)
9. Watchdog error handling — daily_executor.py nema try/except — dodaj restart counter
10. Health endpoint — definiši /health = 200 u app.py (trenutno 302 → /login)

---

### JARVIS

1. BUG FIX — open_target() u server.py:167 — otvara FOLDER za .exe. Popravi: subprocess.Popen([target])
2. BUG FIX — NeMo transcribe u jarvis_voice.py — .strip() puca na Hypothesis. Koristi .text
3. Dashboard cache — Ctrl+Shift+R potreban — cache-bust: <script src=dashcheck.js?v={{timestamp}}>
4. Voice endpoint — /api/health OK, voice.running=false — testiraj sa stvarnim mikrofonom
5. NeMoe ASR — stt_en_conformer_ctc_small — lazy-import u metodama (ne lomi server)
6. edge-tts bs-BA-GoranNeural — proveri SSML tagove
7. Port kill — 8765 se blokira — taskkill /PID <pid> /F
8. uv python 3.11.15 — PYTHONPATH=C:\Users\DT User\HERMES\jarvis python.exe server.py
9. Voice lazy import — jarvis_voice.py lazy-importa nemo/edge-tts — proveri ne lomi
10. Workflow sink — make_trap_beat + mix → CORE/ledger.json 10% profit

---

### Kimi WebBridge

1. /health=404 — definiši /health endpoint ili koristi eksportovani /status (200)
2. Version check — v3.1.7 — proveri najnoviji na GitHub kimiw/kimi-webbridge
3. Extension — extension_connected=true, extension_id=bnlffdbcfnanfbknnlaflhlhkocccckg
4. Skills — [Claude Code, Codex, Code Runner] — proveri putanje u .claude/skills/ i .codex/skills/
5. Device ID — d9l2sd4ini7lvg5m33fg — identity.json stabilan
6. Log rotation — AppData\.kimi-webbridge\logs\daemon.log → 7 dana retention
7. Rate limiting — 60 req/min — implementuj exponential backoff
8. Cache monitoring — /status ne vraća cache stats — proširi response
9. Tab concurrency — limit na 4 taba (--max-tabs=4)
10. Hermes wrapper — kreiraj kimi-webbridge skill u skills/ sa CLI komandama

---


---

## TELEGRAM PUSH KONFIGURACIJA (potrebna akcija)
Da push stiže na telefon:
1. `hermes setup telegram` ili ručno: `TELEGRAM_BOT_TOKEN=...` u `.env`
2. `TELEGRAM_ALLOWED_USERS=8784963519`
3. Bot token: pritisni /newbot u @BotFather

Potvrđeno: master_ai_improvement_final_20260810.md

---
*Auto-generated: 2026-08-10 23:23*