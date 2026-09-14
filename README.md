# Pouzdra na čep sekačky (wheel axle sleeves)

3D-tisknutelná pouzdra (duté válce) jako redukce mezi čepem sekačky a ložiskem kola.

> **➡️ [STÁHNOUT FINÁLNÍ KUS — `sekacka_FINAL.3mf`](https://github.com/HanzCZ/sekacka-fix/raw/main/sekacka_FINAL.3mf)** — otevřít v Bambu Studio → Slice → Print.

```
čep sekačky  →  [ VÁLEC / pouzdro ]  →  ložisko 6201 v kole
                  ID (díra)              OD (vnějšek ~12 mm)
```

Ložisko kola: **6201** (vnitřní díra 12 mm, šířka 10 mm).

---

## Finální kus

**[⬇️ sekacka_FINAL.3mf](https://github.com/HanzCZ/sekacka-fix/raw/main/sekacka_FINAL.3mf)** — vítězná varianta ověřená testem:

| Parametr | Hodnota |
|---|---|
| ID (díra na čep) | 10,1 mm |
| OD (do ložiska) | 13,0 mm |
| Délka | 40 mm |
| Stěna | 1,45 mm |

Otevřít v **Bambu Studio** → Slice → Print.

---

## Ostatní soubory

| Soubor / složka | Popis |
|---|---|
| `sekacka_FINAL.3mf` | **Finální kus** — rovnou tiskni toto |
| `STL/valec_ID*_OD*_L15_limec.stl` | Sada válců s límcem, různé ID (6,5–10,5 mm) × OD (11,8 / 12,0 mm) |
| `STL/test_OD*.stl` | Testovací kroužky na ověření OD do ložiska |
| `generate_final.py` | Vygeneruje `sekacka_FINAL.3mf` (vítězné rozměry) |
| `generate_sleeves.py` | Generátor na míru (libovolné ID/OD/délka) |
| `generate_multiplate.py` | Generátor celé sady na více desek |
| `generate_3mf.py` | Nízkoúrovňová knihovna pro 3MF |
| `rez_valce.png` | Schéma řezu válcem |

---

## Jak tisknout

- Materiál: **PETG** (doporučeno) nebo PLA
- Výplň: 100 %
- Vrstva: 0,2 mm
- Orientace: nastojato (límcem dolů) nebo naležato

---

## Vlastní rozměr na míru

Změř čep posuvným měřítkem a vygeneruj přesný kus:

```bash
python3 generate_sleeves.py  # upravit ID/OD přímo ve skriptu
```

nebo:

```bash
python3 -c "from generate_sleeves import sleeve; sleeve(ID=8.3, OD=11.8, L=15)"
```

Parametry: `ID` (díra na čep), `OD` (do ložiska), `L` (délka mm), `FD` (průměr límce, default 16 mm), `FT` (tloušťka límce, default 2,5 mm).

---

## Regenerace finálního 3MF

```bash
python3 generate_final.py
# → sekacka_FINAL.3mf
```
