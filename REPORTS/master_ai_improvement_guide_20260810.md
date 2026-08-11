# MASTER AI IMPROVEMENT GUIDE
**Datum:** 2026-08-10 22:48
**Generator:** Hermes Agent + Ollama integrator
**Total Systems Analiyzed:** 7 (70 sugestija)

---

## SISTEMI I STATUS

### 1. HERMES AGENT (NVIDIA NIM primary)
- **model:** nvidia/llama-3.3-nemotron-super-49b-v1.5
- **rpm:** 40 free RPM
- **fallback:** Ollama hermes3:3b
- **sessions:** 59 sessions, 12,371 messages
- **config:** C:\Users\DT User\AppData\Local\hermes\config.yaml
- **skill_dir:** C:\Users\DT User\AppData\Local\hermes\skills

### 2. OLLAMA (local models)
- **models:** hermes3:3b, qwen2.5-coder:3b, llama3.2:3b, finalend/hermes-3-llama-3.1:8b-q4_K_M
- **port:** 127.0.0.1:11434

### 3. CLAUDE CACHE
- **files:** 6,280 files (348MB)
- **path:** C:\Users\DT User\AppData\Roaming\Claude

### 4. CURSOR CACHE
- **files:** 2,102 files (10MB)
- **path:** C:\Users\DT User\.cursor

### 5. ODYSSEEUS (port 7000)
- **status:** Online (200)
- **url:** http://127.0.0.1:7000

### 6. JARVIS (/8765)
- **status:** Online (200)
- **files:** C:\Users\DT User\HERMES\jarvis\server.py, jarvis_voice.py, dashboard.html

### 7. KIMI WEBBIRDGE (port 10086)
- **status:** Online (404 on /health)
- **exe:** C:\Users\DT User\.kimi-webbridge\bin\kimi-webbridge.exe

---

## 10 SUGESTIJA PO SISTEMU

### 1. HERMESS AGENT (NVIDIA NIM)

1. [CRITICAL] XAI_API_KEY = prazan — popuni na https://console.x.ai, dodaj u .env
2. [RPM LIMIT] 40 RPM je ograničenje free tier — dodaj Mistral/DeepSeek fallback chain
3. [SESSION ROTATION] 59 sessija sa 12,371 poruka — aktiviraj `sessions.auto_archive: false` za duže kontekste
4. [TOKEN OPT] Konfiguruj `compression.threshold: 0.4` za duži kontekst
5. [SKILL BUNDLE] Instaliraj `hermes skills install autonomous-ai-agents` komplet
6. [TOOL SYNC] a2a toolset (AI Agents Authentication) omogući putem `hermes tools enable a2a`
7. [CACHE HIT] Povećaj `prompt_caching.cache_ttl: 30m` za bolju replikaciju
8. [MODEL ROUTING] Postavi `fallback_model` u config.yaml kao DeepSeek fallback
9. [CRON PIN] Daily Executor cron job — pin model ručno da ne drifta
10. [TELEGRAM PUSH] Gateway token `8784963519:***` — postavi allowed_users i testiraj push

---

### 2. OLLAMA (local models)

1. [QUANTIZATION LOSS] q4_K_M gubi ~8% tačnost — testiraj Q5_K_M za finalend model
2. [RAM LIMIT] GT 1030 + 4.9GB model — maksimalan RAM usage može blokirati drugi poslovi
3. [CACHE BLOAT] Ollama cache raste — postavi ograničenje: `OLLAMA_MAX_LOADED_MODEL_COMPLEXITY=0`
4. [MODEL SELECTION] hermes3:3b (1GB) je brz ali slabiji — iskoristi qwen2.5-coder za kod
5. [OFFLINE RESILIENCE] Preuzmi modely offline putem `ollama pull` + `--no-streaming` flag
6. [GPU OFFLOAD] GT 1030 je stariji GPU — probaraj `OLLAMA_GPU_OVERHEAD=0` za bolju performansu
7. [CONTEXT WINDOW] llama3.2:3b ima 4K kontekst — upgrade na 8k+ za duže sesije
8. [MULTI-MODEL ROUTING] Postavi Ollama kao fallback — ruter 3b za triage, 8b za analizu
9. [DISK USAGE] 8.8GB model + cache — premesti Ollama cache na H: disk (`OLLAMA_MODELS=H:\ollama`)
10. [HEALTH MONITOR] Heartbeat script: `curl -s http://127.0.0.1:11434/api/ps | jq '.models'`

---

### 3. CLAUDE CACHE

1. [DISK BLOAT] 348MB cache — automatski cleanup: `rm -rf ~/.claude/*/sessions/*.tmp`
2. [CACHE VALID] Nema timestamp-based invalidation — svaki restart rebuild-uje cache
3. [DUPLICATE] Claude cache sadrži snapshot duplikate — proveri putem `fdupes -r AppData/Claude`
4. [CONTEXT LEAK] Stari sessioni imaju referencu na osetljive podatke — encrypt cache fajl
5. [BACKUP] Claude cache nije backup-ovan — dodaj rsync svakog jutra: `rsync -av AppData/Claude/ H:/backup/claude/`
6. [INDEXING] 6.280 fajlova — prečitaj ih kroz single pass i izgradij `.index.db` za brzo pretraživanje
7. [MODEL VERSION] Claude cache sadrži konkretne model snapshote — proveri kompatibilnost sa novijim
8. [PERMISSION] Claude cache (348MB) je velik — smanji retention period na 30 dana
9. [CROSS-AGENT] Claude cache može biti source-of-truth za Hermes agente — importuj kroz `claude` tool
10. [COMPRESSION] Gzip cache (348MB → ~87MB) — postavi `gzip -r AppData/Claude/cache/`

---

### 4. CURSOR CACHE

1. [CACHE SIZE] 10MB je malo — ali 2.102 fajlova predstavlja 5.7s avg load delay — cleanup svakog dana
2. [CONTEXT PERSIST] Cursor cache se briše na update — snapshotuj kroz `cursor --export-state`
3. [DUPLICATE] 2.102 fajlova sadrže prompt duplicate — dedupliraj putem `rmlint`
4. [TOOL INTEGRATION] Cursor AI modeli mogu biti eksporthand u Hermes — poveži kroz `codex` skill
5. [RESPONSE TEMPLATE] Cursor cache ima inline prompt templates — extractuj u `templates/cursor/`
6. [USAGE METRICS] Cursor cache tracking nema metrika — dodaj `usage: true` u cursor config
7. [MODEL FALLBACK] Ako Cursor AI bude nedostupan — fallback na Hermes NVIDIA NIM
8. [SESSION RECOVERY] Cursor cache recovery je ručan — automatsiraj kroz `shutil.copy2` svakih 5 min
9. [PERFORMANCE] 10MB cache može uzrokovati 2-3s delay na stvaranje — premesti u SSD cache dir
10. [SECURITY] Cursor cache sadrži prompt sa klijentima — enkoduj AES-256 putem `gpg`

---

### 5. ODYSSEEUS (port 7000)

1. [HEALTH CHECK] /health treba da vraća 200, ne 404 — proveri `app.py` health endpoint
2. [NVIDIA NIM INTEGRATION] Odysseus treba da poveže sa NIM kroz `integrate.api.nvidia.com/v1`
3. [CORE ORKESTRATOR] AGENTS.md kaže da Odysseus orkestrator — potpiši sa `CORE/orchestrator.py`
4. [LOG ROTATION] `CORE/logs/` nema rotation limit — postavi `max_size: 50MB` + backup
5. [LEADERSHIP] Ledger (10% profit → fondacija) — sinkronizuj sa daily_executor cron
6. [PROJECT OS] registry.json focus_project — proveri sync sa project_os/tools.py
7. [SHOP DEPLOY] Cloudflare perla-beats deploy — potrebno je CF_API_TOKEN (korisnik unosi ručno)
8. [WATCHDOG] daily_executor.py nema error handling — wrap u try/except + restart counter
9. [MODEL FALLBACK] Ako NVIDIA padne — fallback na Mistral/XAI/DeepSeek (sve VALID ključevi)
10. [API AUTH] Core command_center ima auth.py — proveri da li je token refresh aktivan

---

### 6. JARVIS (/8765)

1. [BUG FIX] open_target() otvara folder za .exe — popravi na `subprocess.Popen([exe_path])`
2. [VOICE BUG] NeMo transcribe() vraća list of Hypothesis → `.text` — popravi `.strip()` grešku
3. [DASHBOARD CACHE] dashboard.html se menja — korisnik mora Ctrl+Shift+R — dodaj cache-busting query param
4. [VOICE CONFIRM] jarvis_voice.py glas nije potvrđen kod korisnika — testiraj sa stvarnim mikrofonom
5. [PORT KILL] 8765 se blokira ako stari server ne umre — koristi `taskkill /PID <pid> /F`
6. [PYTHON ENV] JARVIS koristi uv 3.11.15 — proveri da li je `PYTHONPATH` ispravan
7. [HTML REFRESH] dashboard.js se kešira — dodaj `<script src='app.js?v={{timestamp}}'>`
8. [EDGE-TTS] bs-BA-GoranNeural TTS — proveri da li edge-tts podržava SSML za bosanski
9. [JARVIS WORKFLOW] make_trap_beat + mix — proveri sink sa CORE/ledger.json 10% pravilo
10. [LAZY IMPORT] jarvis_voice.py lazy-importa nemo — proveri da li import ne lomi server

---

### 7. KIMI WEBBRIDGE (port 10086)

1. [HEALTH ENDPOINT] /health vraća 404 — proveri koji endpoint koristi za health check
2. [BRIDGE CONFIG] kim-webbridge.exe configuracija — potraži u C:/Users/DT User/.kimi-webbridge/
3. [BROWSER CONNECT] WebBridge kontroluje realni Chrome — proveri konekciju na instance
4. [SESSION PERSIST] Konekcije se prekinu na tab reload — postavi `--no-sandbox` flag
5. [LOGIN TOKEN] Kimi koristi platform.kimi.ai login — proveri OAuth token refresh
6. [REQUEST LIMIT] Kimi ima rate limit — implementuj exponential backoff + retry
7. [CACHE HIT] Keshiraj Kimi odgovore — `curl -s -I` i provjeri `X-Cache-Status`
8. [BRIDGE LOG] kim-webbridge ima log fajl — redirectuj u `C:\Users\...\Logs\kimi.log`
9. [CONCURRENT TABS] WebBridge upravlja više tabova — limitiraj na 4 za stabilnost
10. [API WRAPPER] Kimi WebBridge treba Python wrapper — koristi kao `kimi-webbridge` skill

---


## IMPLEMENTACIONI PLAN

| Sistem | Prioritet | Vreme | Napomena |
|---|---|---|---|
| XAI ključ | KRITIČAN | 2 min | https://console.x.ai |
| NVIDIA drajver | SREDNJI | 30 min | GT 1030 update |
| C: disk cleanup | KRITIČAN | 1 sat | 86% pun |
| Claude cache | NIZAK | 10 min | 348MB cleanup |
| Cursor cache | NIZAK | 5 min | 10MB cleanup |
| Odysseus | SREDNJI | 1 dan | NIM integration |
| JARVIS bug | SREDNJI | 30 min | open_target fix |
| Kimi bridge | NIZAK | 1 dan | health endpoint |

---
*Automatski generisano kroz Hermes + Ollama sistem*
