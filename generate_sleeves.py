#!/usr/bin/env python3
"""
Generator dutych valcu (pouzder / redukci) pro uchyceni kola s lozackem 6201
na cep sekacky.

Lozisko 6201:  vnitrni dira (bore) = 12.0 mm,  vnejsi = 32 mm,  sirka = 10 mm.
  -> VNEJSI prumer valce (OD) musi vlezt do diry lozaska  ~ 11.8-12.0 mm
  -> VNITRNI prumer valce (ID) musi sednout na cep sekacky (zatim nezmereno)

Valec ma na jednom konci LIMEC (osazeni) = doraz, aby kolo nesklouzlo.
Limec dosedne jen na vnitrni krouzek lozaska (neбрzdi otaceni).

Vystup: binarni STL, mm, pripravene k tisku (PLA/PETG).

Spusteni:   python3 generate_sleeves.py
Vlastni kus: zavolej sleeve(ID, OD, L, flange_d, flange_t, name)
"""
import struct, math, os

SEG = 160  # hladkost valce (pocet segmentu obvodu)

def _tri(out, a, b, c):
    # normalu necham nulovou, slicer si ji dopocita
    out.append((a, b, c))

def build_sleeve(ID, OD, L, FD, FT):
    """Vraci seznam trojuhelniku (kazdy = 3 body xyz).
    Geometrie (osa Z, limec dole u z=0):
      z=0..FT   : vnejsi polomer = FD/2  (limec)
      z=FT..L   : vnejsi polomer = OD/2  (telo do lozaska)
      dira ID skrz cely kus
    """
    ri = ID / 2.0
    ro = OD / 2.0
    rf = FD / 2.0
    tris = []
    ang = [2*math.pi*i/SEG for i in range(SEG)]
    c = [math.cos(a) for a in ang]
    s = [math.sin(a) for a in ang]

    def ring(r, z): return [(r*c[i], r*s[i], z) for i in range(SEG)]

    # klicove kruznice
    bore0 = ring(ri, 0.0)      # dira dole
    bore1 = ring(ri, L)        # dira nahore
    fl_out0 = ring(rf, 0.0)    # limec spodek vnejsek
    fl_out1 = ring(rf, FT)     # limec horni hrana vnejsek
    bd_out1 = ring(ro, FT)     # telo dolni vnejsek (na osazeni)
    bd_out2 = ring(ro, L)      # telo horni vnejsek

    def quad(r0, r1):
        for i in range(SEG):
            j = (i+1) % SEG
            _tri(tris, r0[i], r0[j], r1[j])
            _tri(tris, r0[i], r1[j], r1[i])

    def annulus(inner, outer, up):
        # mezikruzi mezi dvema kruznicemi ve stejne vysce
        for i in range(SEG):
            j = (i+1) % SEG
            if up:
                _tri(tris, inner[i], outer[i], outer[j])
                _tri(tris, inner[i], outer[j], inner[j])
            else:
                _tri(tris, inner[i], outer[j], outer[i])
                _tri(tris, inner[i], inner[j], outer[j])

    # vnejsi plast limce
    quad(fl_out0, fl_out1)
    # osazeni (prechod limec->telo) - mezikruzi smer nahoru, z FD na OD
    annulus(bd_out1, fl_out1, up=True)
    # vnejsi plast tela
    quad(bd_out1, bd_out2)
    # vnitrni dira (plast) - orientace opacna
    quad(bore1, bore0)
    # spodni mezikruzi (limec): dira -> vnejsek limce, smer dolu
    annulus(bore0, fl_out0, up=False)
    # horni mezikruzi (telo): dira -> vnejsek tela, smer nahoru
    annulus(bore1, bd_out2, up=True)
    return tris

def write_stl(path, tris):
    with open(path, 'wb') as f:
        f.write(b'\x00'*80)
        f.write(struct.pack('<I', len(tris)))
        for a, b, c in tris:
            f.write(struct.pack('<3f', 0, 0, 0))
            for v in (a, b, c):
                f.write(struct.pack('<3f', *v))
            f.write(struct.pack('<H', 0))

def sleeve(ID, OD, L=15.0, FD=16.0, FT=2.5, outdir='STL', name=None):
    os.makedirs(outdir, exist_ok=True)
    wall = (OD - ID)/2.0
    if name is None:
        name = f"valec_ID{ID:0.1f}_OD{OD:0.1f}_L{L:0.0f}_limec.stl"
    tris = build_sleeve(ID, OD, L, FD, FT)
    write_stl(os.path.join(outdir, name), tris)
    return name, wall

if __name__ == '__main__':
    OUT = 'STL'
    print("== Generuji valce pro lozisko 6201 (dira 12 mm) ==\n")

    # --- 1) TESTOVACI KROUZKY: nejdriv najdi, ktery OD sedne do lozaska ---
    #     kratke, bez limce, rychly tisk; zatlac do lozaska 6201
    print("Testovaci krouzky (najdi spravny OD do lozaska) -> STL/test_*:")
    for OD in (11.6, 11.8, 12.0, 12.2):
        n, w = sleeve(9.0, OD, L=8.0, FD=11.0, FT=0.0, outdir=OUT,
                      name=f"test_OD{OD:0.1f}_L8.stl")
        print(f"  {n}")

    # --- 2) PLNE VALCE s limcem, delka 15 mm ---
    #     menim OD (sednuti do lozaska) i ID (cep sekacky)
    print("\nPlne valce L=15 mm s limcem -> STL/valec_*:")
    ids = [6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0]
    ods = [11.8, 12.0]
    n_ok = 0
    for OD in ods:
        for ID in ids:
            wall = (OD-ID)/2.0
            if wall < 0.6:      # prilis tenka stena, nema smysl
                continue
            n, w = sleeve(ID, OD, L=15.0, FD=16.0, FT=2.5, outdir=OUT)
            flag = "  (tenka stena!)" if w < 1.0 else ""
            print(f"  {n}  stena={w:0.2f} mm{flag}")
            n_ok += 1

    print(f"\nHotovo: {n_ok} valcu + 4 testovaci krouzky ve slozce ./{OUT}/")
