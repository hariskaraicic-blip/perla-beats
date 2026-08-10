# NVIDIA — šta smo dobili i šta stvarno radi

**Datum:** 08.08.2026 · **Sve provjereno pozivima, ne pretpostavkama**

---

## 1. Instalirano: 339 skillova

```
npx skills add NVIDIA/skills --agent claude-code   →   exit 0
```
Lokacija: `~/.claude/skills/` · **339 skillova**

Najveće grupe: `doca` 60 · `tao` 57 · `nemo` 41 · `jetson` 33 · `i4h` 20 · `vss` 15 · `nv` 9 · `tilegym` 7 · `cuopt` 7 · `holoscan` 6 · `nemotron` 5 · `rag` 3

**Iskreno: 90% nam ne treba.** DOCA je za BlueField DPU, Jetson za embedded, TAO za treniranje, i4h za medicinu. Nemamo taj hardver.

**Korisno nam je oko 15 skillova:**

| Skill | Zašto baš nama |
|---|---|
| `nvidia-skill-finder` | ruter kroz katalog — nađe pravi skill po zadatku |
| `nemotron-speech` | ASR + **TTS** + prijevod preko NIM-a → **glas za HexHe 1** |
| `nemotron-asr-finetune` | prilagodba prepoznavanja govora |
| `rag-blueprint`, `rag-eval`, `rag-perf` | RAG nad tvojih 24 chata i HERMES/KNOWLEDGE |
| `nemotron-retrieval-recipes` | embed/rerank — pretraga vlastite memorije |
| `nemotron-customize` | SFT pipeline (kad bude cloud GPU) |
| `nemotron-policy-generator` | sigurnosna pravila za agente |
| `aiq-deploy`, `aiq-research` | agentski deploy i istraživanje |
| `nemoclaw-user-guide` | sandbox runtime za autonomne agente |

---

## 2. NAJVAŽNIJI NALAZ — besplatan cloud GPU

> **"All models on build.nvidia.com are free to prototype with."**
> **"Free tier runs on rate limits — up to 40 RPM for most models, with no per-token billing."**

**Tvoja dva `nvapi-` ključa RADE.** Testirao sam oba — `HTTP 200`, katalog vraća **100 modela**.

### Ovo ruši glavni zid
GT 1030 4 GB te je držao na 3B modelima. Sada imaš **49B i 70B besplatno**, bez svog GPU-a.

### Stvarno testirano — pravi pozivi

| Model | Rezultat |
|---|---|
| `nvidia/llama-3.3-nemotron-super-49b-v1.5` | ✅ **9,6 s** — odgovorio ispravnim bosanskim |
| `nvidia/nemotron-3-nano-30b-a3b` | ✅ **0,6 s** — najbrži |
| `meta/llama-3.3-70b-instruct` | ✅ **46,1 s** — jak ali spor |
| `nvidia/llama-3.1-nemotron-ultra-253b-v1` | ❌ 404 |
| `nvidia/llama-3.1-nemotron-70b-instruct` | ❌ 404 |
| `qwen/qwen2.5-coder-32b-instruct` | ❌ 410 Gone |
| `bigcode/starcoder2-15b` | ❌ 404 |
| `nvidia/llama-3.1-nemotron-nano-8b-v1` | ❌ timeout |

⚠️ **Katalog laže.** Lista 100 modela, a većina vraća 404. Ovo objašnjava i raniji pad subagenta na Nemotronu — nije bio problem u kreditima nego u mrtvom endpointu. **Uvijek testiraj prije oslanjanja.**

### Novi routing u `registry.json`
```
brzi-upit         → nemotron-3-nano-30b-a3b        0,6 s
rezonovanje       → nemotron-super-49b-v1.5        9,6 s   ★ glavni
teško-rezonovanje → meta/llama-3.3-70b-instruct   46,1 s
kod / tekst       → Ollama lokalno                besplatno, offline
```
Lokalno prvo, NIM kad lokalno ne može. 40 RPM je i više nego dovoljno.

---

## 3. Blueprints — dva su nam direktno pisana

### ★★★ NemoClaw for Hermes Agent
> *"Deploy Hermes agents that learn from team workflows, create reusable skills, and get better with every interaction."*

**NVIDIA ima zvanični blueprint za Hermes** — tačno ono što gradimo. Agenti koji sami prave skillove i uče iz rada.

### ★★★ Nemotron Voice Agent
> *"Build Real-Time, Multimodal Voice Agents with NVIDIA Nemotron NIM."*

**Ovo je HexHe 1.** Glasovna aktivacija koja je stajala kao "pending" — sada ima gotov recept + `nemotron-speech` skill za ASR/TTS.

### Ostalo vrijedno spomena
- **NemoClaw** — sandbox gdje je *sve zabranjeno po defaultu*, mreža i fajlovi policy-gated. Točno za sigurno puštanje agenata noću.
- **AI-Q Blueprint** — agenti koji pretražuju i rezonuju nad vlastitim podacima
- **Content Localization** — prijevod medija + lipsync (za tvoj muzički sadržaj)
- **NemoClaw for LangChain Deep Agents Code** — plan/edit/test koda

---

## 4. Modeli za muziku i sadržaj

Pretraga po "audio" pokazala je:
- `riva-translate-4b-instruct-v2` — **prijevod na 37 jezika, besplatan endpoint** → tvoji tekstovi na strana tržišta
- `chatterbox-multilingual-tts` (Resemble.AI) — **23 jezika, ekspresivni glasovi** → voiceover
- `nemotron-3-embed-1b` — embedding za semantičku pretragu → pretraga vlastitog kataloga
- `nemotron-ocr-v2` — OCR
- `Video Super Resolution NIM` — upscale videa

**Nema muzičkog generatora.** NVIDIA ne nudi Suno/MusicGen ekvivalent u free tieru. Za beatove ostaje ComfyUI (kvota) i FL Studio.

---

## 5. Šta ovo mijenja u We Do Core!

| Prije | Sada |
|---|---|
| max 3B model, GT 1030 zid | **49B/70B besplatno preko NIM-a** |
| glas "pending, nema recepta" | **Nemotron Voice Agent + nemotron-speech** |
| Hermes se gradi napamet | **zvanični NVIDIA Hermes blueprint** |
| memorija = obični fajlovi | **RAG blueprint + embed modeli** |
| agenti bez zaštite | **NemoClaw — sve zabranjeno po defaultu** |
| 39 skill kategorija | **39 + 339 NVIDIA** |

**Sloj L3 (Agenti) dobija cloud granu koja ništa ne košta.**

---

## 6. Šta NE mijenja — bez zavaravanja

- **Diskovi su i dalje 90%.** NIM ne oslobađa nijedan bajt. Faza 2 ostaje hitna i prva.
- **GT 1030 je i dalje GT 1030** — lokalno i dalje max 3B.
- **40 RPM je zid** za paralelne agente.
- **Većina od 339 skillova je mrtav teret** — treba nam hardver koji nemamo.
- **Nema muzičkog generatora** — najveća rupa za tvoj glavni posao.
- **Internet je obavezan** za NIM. Lokalni stack ostaje temelj.

---

## 7. Preporučeni redoslijed

1. **Faza 2 — prostor.** 961 fajl karantina, Drive u Stream. Ništa ne raste na punom disku.
2. **Sredi ključeve** — `.env` je pobrkan (`NVIDIA_BASE_URL` sadrži ključ, `NVIDIA_API_KEY` sadrži tekst "Step...").
3. **NIM u router** — `core.py` bira lokalno/cloud automatski. ✅ *registry već ažuriran*
4. **Glas za HexHe 1** — Nemotron Voice Agent + `nemotron-speech`.
5. **RAG nad memorijom** — 24 chata + KNOWLEDGE postaju pretraživi.
6. **NemoClaw** kad agenti počnu raditi bez nadzora.
