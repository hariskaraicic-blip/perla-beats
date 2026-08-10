# ZAŠTO 50 GB NA DRIVE NIJE OSLOBODILO NIŠTA

**Datum:** 08.08.2026 · Sve brojke izmjerene, ne procijenjene

---

## Kratak odgovor

Nisi ništa pogriješio. **Prebacio si fajl, ali ga Drive i dalje drži u kešu na C:.**

Drive radi u **Mirror** modu — svaki fajl na "cloudu" ima punu lokalnu kopiju na C:. Kad prebaciš 50 GB "na Drive", ti si napravio **drugu kopiju**, a ne premjestio ništa.

---

## Dokaz — izmjereno

### 1. G: i H: nisu pravi diskovi
```
C:  total 499,15 GB   used 443,76 GB   free 55,38 GB
G:  total 499,15 GB   used 446,53 GB   free 52,61 GB
H:  total 499,15 GB   used 446,53 GB   free 52,61 GB
```
**Isti `total` na sva tri.** Nema tri diska od 465 GB. Postoji **jedan** disk, a G: i H: su prozori u njega. Zato kad se puni C:, "pune se" i G: i H'.

### 2. Keš zauzima 121 GB na C:
```
Nalog 100396865021708805064   →  47,52 GB   (11.931 fajlova)
Nalog 118230433575260173797   →  73,52 GB   (11.258 fajlova)
─────────────────────────────────────────────────────────
UKUPNO content_cache          →  121,04 GB
```

**To je četvrtina tvog diska.** Sve to su lokalne kopije fajlova koji su "na cloudu".

---

## Zašto premještanje ne pomaže

```
Mirror mod (sada):
  fajl 50 GB  →  kopija na cloudu  +  kopija na C:   = 0 oslobođeno

Stream mod (treba):
  fajl 50 GB  →  kopija na cloudu  +  samo ikona     = 50 GB oslobođeno
```

Možeš prebaciti i 400 GB — dok je Mirror uključen, **C: se neće pomjeriti ni za bajt.**

---

## Ono što ti je rečeno o Google limitima

Tačno je da postoji ograničenje od 750 GB dnevno i da API zna blokirati. **Ali to nije naš slučaj** — kod tebe transfer *ne pada*. Uspije. Fajl stigne na Drive.

Problem je što nakon uspješnog prijenosa lokalna kopija ostaje. Nema koda greške jer nema greške — Mirror se ponaša tačno onako kako je podešen.

Poruka o 4,97 TB slobodnog prostora se odnosi na **cloud kvotu**, a ona i jeste slobodna. Puni se **C: disk**, ne cloud. To su dvije različite stvari.

---

## Rješenje — 2 minute, ti moraš uraditi

Ne mogu ja jer sandbox ne piše na H: niti mijenja Drive postavke.

1. Klikni **ikonu Drive** u traci pored sata
2. **⚙️ zupčanik → Preferences → Google Drive**
3. Izaberi **"Stream files"** umjesto *"Mirror files"*
4. **Save** → Drive traži restart → potvrdi
5. Kad se vrati, u istom meniju: **Clear cache** (ako ponudi)

### Šta dobiješ
| | prije | poslije |
|---|---|---|
| C: slobodno | 55 GB | **~150–175 GB** |
| C: popunjenost | 89% | **~65%** |

Fajlovi **ne nestaju**. Ostaju vidljivi u Exploreru, samo se skidaju kad ih otvoriš.

---

## Nakon toga

Kad C: padne ispod 70%, tek onda ima smisla:
- pregled 961 fajla u karantinu (570 MB)
- premještanje `_SYSTEM` (51 GB)

**Prvo Stream. Sve ostalo je sitniš u poređenju sa 121 GB.**
