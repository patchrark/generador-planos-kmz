# DWG layout (PLANO PERIMETRICO_JM, A3) -> tpl.json: static parts of the sheet in paper mm, y down, origin at the A3 corner
import sys, json, ezdxf
from ezdxf import path as P
from ezdxf.addons.drawing.properties import RenderContext, LayoutProperties
from ezdxf.math import Vec2
from ezdxf.math.triangulation import mapbox_earcut_2d
d = ezdxf.readfile(sys.argv[1]); L = d.layouts.get('Layout1')
ctx = RenderContext(d); ctx.set_current_layout(L)
X = lambda x: round(x - 338.4, 3); Y = lambda y: round(-225.95 - y, 3)
r3 = lambda v: round(v, 3)
lines, fills, texts = [], [], []
def col(e, parent=None):
    p = ctx.resolve_all(e)
    c = p.color[:7].lower()
    return '#000000' if c in ('#ffffff', '#000000') else c, p.lineweight
def flat(path):
    return [(X(v.x), Y(v.y)) for v in path.flattening(0.02, segments=8)]
def stroke(e, w=None):
    c, lw = col(e)
    if w is None: w = (e.dxf.get('const_width', 0) if e.dxftype() == 'LWPOLYLINE' else 0) or lw
    for sp in P.make_path(e).sub_paths():
        pts = flat(sp)
        if len(pts) > 1: lines.append([c, r3(w), [q for p in pts for q in p]])
def fill(e):
    c, _ = col(e)
    rings = [flat(p) for p in P.from_hatch(e)]
    rings = [r[:-1] if r[0] == r[-1] else r for r in rings if len(r) >= 3]
    def inside(pt, ring):
        x, y = pt; ins = False
        for i in range(len(ring)):
            (x1, y1), (x2, y2) = ring[i - 1], ring[i]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: ins = not ins
        return ins
    depth = [sum(inside(r[0], o) for j, o in enumerate(rings) if j != i) for i, r in enumerate(rings)]
    tri = []
    for i, r in enumerate(rings):
        if depth[i] % 2: continue
        holes = [h for j, h in enumerate(rings) if depth[j] == depth[i] + 1 and inside(h[0], r)]
        for t in mapbox_earcut_2d([Vec2(p) for p in r], [[Vec2(p) for p in h] for h in holes]):
            tri += [r3(v) for p in t for v in (p.x, p.y)]
    fills.append([c, [[q for p in r for q in p] for r in rings], tri])
def explode(ins):
    for v in ins.virtual_entities():
        t = v.dxftype()
        if t == 'HATCH': fill(v)
        elif t in ('LINE', 'LWPOLYLINE', 'CIRCLE', 'ARC', 'POLYLINE', 'ELLIPSE', 'SPLINE'): stroke(v)
        elif t == 'TEXT':
            c, _ = col(v); p = v.dxf.align_point if (v.dxf.halign or v.dxf.valign) else v.dxf.insert
            texts.append(['b', v.dxf.text, X(p.x), Y(p.y), r3(v.dxf.height), 1, 'c' if v.dxf.halign else 'l', c])
        elif t == 'INSERT': explode(v)
TB = -436.0
STATIC = {'LAMINA:', 'Zona:', 'Proyección:', 'Datum:', 'UBICACIÓN:', 'Distritos: ', 'Provincia: ', 'Departamento:', 'FECHA:', 'Elaborado por:', 'C.F GEOMATICA S.A.C', 'TOPOGRAFIA Y GEODESIA', 'Cel: 975508992  ', 'ESCALA:'}
norte = 0
for e in L:
    t = e.dxftype(); lay = e.dxf.layer
    if t == 'LWPOLYLINE' and lay == 'MEMBRETE':
        ys = [p[1] for p in e.get_points('xy')]; xs = [p[0] for p in e.get_points('xy')]
        if max(ys) <= TB + 0.3 and max(xs) - min(xs) < 300: stroke(e)  # sheet frames are drawn by the page
    elif t == 'LINE' and lay == 'MEMBRETE' and max(e.dxf.start.y, e.dxf.end.y) <= TB + 0.3: stroke(e)
    elif t == 'TEXT' and e.dxf.text in STATIC:
        a = e.dxf; c, _ = col(e)
        p = a.align_point if (a.get('halign', 0) or a.get('valign', 0)) else a.insert
        y = p.y - a.height / 2 if a.get('valign', 0) == 2 else p.y
        font = 'r' if a.style == 'ROMANS' else 't' if a.style == 'ROMANT' else 'h'
        texts.append([font, a.text.strip(), X(p.x), Y(y), r3(a.height), r3(a.get('width', 1)), 'l', c])
    elif t == 'INSERT' and e.dxf.name == 'BBB': explode(e)
    elif t == 'INSERT' and e.dxf.name == 'NORTE' and norte == 0:
        norte = 1; panel = (lines[:], fills[:], texts[:]); lines.clear(); fills.clear(); texts.clear(); explode(e); north = (lines[:], fills[:], texts[:]); lines[:], fills[:], texts[:] = panel
# company services line (Verdana bold 0.47 mm, red) under the logo text
for i, (s, ind) in enumerate([('VUELO CON DRONES, FOTOGRAFÍAS AEREAS 4CM GSD', 9.25258), ('LEVANTAMIENTO GEODÉSICOS,', 13.23253), ('TOPOGRÁFICOS Y FOTOGRAMÉTRICOS;', 11.97189), ('ALQUILER DE EQUIPOS', 14.74503)]):
    texts.append(['h', s, X(666.2 + ind), Y(-497.6 - 0.47 - i * 0.78), 0.47, 1, 'l', '#ff0000'])
json.dump({'panel': {'lines': lines, 'fills': fills, 'texts': texts}, 'north': dict(zip(('lines', 'fills', 'texts'), north))}, open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(lines), len(fills), len(texts), sorted({(l[0], l[1]) for l in lines}))
for t in texts: print(t)
