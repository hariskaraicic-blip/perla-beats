# DEPLOY SHOP-A — TVOJ JEDINI KORAK
**Traje 5 minuta. Bez kartice.**

## 1. Napravi Cloudflare nalog
https://dash.cloudflare.com/sign-up
(obican nalog, ne Workspace, ne domena — to si prije pogrješio)

## 2. Napravi API token
https://dash.cloudflare.com/profile/api-tokens
→ **Create Token** → template **"Cloudflare Pages: Edit"** → Create
→ kopiraj token (počinje s `cf_`)

## 3. U terminalu (pazi: tvoj cmd.exe, ne ja)
```
set CLOUDFLARE_API_TOKEN=tvoj_token_ovdje
cd C:\Users\DT User\HERMES\shop
npx wrangler pages deploy . --project-name=perla-beats
```
Kad pita "Enter a name for your new page project" → samo Enter (koristi perla-beats)
Na kraju dobićeš URL: `https://perla-beats.pages.dev`

## 4. Pošalji mi taj URL
Ja dodajem custom domenu kasnije i DNS.

---
**SVE OSTALO SAM ZAVRŠIO:**
✅ Shop pripremljen (_headers, index.html, 3 beat-a)
✅ JARVIS popravljen i testiran (HTTP 200)
✅ Orkestrator spojio NVIDIA + xAI + Mistral (4 radnika, bosanski)
✅ Plan zarade 10 dana napisan
