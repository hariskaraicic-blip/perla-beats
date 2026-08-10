# WE DO CORE! — Arhitektura jedinstvenog sistema

**Brand:** We Do Core! · **Krovni identitet:** We Do Care! (ATLANTIDA HExHe_01 Inc)
**Agent:** HexHe 1 (beta) — glasovna aktivacija
**Osnivači:** Emir Perla (co-dev) + Hermes (AI orchestrator)
**Princip:** zero-cost · 10% profita fondaciji · memorija = kapital rasta · puna odgovornost 0→100
**Datum:** 08.08.2026 · Verzija: 1.0

---

## Zašto "Core"

Do sada je bilo **šest odvojenih stvari** koje se ne poznaju međusobno: Odysseus, JARVIS, Kimi, Ollama, Hermes i telefon. Svaka ima svoj port, svoj config, svoje stanje. Kad jedna padne, druge ne znaju. Kad nešto uradiš u jednoj, druge ne vide.

**We Do Core!** je jedno jezgro koje ih drži zajedno — jedan ulaz, jedno stanje, jedan ledger.

> **Care** = zašto radimo (10% fondaciji, ljudi na prvom mjestu)
> **Core** = kako radimo (jedno jezgro, sve povezano)

---

## 1. STVARNO STANJE (provjereno 08.08. 16:55)

### Servisi — svi UP ✅
| Servis | Port | Uloga | Odgovor |
|---|---|---|---|
| Odysseus | 7000 | lokalni AI core, "glavni mozak" | 302 |
| JARVIS | 8765 | dashboard, command core | 200 |
| Kimi WebBridge | 10086 | kontrola pravog browsera | 404 (živ) |
| Ollama | 11434 | lokalni LLM | 200 |

**Ollama modeli:** `llama3.2:3b` (2,0 GB) · `qwen2.5-coder:3b` (1,9 GB)

### Disk — usko grlo 🔴
```
C:  465G   415G zauzeto   51G slobodno   90%
G:  465G   418G zauzeto   48G slobodno   90%
H:  465G   418G zauzeto   48G slobodno   90%
```
G: i H: su Drive File Stream cache, ne pravi 5 TB cloud. **Sva tri diska su na 90%.**

### Hardver — tvrdi limit
**NVIDIA GeForce GT 1030, 4 GB** (potvrđeno u NVIDIA reportu). LLM do ~3B lokalno. Sve preko toga ide na cloud GPU ili ne ide.

### Imovina
- **39 skill kategorija** na disku
- **7 projekata** u `projects/active`: AIOS, atlas500, atlas-os, odysseus, OmniRoute, superpowers
- **HERMES/** — već organizovan HQ: ARCHIVE, CHECKLISTS, CONFIG, EXPORTS, KNOWLEDGE, MEMORY, PROMPTS, REPORTS, SCRIPTS, TEMPLATES, TOOLS, WORKFLOWS + MASTER_INDEX
- **`mesh_state.json`** — identitet i ledger već postoje
- **`boot_all.py` + `.vbs`** u Startupu — auto-start
- **961 fajl u karantinu** (570 MB) čeka odluku
- **5 beatova** u `Downloads/ComfyUI/`
- **Plan sa 50 načina monetizacije** (vraćeni fajlovi 1–4)

---

## 2. PROBLEM — zašto se sve raspada

| Simptom | Pravi uzrok |
|---|---|
| Servisi padaju bez upozorenja | Niko ne gleda health — nema watchdoga |
| Odysseus vraća 401 | Token postoji (`edc1f130`) ali nije proslijeđen |
| Kimi stalno DOWN | Nema auto-restarta kad umre |
| Isti posao radi se dvaput | Svaki agent ima svoju memoriju |
| Skenovi padaju | Hardkodirane putanje, venv se ne aktivira |
| Ne zna se šta je urađeno | 24 chata, nula strukturisanog stanja |
| Nema zarade | Nijedan sloj ne vodi do naplate |

Zajednički imenilac: **nema jedne tačke istine.**

---

## 3. ARHITEKTURA — 5 slojeva

```
┌─────────────────────────────────────────────────────┐
│  L5  INTERFACE — kako ulaziš                        │
│  JARVIS :8765 · Hermes CLI · telefon · glas         │
├─────────────────────────────────────────────────────┤
│  L4  CORE ★ NOVO — jedno jezgro                     │
│  core.py · state.json · health · router · ledger    │
├─────────────────────────────────────────────────────┤
│  L3  AGENTI — ko radi                               │
│  Odysseus · Ollama · Kimi · Claude/Codex · telefon  │
├─────────────────────────────────────────────────────┤
│  L2  SKILLS — šta znaju (39 kategorija)             │
├─────────────────────────────────────────────────────┤
│  L1  DATA — gdje živi                               │
│  C: rad · G: projekti · H: arhiva · memorija        │
└─────────────────────────────────────────────────────┘
```

**Sve prolazi kroz L4.** Nijedan sloj ne priča direktno s drugim.

### Struktura na disku
```
HERMES/CORE/
├─ core.py              motor: health, router, state
├─ state.json           JEDNA istina o sistemu
├─ registry.json        svi servisi, portovi, tokeni, restart komande
├─ ledger.json          rad → vrijednost → zarada → 10% fondaciji
├─ watchdog.py          svakih 5 min: provjeri, restartuj, zapiši
├─ router.py            zadatak → pravi agent (po cijeni i sposobnosti)
└─ logs/
```

### Routing — ko šta radi
| Zadatak | Ide na | Zašto |
|---|---|---|
| Kod, refaktor | qwen2.5-coder:3b | lokalno, besplatno |
| Tekst, stihovi | llama3.2:3b | lokalno, besplatno |
| Browser | Kimi :10086 | pravi browser, tvoje sesije |
| Fajlovi, disk | Hermes CLI | ima terminal |
| Teško rezonovanje | Hermes cloud | kad lokalno ne može |
| Ideje u hodu | telefon (Mistral) | 6th brain |
| Audio | ComfyUI (kvota) → FL Studio | GT 1030 ne može lokalno |

**Pravilo:** uvijek probaj lokalno prvo. Cloud samo kad lokalno padne.

---

## 4. IMPLEMENTACIJA — 4 faze

### FAZA 1 — Temelj (danas, ~1h)
1. `HERMES/CORE/` + `registry.json` sa sva 4 servisa
2. `core.py` — health-check svih portova u jednoj komandi
3. `state.json` — spoji `mesh_state.json` + `rig_state.json` + rezultate audita
4. `watchdog.py` kao cron svakih 5 min: mrtav servis → restart → log
5. **Riješi Odysseus 401** — ubaci token `edc1f130` u registry

**Rezultat:** `python core.py status` → istina o cijelom sistemu u 2 sekunde.

### FAZA 2 — Prostor (sutra, ~2h) 🔴 hitno
1. Pregledaj `duplicates_quarantine` (961 fajl, 570 MB) → obriši nakon tvog OK
2. Drive u **Stream** mod — oslobađa desetine GB
3. Ollama + dupli instaleri (~4 GB) → van
4. `_SYSTEM` 51 GB: **ti** pokreni robocopy u pravom cmd-u (sandbox ne piše na H:)
5. Cilj: **C: ispod 70%**

### FAZA 3 — Mozak (3–5 dana)
1. `router.py` — automatski izbor agenta
2. Zajednička memorija: svi agenti pišu u `CORE/state.json`
3. JARVIS dashboard čita iz Corea — live status, ne statična stranica
4. Wake-word za HexHe 1 (Whisper lokalno)
5. Telefon kao pravi 6th brain preko Corea

### FAZA 4 — Zarada (7–14 dana)
1. `ledger.json` aktivan — svaki rad se knjiži
2. Prve 3 stavke iz plana 50:
   - **AI beat pack** → Beatstars (5 beatova već postoji)
   - **FL template pack** → Gumroad
   - **Mastering servis** $5/track
3. Stripe payment link u JARVIS
4. Prvi prihod → **10% automatski u fondaciju**

---

## 5. ŠTA WE DO CORE! SADRŽI KAD SE SKLOPI

### Jezgro
Jedno stanje · jedan health-check · jedan router · jedan ledger · watchdog koji sam popravlja

### Agenti — 6 mozgova
Ti · Hermes · Odysseus · Ollama (2 modela) · Kimi WebBridge · telefon (Mistral)
+ orchestracija: Claude Code, Codex, OpenCode, computer-use

### Znanje
39 skill kategorija · 24 analizirana chata · HERMES HQ s 12 indeksiranih sekcija · `atlantida-hexhe-01-inc` (10 stubova, 100 pravila) · `agent-mesh`

### Podaci
C: radni prostor · G: projekti · H: arhiva · karantin duplikata · muzički katalog · vraćeni strateški plan

### Sigurnost
Defender CloudBlockLevel 2 · Controlled Folder Access · firewall Block na sva 3 profila · marker `KATAKLIZMA_DONE`

### Biznis
50 načina monetizacije s koracima · 5 slojeva od kreativnosti do naplate · ledger · **10% fondaciji**

### Identitet
**We Do Care!** — zašto · **We Do Core!** — kako · **HexHe 1 (beta)** — ko · ATLANTIDA HExHe_01 Inc — pravni okvir

---

## 6. TVRDA OGRANIČENJA — bez izmišljanja

| Limit | Posljedica | Zaobilaznica |
|---|---|---|
| GT 1030 4 GB | max ~3B model | RunPod kad bude para |
| Sandbox ne piše na H: | ti radiš premještanje | robocopy u pravom cmd-u |
| Diskovi 90% | ništa veliko ne stane | Faza 2 prvo |
| Comfy kvota potrošena | nema audio generisanja | čekaj obnovu / FL Studio |
| Nema budžeta | samo besplatno | zarada prvo, pa alati |

---

## 7. PRVI KORAK

**Faza 1, tačka 1–3.** Napravim `CORE/` s registryjem, health-checkom i spojenim stanjem — pa ti u jednoj komandi vidiš cijeli sistem.

Odatle sve ostalo ima na šta da se nasloni.
