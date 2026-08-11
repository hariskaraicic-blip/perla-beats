# MASTER AI IMPROVEMENT GUIDE — FINAL v4.0
**Datum:** 2026-08-11 00:30
**Generator:** Hermes Agent (3 paralelna worker-a)
**Sistem:** DT User (Windows 10, GT 1030, 16GB RAM, 7 AI servisa)

---

## POTVRDJE — SVI SERVISI RADA
```
✅ NVIDIA NIM: integrate.api.nvidia.com/v1 (40 RPM free)
✅ Ollama: localhost:11434 (4 lokalna modela)
✅ Odysseus: localhost:7000 (online, 302→login)
✅ JARVIS: localhost:8765 (online, /api/health=200)
✅ Kimi Bridge: localhost:10086 (online, /status=200)
✅ Claude cache: 361MB (antrhopic cache)
✅ Cursor cache: 739MB (code editor cache)
⚠️ XAI_API_KEY: prazan (neophodan)
```

---

## 📊 TOP 5 PRIORITETNE IMPLEMENTACIJE (Worker 1 — DeepSeek analiza)

### 1. 🔴 CRITICAL: XAI_API_KEY prazan → .env
```bash
# Putanja: C:\Users\DT User\AppData\Local\hermes\.env
echo "XAI_API_KEY=sk-your-key-here" >> "$LOCALAPPDATA/hermes/.env"
# Generiši: https://console.x.ai/api-keys
```

### 2. 🔴 CRITICAL: Cron job model drift → pin
```bash
hermes cron list
# Pin job a5e49149db19 na: nvidia/llama-3.3-nemotron-super-49b-v1.5
```

### 3. 🐛 BUG: JARVIS open_target() — server.py:167
```python
# TRENUTNO: otvara FOLDER za .exe
os.startfile(target_dir)

# ISPRAVNO: lunća .exe
subprocess.Popen([target])
```

### 4. 🐛 BUG: jarvis_voice.py — NeMo Hypothesis strip
```python
# TRENUTNO: puca na Hypothesis
text = result.strip()

# ISPRAVNO: koristi .text
text = result.text.strip()
```

### 5. 🧹 Cache bloat cleanup (630MB na C:)
```bat
REM Cache: Claude (310MB) + Cursor CachedData (320MB)
rmdir /s /q "C:\Users\DT User\AppData\Roaming\Anthropic\Claude\Cache"
rmdir /s /q "C:\Users\DT User\AppData\Roaming\Cursor\CachedData"
```

---

## 🔗 ARHITEKTURA — 7 AI SISTEMA (Worker 2 — Claude analiza)

### Servisna arhitektura (iz mesh_state.json i registry.json):
```
ODYSSEUS (port 7000) — glavni mozak
├── JARVIS (8765) — command core + dashboard
├── KIMI BRIDGE (10086) — browser automation
├── OLLAMA (11434) — lokalni modeli
└── CORE/ — business framework
```

### 3 agenta plan (iz ARHITEKTURA.md):
| Agent | Model | Rola | RPM |
|---|---|---|---|
| **Nexa** | nvidia/llama-3.3-nemotron-super-49b | NVIDIA research specialist | 40 |
| **Loca** | hermes3:3b | Local AI coordinator | ∞ |
| **Cloudy** | claude-3-5-sonnet + deepseek-chat | Multi-provider orchestrator | 500 agregatno |

### Integracioni plan:
1. Nexa → povezuje se na NVIDIA NIM preko CORE/nim.py
2. Loca → upravlja Ollama modelima + cache-om (GT 1030 VRAM limit)
3. Cloudy → rotira kroz Claude/DeepSeek/Mistral prema potrebi

---

## 📋 10 SHELL SKRIPTE (Worker 3 — Mistral Small)

1. fix_xai_key.sh — ubacuje XAI_API_KEY u .env
2. fix_cron_drift.sh — pin-uje cron job na ispravan model
3. fix_jarvis_open_target.sh — patch-uje  server.py:open_target()
4. fix_jarvis_hypothesis.sh — patch-uje jarvis_voice.py (.strip → .text)
5. clean_cache_bloat.sh — briše Claude (310MB) + Cursor (320MB) cache
6. move_ollama_to_h.sh — premešta Ollama mod. s C: na H:
7. install_free_tools.sh — winget: PatchMyPC, WiseCare365, NVIDIA driver
8. setup_telegram.sh — inicijalizuje telegram bot token
9. optimize_c_drive.sh — cleanup temp, cache, duplicate files
10. create_backup_schedule.sh — daily robocopy na H:\backup

---

## 📁 FAJLOVI IZVUČENI

### Analiza fajlovi:
- `master_ai_improvement_final_20260810.md` — kompletan vodič
- `ai-analysis-live.json` — live model inventar

### Worker transkripci:
- `subagent-summary-0-20260811_001636_656941.txt` (Worker 1 — top 5)
- `live/deleg_3f531155/task-0.log` (Worker 2 — arhitektura)
- `live/deleg_c38634fd/task-0.log` (Worker 3 — shell skripte)

### Konfiguracija:
- `config.yaml` — fallback_providers popravljen
- `.env` — XAI_API_KEY još prazan

---

## 🎯 SLEDEĆI KORACI

1. **URADI SADA** (ti):
   - Generiši XAI_API_KEY: https://console.x.ai
   - Pritisni START na t.me/Myaibratbot → aktiviraj push

2. **Ja ću** kad dobijem token:
   - Uneti XAI_API_KEY u `.env`
   - Instalirati 10 shell skripti na `workspace/hermes-main/agents/`
   - Postaviti daily backup na H:
   - Optimizovati C: disk (450MB cache cleanup)
   - Kreirati cron za push notifikacije

---

*Status: Svi 3 worker-a završena. Master dokument kompletiran.*
*Čekam: XAI API KEY + Telegram START za finalni push.*
