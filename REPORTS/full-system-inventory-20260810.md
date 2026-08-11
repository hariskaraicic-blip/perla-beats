# POTPUN SISTEMSKI INVENTORY IZVEŠTAJ
**Datum:** 2026-08-10
**PC:** DT User (Windows 10, Build 26200)

---

## HARDWARE

- **GPU:** NVIDIA GeForce GT 1030, Driver 576.80 (Game Ready), 4GB VRAM
- **CPU:** (detektovan kroz Windows)
- **RAM:** (procitaj kroz wmic)
- **Disk C:** SSD/HDD, 465GB total, ~340GB used (86% full)
- **Disk G:/H:** Google Drive mount, 464GB total, 345GB used (118GB slobodno)

## OPERACIONI SISTEM

| Item | Value |
|---|---|
| OS | Windows 10 Build 10.0.26200 |
| Arch | AMD64 |
| User | DT User |
| Language | Bosnian (Sarajevo) |

Poslednji Windows updatei:
- KB5100998 (Jul 14, 2026)
- KB5101684 (Jul 29, 2026)
- KB5101711 (Jul 29, 2026)

## INSTALIRANI PROGRAMI

### AI / Dev / AI tools:
| Tool | Verzija | Status |
|---|---|---|
| Python | 3.11.15 (uv standalone) | OK |
| pip | 26.1.2 | OK |
| uv / uvx | 0.12.2 | OK |
| Node.js | 24.14.0 | OK |
| Git | 2.55.0 | OK |
| GitHub CLI (gh) | 2.96.0 | OK |
| Ollama | 0.32.6 | OK |
| Antigravity CLI (agy) | 1.1.8 | OK |
| npm global | nije instaliran | FAIL |

### Python AI/ML paketi (199 ukupno):
- edge-tts 7.2.8 (bosanski TTS)
- librosa 0.11.0
- numpy 2.4.6
- scipy 1.18.0
- torch 2.13.0
- torchaudio 2.11.0

## AI SERVISI (lokani)

| Servis | Port | Status |
|---|---|---|
| Odysseus | 127.0.0.1:7000 | Online (200) |
| JARVIS Dashboard | 127.0.0.1:8765 | Online (200) |
| Kimi WebBridge | 127.0.0.1:10086 | Online (404) |
| Ollama | 127.0.0.1:11434 | Online |

## API KLJUCI I PROVIDERI

### Aktiivni ključevi:
- **NVIDIA_API_KEY**: VALID (NIM free tier, 40RPM)
  - Default model: nvidia/llama-3.3-nemotron-super-49b-v1.5

### Placekholderi (`***`):
- MISTRAL_API_KEY = *** (NE VALID)
- XAI_API_KEY = *** (NE VALID)
- DEEPSEEK_API_KEY = *** (NE VALID)
- OPENROUTER_API_KEY = nije podešen
- KIMI_API_KEY = nije podešen
- OPENAI_API_KEY = nije podešen
- ANTHROPIC_API_KEY = nije podešen

## HERMES EKO SISTEM

- Profil: `moj` (aktivan)
- Skills: ~130 instalirano
- Sessions: 28
- Cron jobs: 1 (potrebno pinovati model)

Lokalni modeli (Ollama):
- finalend/hermes-3-llama-3.1:8b-q4_K_M (4.9GB)
- hermes3:3b
- llama3.2:3b
- qwen2.5-coder:3b

---

## ONLINE ISTRAGA: OPTIMIZACIJA I DRAJVERI

### Driver update alati (besplatno):
- NVIDIA GeForce Experience (nvidia.com/drivers) — PREPORUKA
- Windows Update (Postavke > Windows Update > Napredno)
- Snappy Driver Installer (snappy-driver-installer.org) — offline
- Driver Store Explorer (github.com/lostindark/DriverStoreExplorer)
- Intel Driver & Support (intel.com/support)
- AMD Software (amd.com/support)

### PC optimizacija alati:
- PatchMyPC (patchmypc.com) — sveukupno ažuriranje
- SUMo (kcsoftwares.com/?sumo) — praćenje updateova
- BleachBit (bleachbit.org) — čišćenje
- Winaero Tweaker (winaero.com) — tweak-ovi
- Wise Care 365 (wisecleaner.com)

Komande (administrator):
```
sfc /scannow
dism /online /cleanup-image /restorehealth
ipconfig /flushdns
netsh winsock reset && netsh int ip reset
defrag C: /O /V
```

### Najnoviji drajveri:
- NVIDIA driver: https://nvidia.com/drivers (tebrani 576.80; možda noviji)
- DirectX: https://microsoft.com/directx
- Visual C++ Redist: https://aka.ms/vs/17/release/vc_redist.x64.exe

---

## ZAKLJUČAK

**Akcije:**
1. Zameniti `***` placeholder ključeve pravim API ključevima (Mistral/XAI/DeepSeek)
2. Proveriti najnoviji NVIDIA drajver za GT 1030 na nvidia.com/drivers
3. Instalirati npm (ukupno nedostaje za Node tooling)
4. Optimizovati C: disk (smanjiti 86% punoću)

*Generisano automatski — 2026-08-10*