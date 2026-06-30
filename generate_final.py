#!/usr/bin/env python3
"""
FINAL: 4 proste dute valce (BEZ limce) v jednom .3mf, jeden plat, pro P1S.

Kombinace:
  ID (dira na tycku):  6 a 7 mm
  OD (do loziska 10mm): 9 a 10 mm
  -> 6/9, 6/10, 7/9, 7/10
Delka: 30 mm.
"""
import zipfile, math, os

SEG = 160
BED = 256.0  # P1S 256x256, origin v rohu -> stred 128

def build_tube(ID, OD, L):
    """Cisty duty valec: vnejsek OD, dira ID, vyska 0..L. Vraci (verts, faces_idx)."""
    ri, ro = ID/2.0, OD/2.0
    ang = [2*math.pi*i/SEG for i in range(SEG)]
    c = [math.cos(a) for a in ang]; s = [math.sin(a) for a in ang]
    verts, idx = [], []
    base = {}
    def add(x, y, z):
        k = (round(x,4), round(y,4), round(z,4))
        i = base.get(k)
        if i is None:
            i = len(verts); base[k] = i; verts.append(k)
        return i
    # prstence
    oo0 = [add(ro*c[i], ro*s[i], 0) for i in range(SEG)]
    oo1 = [add(ro*c[i], ro*s[i], L) for i in range(SEG)]
    ii0 = [add(ri*c[i], ri*s[i], 0) for i in range(SEG)]
    ii1 = [add(ri*c[i], ri*s[i], L) for i in range(SEG)]
    def quad(a, b):  # plast a->b (CCW ven)
        for i in range(SEG):
            j = (i+1) % SEG
            idx.append((a[i], a[j], b[j])); idx.append((a[i], b[j], b[i]))
    # vnejsi plast (normala ven)
    quad(oo0, oo1)
    # vnitrni plast (obracene)
    quad(ii1, ii0)
    # horni mezikruzi (z=L, normala +Z): dira -> vnejsek
    for i in range(SEG):
        j = (i+1) % SEG
        idx.append((ii1[i], oo1[i], oo1[j])); idx.append((ii1[i], oo1[j], ii1[j]))
    # spodni mezikruzi (z=0, normala -Z)
    for i in range(SEG):
        j = (i+1) % SEG
        idx.append((ii0[i], oo0[j], oo0[i])); idx.append((ii0[i], ii0[j], oo0[j]))
    return verts, idx

def mesh_xml(verts, idx):
    v = ''.join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x,y,z in verts)
    t = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in idx)
    return f'<mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh>'

CT = ('<?xml version="1.0" encoding="UTF-8"?>'
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
      '</Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')

def write_3mf(path, objs):
    res, items = [], []
    for n, (name, verts, idx, (tx,ty)) in enumerate(objs, 1):
        res.append(f'<object id="{n}" type="model" name="{name}">{mesh_xml(verts,idx)}</object>')
        items.append(f'<item objectid="{n}" transform="1 0 0 0 1 0 0 0 1 {tx:.3f} {ty:.3f} 0"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             '<metadata name="Application">sekacka_fix</metadata>'
             f'<resources>{"".join(res)}</resources><build>{"".join(items)}</build></model>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CT)
        z.writestr('_rels/.rels', RELS)
        z.writestr('3D/3dmodel.model', model)

if __name__ == '__main__':
    L = 40.0
    combos = [(10.1, 13.0)]   # (ID, OD) - VITEZNA varianta
    # jeden kus uprostred desky P1S
    offs = [(0.0, 0.0)]
    objs = []
    for (ID, OD), (dx, dy) in zip(combos, offs):
        verts, idx = build_tube(ID, OD, L)
        name = f'valec_ID{ID}_OD{OD}_L{int(L)}'
        objs.append((name, verts, idx, (BED/2+dx, BED/2+dy)))
        print(f'  {name}  stena={(OD-ID)/2:.1f} mm')
    write_3mf('sekacka_FINAL.3mf', objs)
    print('Hotovo: sekacka_FINAL.3mf (4 valce, 1 plat, P1S)')
