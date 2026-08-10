# NAJBRŽE RJEŠENJE — jedan prekidač

**Vrijeme: 90 sekundi. Oslobađa: ~121 GB.**

---

## Zašto se ništa ne dešava kad prebaciš

Drive radi u **Mirror** modu. To znači:

> Svaki fajl koji je "na cloudu" **istovremeno leži u punoj veličini na C: disku.**

Kad prebaciš 43,6 GB u `G:\My Drive\_SYSTEM`, Drive napravi kopiju na cloudu **i zadrži original na C:**. Nema greške jer nema kvara — radi tačno kako je podešen.

**Prebacivanje ne oslobađa prostor. Nikad neće. Ne u Mirror modu.**

### Dokaz
```
mirror_sqlite.db          postoji na oba naloga
mirror_metadata_sqlite.db postoji na oba naloga
content_cache             121,04 GB na C:
```
Tabela `mirror_item` sadrži kolone `local_size` i `cloud_size` — svaki fajl ima **obje**. Lokalnu i cloud veličinu. To je Mirror.

---

## Rješenje — 4 klika

> Ovo **mora** uraditi korisnik. Postavka je u GUI-ju, nema je u konfiguracijskom fajlu ni CLI komandi. Provjerio sam.

1. **Ikona Drive** (trougao) pored sata, dolje desno
2. **⚙️ zupčanik** → **Preferences**
3. Lijevo klikni **"Google Drive"** → izaberi **"Stream files"**
4. **Save** → Drive traži restart → **potvrdi**

Ako nakon restarta ponudi **"Clear cache"** — prihvati.

---

## Šta se dešava

| | prije | poslije |
|---|---|---|
| C: slobodno | 55 GB | **~150–175 GB** |
| C: popunjeno | 89% | **~65%** |
| `_SYSTEM` Size | 43,6 GB | 43,6 GB *(nepromijenjeno)* |
| `_SYSTEM` **Size on disk** | 43,6 GB | **0 bajta** ✅ |

**Nijedan fajl se ne briše.** Sve ostaje vidljivo u Exploreru. Fajl se skine tek kad ga otvoriš, pa se keš sam čisti.

Kako ćeš znati da je uspjelo: desni klik na `_SYSTEM` → Properties → **`Size on disk` mora biti 0**.

---

## Dvije stvari koje sam usput našao

### G: disk ima samo 16 GB kvote
```
G: emir.p.win@gmail.com      16.106.127.360 b   =  16 GB
H: emirperla96@gmail.com    499.148.386.304 b   = 499 GB
```
A `_SYSTEM` je **43,6 GB**. **Ne stane na G:.** Taj upload ne može završiti — nije stao zbog Mirrora, nego zbog kvote. Sve što ide preko 16 GB mora na **H:**, ne na G:.

### `_declutter_staging` nije izgubljen
Vidim ga u `G:\My Drive`. Ranije sam tvrdio da su fajlovi nestali — netačno. Tu su.

---

## Redoslijed od sada

1. **Stream mod** ← jedino što stvarno radi
2. Provjeri: `Size on disk` = 0
3. Premjesti `_SYSTEM` s G: na H: (G: nema kvote)
4. Tek onda karantin, duplikati, sve ostalo

**Ne prebacuj više ništa dok korak 1 nije gotov.** Svaki prijenos do tada je uzalud.
