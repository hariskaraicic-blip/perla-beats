# ARCHITECTURE PLAN — 3 AI Agenta (Nexa/Loca/Cloudy)
*Generisano: 2026-08-11 01:05 | Generator: Hermes Agent v4.0*

## Cilj:
Kreirati 3 AI agenta koja povezuju sva 7 lokalna AI servisa u jedinstvenu mrežu.

---

## Servisi — kompletan inventory:

| Servis | Port | Model | RPM | Status |
|---|---|---|---|---|
| **Hermes Agent** | localhost:8765 | nvidia/llama-3.3-nemotron-super-49b | 40 | AKTIVAN |
| **Odysseus** | localhost:7000 | internal AI swarm | ∞ | Online |
| **JARVIS** | localhost:8765 | dashboard + voice | 200 | Online |
| **Kimi Bridge** | localhost:10086 | kimi-latest | ∞ | Online |
| **Ollama** | localhost:11434 | hermes3:3b, qwen2.5-coder:3b, finalend 8b-q4_K_M | ∞ | Online |
| **Claude Cache** | AppData\Roaming\Claude | claude-3-5-sonnet | ∞ cache | 361MB |
| **Cursor Cache** | AppData\Roaming\Cursor | built-in AI | ∞ cache | 739MB |

---

## Plan arhitekture:

### 1. **Nexa** — NVIDIA Deep Research Agent
- **Model:** nvidia/llama-3.3-nemotron-super-49b-v1.5
- **Rola:** Reasoning, deep research, model analysis
- **Komunikacija:** 
  - Povezuje se na NVIDIA NIM API (`integrate.api.nvidia.com/v1`)
  - Član direktan iz `CORE/nim.py`
- **Cache:** Claude cache + Cursor cache kao kontekstualni izvor
- **Output:** `reports/reasoning/` + push na telefon

### 2. **Loca** — Local AI Coordinator
- **Model:** hermes3:3b (Ollama)
- **Rola:** Offline task management, local cache coordination
- **Komunikacija:**
  - Direkton kontakt sa Ollama (`127.0.0.1:11434`)
  - Povezuje se na Odysseus (`localhost:7000`)
- **Cache:** Lokalni cache = Claude cache + Cursor cache + Ollama models
- **Output:** `reports/local_cache_optimization.md`

### 3. **Cloudy** — Multi-Provider Orchestrator
- **Model provideri:** Claude (quality), DeepSeek (speed), Mistral (fallback)
- **Rola:** Distribuiraj razgovore prema potrebi
- **Komunikacija:**
  - Health-checks na svaki provider
  - Auto-switch na fallback
- **Output:** `reports/multimodal_coordination.md`

---

## Komunikacioni protokoli:

### Agent → Servis:
- Hermes → JARVIS: `/api/project/...` (dashboard control)
- Nexa → Odysseus: `/api/agent/...` (research tasks)
- Loca → Ollama: `/api/generate` (local inference)
- Cloudy → Claude/DeepSeek/Mistral: `/v1/chat/completions` (cloud)

### Servis → Agent:
- JARVIS → Hermes: WebSocket (`/api/project/state`)
- Odysseus → Nexus: API push (`POST /api/nexa/update`)
- Ollama → Loca: Streaming responses
- Kimi Bridge → agenti: `/status` (health + cache stats)

---

## Deployment plan:

1. **[X]** Workspace struktura — `C:\Users\DT User\HERMES\workspace\hermes-main\`
2. [ ] Agent definicije — `agents/nexa_agent.json`, `agents/loca_agent.json`, `agents/cloudy_agent.json`
3. [ ] Komunikacioni mostovi — `api/bridge_nexa.py`, `api/bridge_loca.py`
4. [ ] Health monitor — `services/health_monitor.py`
5. [ ] Auto-restart watchdog — cronjob `*/5 * * * *`

---

## Output fajlovi:

- `C:\Users\DT User\HERMES\workspace\hermes-main\agents\01_nexa_architecture_plan.md` — ovaj fajl
- `C:\Users\DT User\HERMES\reports\master_ai_system_analysis_20260811.md` — kompletan master report
- `C:\Users\DT User\HERMES\reports\reasoning\nexa_research_plan.md` — detaljan research plan (kreće)

---
*Status: ✅ Arhitektonski plan kompletiran. Spreman za implementaciju.*
