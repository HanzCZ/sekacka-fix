# Pouzdra (duté válce) pro uchycení kola na sekačku

Kolo má ložisko **6201** → vnitřní díra **12 mm**, vnější 32 mm, šířka 10 mm.
To je pevně dané. Válec je redukce mezi čepem sekačky (uvnitř) a ložiskem (venku).

```
čep sekačky  →  [ VÁLEC ]  →  ložisko 6201 v kole
                 ID            OD = ~12 mm (do ložiska)
```

Na jednom konci má válec **límec 16 mm** = doraz, aby kolo nesjelo.

## Postup tisku (ať neplýtváš filamentem)

**1) Nejdřív najdi správný OD do ložiska** — vytiskni 4 testovací kroužky
(`STL/test_OD*.stl`, krátké, pár minut):

| soubor | vnější Ø |
|---|---|
| test_OD11.6 | 11,6 mm |
| test_OD11.8 | 11,8 mm |
| test_OD12.0 | 12,0 mm |
| test_OD12.2 | 12,2 mm |

Zatlač je do díry ložiska. Který drží pevně, ale jde nasadit → to je tvůj OD.
(Tiskárny tisknou čepy mírně přes míru, takže ~11,8 bývá ono.)

**2) Změř/odhadni čep sekačky** a vytiskni válec s odpovídajícím **ID**
a OD z kroku 1. Válce jsou ve `STL/valec_ID<díra>_OD<vnějšek>_L15_limec.stl`.

ID jsou po 0,5 mm od **6,5 do 10,5 mm**, ve dvou variantách OD (11,8 a 12,0).
Vyber pár okolo svého odhadu, ať jeden sedne.

> Tip: válec se na čep nasazuje, takže ID volně klouže po čepu. Když je čep
> rezavý/nepravidelný, ber ID o ~0,3 mm větší než holý kov.

## Bambu Lab – nejjednodušší: jeden soubor `sekacka_VSE.3mf`

Jeden projekt se **4 deskami** – dole v Bambu Studio přepínáš záložky **Plate 1–4**:

| deska | co je na ní |
|---|---|
| **Plate 1 – KROK1 demíčka L8** | 10 krátkých demíček (ID 9–11 × OD 11,8/12,0). Tiskni první, najdeš velikost. |
| **Plate 2 – KROK2 plné L15** | stejné kusy v plné délce – vytiskneš jen ten, co sedl. |
| **Plate 3 – TEST OD** | 4 kroužky na samotný vnějšek do ložiska. |
| **Plate 4 – KOMPLET** | celá sada ID 6,5–10,5, kdyby čep nebyl ~10 mm. |

Otevři dvojklikem. U každé desky vyber filament a **Slice** zvlášť.
Nastaveno pro **P1S** (deska 256×256, kusy vycentrované doprostřed každé desky).

> Pozn.: nemohl jsem to tady ozkoušet přímo v Bambu Studio. Kdyby se desky
> nenačetly správně, použij jednotlivé soubory ve složce `3MF/` níže.

## Bambu Lab – jednotlivé soubory (složka `3MF/`)

Nativní formát Bambu Studia je **.3mf**. Stačí dvojklik (nebo File → Import).

| soubor | co je uvnitř |
|---|---|
| `PLOTNA_ZKUSEBNI_kratke_L8.3mf` | **krok 1** – 10 krátkých demíček (vys. 8 mm), ID 9–11 mm × OD 11,8/12,0. Na nich najdeš přesnou velikost (rychlý tisk, málo materiálu) |
| `PLOTNA_DOPORUCENE_cep10mm.3mf` | **krok 2** – stejné kusy v plné délce 15 mm; vytiskneš jen tu jednu velikost, co sedla |
| `PLOTNA_testovaci_krouzky.3mf` | náhradní – jen 4 kroužky na samotný OD do ložiska |
| `PLOTNA_valce_OD11.8.3mf` | všech 9 válců s vnějškem 11,8 mm |
| `PLOTNA_valce_OD12.0.3mf` | všech 9 válců s vnějškem 12,0 mm |
| `valec_ID*_OD*_L15_limec.3mf` | jednotlivé válce zvlášť |
| `test_OD*_L8.3mf` | jednotlivé testovací kroužky |

Po otevření jen vyber filament, **Slice → Print**. Kusy jsou už rozmístěné
na desce (límcem dolů – dobře drží na podložce).

> STL verze je pořád ve složce `STL/` (kdyby se hodila jinam).

## Tisk

- Materiál: **PETG** (houževnaté) nebo PLA.
- Výplň 100 % (je to malé, ať to drží), vrstva 0,2 mm.
- **Naležato** (osa válce vodorovně) → díra je kruhovější. Nebo nastojato s límcem dolů.
- Stěny < 1 mm (velké ID) jsou označené – tisknou se hůř, ber je jako nouzové.

## Vlastní rozměr na míru

Změř čep posuvným měřítkem a vyrob přesný kus:

```bash
python3 -c "from generate_sleeves import sleeve; sleeve(ID=8.3, OD=11.8, L=15)"
```

Parametry: `ID` (díra na čep), `OD` (do ložiska), `L` (délka), `FD` (límec, def. 16),
`FT` (tloušťka límce, def. 2,5).

## Co potřebuju od tebe, abych to zúžil

1. **Průměr čepu sekačky** (ten rezavý) – posuvkou nebo aspoň pravítkem.
2. Kolik je za ložiskem místa (jestli 15 mm délky projde, nebo víc/míň).

Pošli a vygeneruju přesně sedící kus místo cele sady.
