#!/usr/bin/env python3
"""
Generuje .3mf soubory (nativni format Bambu Studio / Orca Slicer) pro pouzdra
kola s lozackem 6201 na sekacku.

Vyrobi:
  3MF/valec_*.3mf      - jednotlive valce (otevri a tiskni)
  3MF/test_*.3mf       - testovaci krouzky
  3MF/PLOTNA_testovaci_krouzky.3mf  - vsechny 4 testy na jedne desce
  3MF/PLOTNA_valce_OD11.8.3mf        - valce OD 11.8 na jedne desce
  3MF/PLOTNA_valce_OD12.0.3mf        - valce OD 12.0 na jedne desce

Otevri dvojklikem v Bambu Studio (nebo File > Import).
"""
import zipfile, os
from generate_sleeves import build_sleeve

def index_mesh(tris):
    """Triangle soup -> (vertices, [ (i,j,k) ]) s deduplikaci vrcholu."""
    verts = []
    lut = {}
    idx = []
    for tri in tris:
        face = []
        for v in tri:
            key = (round(v[0], 4), round(v[1], 4), round(v[2], 4))
            i = lut.get(key)
            if i is None:
                i = len(verts)
                lut[key] = i
                verts.append(key)
            face.append(i)
        idx.append(tuple(face))
    return verts, idx

def mesh_xml(verts, idx):
    v = ''.join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>'
                for (x, y, z) in verts)
    t = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for (a, b, c) in idx)
    return f'<mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh>'

CT = ('<?xml version="1.0" encoding="UTF-8"?>'
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
      '</Types>')

RELS = ('<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        '</Relationships>')

def write_3mf(path, objects):
    """objects = [ (name, verts, idx, (tx,ty,tz)) ]"""
    res = []
    items = []
    for n, (name, verts, idx, pos) in enumerate(objects, start=1):
        res.append(f'<object id="{n}" type="model" name="{name}">'
                   f'{mesh_xml(verts, idx)}</object>')
        tx, ty, tz = pos
        items.append(f'<item objectid="{n}" '
                     f'transform="1 0 0 0 1 0 0 0 1 {tx:.3f} {ty:.3f} {tz:.3f}"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             '<metadata name="Application">sekacka_fix</metadata>'
             f'<resources>{"".join(res)}</resources>'
             f'<build>{"".join(items)}</build></model>')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CT)
        z.writestr('_rels/.rels', RELS)
        z.writestr('3D/3dmodel.model', model)

def make_mesh(ID, OD, L=15.0, FD=16.0, FT=2.5):
    return index_mesh(build_sleeve(ID, OD, L, FD, FT))

L_TEST = 8.0   # vyska zkusebnich "demicek"

# ---- definice sady (stejne jako STL) ----
IDS = [6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0]
# nejpravdepodobnejsi velikosti pro cep ~10 mm (z mereni 9-11 mm)
IDS_DOPORUCENE = [9.0, 9.5, 10.0, 10.5, 11.0]
TESTS = [11.6, 11.8, 12.0, 12.2]

def grid_positions(n, pitch=22.0, per_row=5, x0=-44.0, y0=-44.0):
    pos = []
    for i in range(n):
        r, c = divmod(i, per_row)
        pos.append((x0 + c*pitch, y0 + r*pitch, 0.0))
    return pos

if __name__ == '__main__':
    OUT = '3MF'

    # 1) jednotlive testovaci krouzky
    for OD in TESTS:
        v, idx = make_mesh(9.0, OD, L=8.0, FD=11.0, FT=0.0)
        write_3mf(f'{OUT}/test_OD{OD:0.1f}_L8.3mf',
                  [(f'test_OD{OD:0.1f}', v, idx, (0, 0, 0))])

    # 2) jednotlive valce
    n_val = 0
    for OD in (11.8, 12.0):
        for ID in IDS:
            if (OD-ID)/2.0 < 0.6:
                continue
            v, idx = make_mesh(ID, OD)
            name = f'valec_ID{ID:0.1f}_OD{OD:0.1f}_L15_limec'
            write_3mf(f'{OUT}/{name}.3mf', [(name, v, idx, (0, 0, 0))])
            n_val += 1

    # 3) PLOTNA - testovaci krouzky na jedne desce
    objs = []
    pos = grid_positions(len(TESTS), pitch=18.0)
    for (OD, p) in zip(TESTS, pos):
        v, idx = make_mesh(9.0, OD, L=8.0, FD=11.0, FT=0.0)
        objs.append((f'test_OD{OD:0.1f}', v, idx, p))
    write_3mf(f'{OUT}/PLOTNA_testovaci_krouzky.3mf', objs)

    # 4) PLOTNA - valce pro kazdy OD zvlast
    for OD in (11.8, 12.0):
        objs = []
        ids_ok = [i for i in IDS if (OD-i)/2.0 >= 0.6]
        pos = grid_positions(len(ids_ok), pitch=22.0)
        for (ID, p) in zip(ids_ok, pos):
            v, idx = make_mesh(ID, OD)
            objs.append((f'ID{ID:0.1f}', v, idx, p))
        write_3mf(f'{OUT}/PLOTNA_valce_OD{OD:0.1f}.3mf', objs)

    # 5) DOPORUCENA PLOTNA - cep ~10 mm: ID 9-11 v obou OD (10 kusu)
    objs = []
    combos = [(OD, ID) for OD in (11.8, 12.0)
              for ID in IDS_DOPORUCENE if (OD-ID)/2.0 >= 0.35]
    pos = grid_positions(len(combos), pitch=22.0)
    for ((OD, ID), p) in zip(combos, pos):
        v, idx = make_mesh(ID, OD)
        objs.append((f'ID{ID:0.1f}_OD{OD:0.1f}', v, idx, p))
    write_3mf(f'{OUT}/PLOTNA_DOPORUCENE_cep10mm.3mf', objs)

    # 6) ZKUSEBNI PLOTNA - kratke "demicka" L=8 mm pro hledani spravne velikosti
    #    (i s limcem; najdes ID i OD najednou, plnou delku tisknes az pak)
    objs = []
    pos = grid_positions(len(combos), pitch=22.0)
    for ((OD, ID), p) in zip(combos, pos):
        v, idx = make_mesh(ID, OD, L=L_TEST)
        objs.append((f'ID{ID:0.1f}_OD{OD:0.1f}_L{L_TEST:0.0f}', v, idx, p))
    write_3mf(f'{OUT}/PLOTNA_ZKUSEBNI_kratke_L8.3mf', objs)

    print(f'Hotovo: {len(TESTS)} test + {n_val} valcu + 5 ploten -> ./{OUT}/')
    print(f'  -> PLOTNA_ZKUSEBNI_kratke_L8.3mf  = ZKUS NEJDRIV (kratke {len(combos)} demicka)')
    print(f'  -> PLOTNA_DOPORUCENE_cep10mm.3mf  = plna delka 15 mm az pak')
