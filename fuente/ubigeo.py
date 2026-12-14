# INEI district limits (github.com/juaneladio/peru-geojson, peru_distrital_simple + peru_provincial_simple) -> ubigeo.json:
# {n:[[dep,prov,dist],...], g:[rings,...]} with ring = [x0,y0,dx,dy,...] in integers of 1e-4 degree (delta-encoded).
# 8 districts have no geometry in the source: they get their province's outline and go LAST, so they only
# catch points that no other district of the province holds (the gap they leave)
import json, os
d = json.load(open('dist.geojson')); pv = json.load(open('prov.geojson'))
pk = {(f['properties']['FIRST_NOMB'], f['properties']['NOMBPROV']): f['geometry'] for f in pv['features']}
def pack(g):
    polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    rings = []
    for poly in polys:
        for ring in poly:
            px = py = None; out = []
            for x, y in ring:
                ix, iy = round(x * 1e4), round(y * 1e4)
                if (ix, iy) == (px, py): continue
                out += [ix, iy] if px is None else [ix - px, iy - py]
                px, py = ix, iy
            if len(out) >= 6: rings.append(out)
    return rings
names, geoms, late = [], [], []
for f in d['features']:
    p = f['properties']; n = [p['NOMBDEP'], p['NOMBPROV'], p['NOMBDIST']]
    if f['geometry']: names.append(n); geoms.append(pack(f['geometry']))
    else: late.append((n, pack(pk[(p['NOMBDEP'], p['NOMBPROV'])])))
for n, g in late: names.append(n); geoms.append(g)
json.dump({'n': names, 'g': geoms, 'late': len(late)}, open('ubigeo.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(names), 'late', len(late), os.path.getsize('ubigeo.json'))
