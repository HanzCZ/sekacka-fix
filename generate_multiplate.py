#!/usr/bin/env python3
"""
Vyrobi JEDEN .3mf projekt pro Bambu Studio / Orca s VICE DESKAMI (plates).
Kazda deska = jina varianta. Po otevreni prepinas desky dole (zalozky Plate 1..N).

Desky:
  1) KROK1 - kratke demicka L=8 mm (ID 9-11 x OD 11.8/12.0)  -> hledani velikosti
  2) KROK2 - plna delka L=15 mm (stejne velikosti)           -> finalni tisk
  3) TEST OD - 4 krouzky (OD 11.6/11.8/12.0/12.2)            -> samotny vnejsek do loziska
  4) KOMPLET - cela sada L=15 (ID 6.5-10.5 x OD 11.8/12.0)   -> kdyby cep nebyl ~10 mm

Vystup: sekacka_VSE.3mf
"""
import zipfile, os
from generate_sleeves import build_sleeve

def index_mesh(tris):
    verts, lut, idx = [], {}, []
    for tri in tris:
        face = []
        for v in tri:
            k = (round(v[0], 4), round(v[1], 4), round(v[2], 4))
            i = lut.get(k)
            if i is None:
                i = len(verts); lut[k] = i; verts.append(k)
            face.append(i)
        idx.append(tuple(face))
    return verts, idx

def mesh_xml(verts, idx):
    v = ''.join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in verts)
    t = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in idx)
    return f'<mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh>'

CT = ('<?xml version="1.0" encoding="UTF-8"?>'
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
      '<Default Extension="png" ContentType="image/png"/>'
      '<Default Extension="config" ContentType="application/vnd.ms-printing.printticket+xml"/>'
      '</Types>')

RELS = ('<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        '</Relationships>')

PLATE_STRIDE = 256.0   # rozestup desek = sirka desky P1S (256 mm)
BED = 256.0            # P1S deska 256x256, origin v rohu -> stred = BED/2

def make(ID, OD, L=15.0, FD=16.0, FT=2.5):
    return index_mesh(build_sleeve(ID, OD, L, FD, FT))

def grid(n, pitch=22.0, per_row=5):
    """relativni pozice vycentrovane kolem (0,0)"""
    rows = (n + per_row - 1) // per_row
    out = []
    for i in range(n):
        r, c = divmod(i, per_row)
        cols = min(per_row, n - r*per_row)
        x = (c - (cols-1)/2.0) * pitch
        y = ((rows-1)/2.0 - r) * pitch
        out.append((x, y))
    return out

def build_project(path, plates):
    """plates = [ (nazev_desky, [ (nazev, verts, idx) ]) ]"""
    objects_xml = []      # do 3dmodel.model <resources>
    items_xml = []        # do 3dmodel.model <build>
    cfg_objs = []         # do model_settings.config
    cfg_plates = []       # do model_settings.config
    oid = 0
    for p_idx, (pname, parts) in enumerate(plates):
        cx = BED/2 + p_idx * PLATE_STRIDE   # stred desky p (origin v rohu)
        cy = BED/2
        rel = grid(len(parts))
        inst = []
        for (name, verts, idx), (rx, ry) in zip(parts, rel):
            oid += 1
            gx, gy = cx + rx, cy + ry
            objects_xml.append(
                f'<object id="{oid}" type="model" name="{name}">{mesh_xml(verts, idx)}</object>')
            items_xml.append(
                f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {gx:.3f} {gy:.3f} 0"/>')
            cfg_objs.append(
                f'<object id="{oid}"><metadata key="name" value="{name}"/>'
                f'<part id="{oid}" subtype="normal_part">'
                f'<metadata key="name" value="{name}"/>'
                f'<metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/></part></object>')
            inst.append(
                f'<model_instance><metadata key="object_id" value="{oid}"/>'
                f'<metadata key="instance_id" value="0"/></model_instance>')
        cfg_plates.append(
            f'<plate><metadata key="plater_id" value="{p_idx+1}"/>'
            f'<metadata key="plater_name" value="{pname}"/>'
            f'<metadata key="locked" value="false"/>{"".join(inst)}</plate>')

    model = ('<?xml version="1.0" encoding="UTF-8"?>'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             '<metadata name="Application">sekacka_fix</metadata>'
             f'<resources>{"".join(objects_xml)}</resources>'
             f'<build>{"".join(items_xml)}</build></model>')

    model_settings = ('<?xml version="1.0" encoding="UTF-8"?>'
                      f'<config>{"".join(cfg_objs)}{"".join(cfg_plates)}</config>')

    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CT)
        z.writestr('_rels/.rels', RELS)
        z.writestr('3D/3dmodel.model', model)
        z.writestr('Metadata/model_settings.config', model_settings)
    return oid

# ---- definice variant ----
IDS_DOPOR = [9.0, 9.5, 10.0, 10.5, 11.0]
IDS_VSE   = [6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5]
TESTS     = [11.6, 11.8, 12.0, 12.2]
ODS       = [11.8, 12.0]

def combos(ids, min_wall=0.35):
    return [(OD, ID) for OD in ODS for ID in ids if (OD-ID)/2.0 >= min_wall]

if __name__ == '__main__':
    plates = []

    # Deska 1: kratke demicka L=8
    parts = [(f'ID{ID:0.1f}_OD{OD:0.1f}_L8', *make(ID, OD, L=8.0))
             for OD, ID in combos(IDS_DOPOR)]
    plates.append(('KROK1 demicka L8 (cep ~10mm)', parts))

    # Deska 2: plna delka L=15
    parts = [(f'ID{ID:0.1f}_OD{OD:0.1f}_L15', *make(ID, OD, L=15.0))
             for OD, ID in combos(IDS_DOPOR)]
    plates.append(('KROK2 plne L15', parts))

    # Deska 3: testovaci krouzky OD
    parts = [(f'test_OD{OD:0.1f}', *make(9.0, OD, L=8.0, FD=11.0, FT=0.0))
             for OD in TESTS]
    plates.append(('TEST OD do loziska', parts))

    # Deska 4: kompletni sada L=15
    parts = [(f'ID{ID:0.1f}_OD{OD:0.1f}_L15', *make(ID, OD, L=15.0))
             for OD, ID in combos(IDS_VSE, min_wall=0.6)]
    plates.append(('KOMPLET sada L15', parts))

    n = build_project('sekacka_VSE.3mf', plates)
    print(f'Hotovo: sekacka_VSE.3mf -> {len(plates)} desek, {n} kusu celkem')
    for i, (name, parts) in enumerate(plates, 1):
        print(f'  Deska {i}: {name}  ({len(parts)} ks)')
