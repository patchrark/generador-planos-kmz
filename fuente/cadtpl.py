# template.json (SVG paths in A1 pt) -> cad.json: polylines/fills for the AutoCAD block, y flipped (paper y up)
import json, re
from svgelements import Path, Matrix, Move, Line, Close
t = json.load(open('template.json'))
def conv(svg):
    out = []
    for m in re.finditer(r'<path ([^>]*)/>', svg):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        tr = Matrix(a.get('transform', '')); sc = (abs(tr.a * tr.d - tr.b * tr.c)) ** .5
        fill = a.get('fill', '#000') not in ('none',)
        col = a.get('fill') if fill else a.get('stroke', '#000')
        col = col if col and col.startswith('#') else '#000000'
        if len(col) == 4: col = '#' + ''.join(ch * 2 for ch in col[1:])
        w = round(float(a.get('stroke-width', 1)) * sc, 3) if not fill else 0
        p = Path(a['d']) * tr
        rings = []; cur = []; closed = []
        for seg in p.segments():
            if isinstance(seg, Move):
                if len(cur) > 1: rings.append(cur); closed.append(False)
                cur = [seg.end]
            elif isinstance(seg, Close):
                if len(cur) > 1: rings.append(cur); closed.append(True)
                cur = [seg.end] if seg.end is not None else []
            elif isinstance(seg, Line): cur.append(seg.end)
            else:
                L = seg.length(error=1e-2); n = max(2, min(16, int(L / 1.5) + 1))
                cur += [seg.point(i / n) for i in range(1, n + 1)]
        if len(cur) > 1: rings.append(cur); closed.append(False)
        loops = []
        for r, c in zip(rings, closed):
            pts = []
            for q in r:
                xy = [round(q.x, 2), round(-q.y, 2)]
                if not pts or pts[-2:] != xy: pts += xy
            if len(pts) >= (6 if fill else 4): loops.append([1 if (c or fill) else 0, pts])
        if loops and fill: out.append([int(col[1:], 16), 0, 1, tris(loops)])
        elif loops: out.append([int(col[1:], 16), w, 0, loops])
    return out
# fills become SOLID triangles: entmake of a HATCH inside a block definition made AutoCAD drop the whole block
from ezdxf.math import Vec2
from ezdxf.math.triangulation import mapbox_earcut_2d
def inside(pt, ring):
    x, y = pt; c = False
    for i in range(len(ring)):
        (x1, y1), (x2, y2) = ring[i - 1], ring[i]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
def tris(loops):
    rings = [[(l[1][i], l[1][i + 1]) for i in range(0, len(l[1]), 2)] for l in loops]
    rings = [r[:-1] if r[0] == r[-1] else r for r in rings]
    rings = [r for r in rings if len(r) >= 3]
    depth = [sum(inside(r[0], o) for j, o in enumerate(rings) if j != i) for i, r in enumerate(rings)]
    out = []
    for i, r in enumerate(rings):
        if depth[i] % 2: continue
        holes = [h for j, h in enumerate(rings) if depth[j] == depth[i] + 1 and inside(h[0], r)]
        for t in mapbox_earcut_2d([Vec2(p) for p in r], [[Vec2(p) for p in h] for h in holes]):
            out += [round(c, 2) for v in t for c in (v.x, v.y)]
    return out
cad = {'panel': conv(t['panel']), 'north': conv(t['north'])}
for k, v in cad.items(): print(k, len(v), sum(len(x[3]) // 6 if x[2] else sum(len(l[1]) // 2 for l in x[3]) for x in v), 'fills', sum(x[2] for x in v))
json.dump(cad, open('cad.json', 'w'), separators=(',', ':'))
import os; print(os.path.getsize('cad.json'))
