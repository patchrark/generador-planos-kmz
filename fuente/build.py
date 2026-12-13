import json, re
from lxml import etree
from svgelements import Path, Matrix
S='{http://www.w3.org/2000/svg}'; INK='{http://www.inkscape.org/namespaces/inkscape}label'; XL='{http://www.w3.org/1999/xlink}href'
t=etree.parse('orig.svg'); root=t.getroot()
defs=root.find(S+'defs')
def mat(e):
    m=Matrix(); a=e; ch=[]
    while a is not None and a is not root:
        if a.get('transform'): ch.append(a.get('transform'))
        a=a.getparent()
    for tr in ch: m=m*Matrix(tr)
    return m
glyph_bb={}
def bbox(e):
    m=mat(e); tag=etree.QName(e).localname
    if tag=='path': return (Path(e.get('d'))*m).bbox()
    # glyph: approximate with em box
    x,y=m.point_in_matrix_space((0,0)); sx=abs(m.a) or 1
    return (x,y-sx*0.7,x+sx*0.6,y)
def layer(e):
    for a in e.iterancestors():
        if a.get(INK): return a.get(INK)
KEEP={'MEMBRETE','ARBOL','TORRE_ALTA_TENSION','PUNTO ORDEN C','TORRE','POSTE_1F','POSTE','COTA FOTOGRAMETRICA','TEXTOS'}
inside=lambda b,r:b[0]>=r[0]-.5 and b[1]>=r[1]-.5 and b[2]<=r[2]+.5 and b[3]<=r[3]+.5
LOC=(1850,20,2330,478); MAP=(71,85,1842,1600); NORTH=(200,150,330,400)
# variable text boxes (pt): from DWG align points (middle-left unless noted)
VAR=[]
def ml(x,y,h,n): VAR.append((x-1,y-h*0.75,x+n*h*0.95+2,y+h*0.75))
def mc(x,y,h,n,wf=1): w=n*h*0.5*wf; VAR.append((x-w,y-h*0.7,x+w,y+h*0.7))
ml(1972.5,1425.1,7.27,6); ml(1972.7,1436.9,7.27,5); ml(1972.4,1455.0,7.27,4); ml(1972.6,1483.1,7.27,4)
ml(2120.3,1486.6,7.27,6); ml(2208.6,1429.9,7.27,13); ml(2207.4,1478.9,7.27,14); ml(2271.9,1587.8,6.94,5)
mc(2248.3,1554.8,14.96,4,.85); mc(2098.8,1377.6,11.32,18,1.25); mc(2101.5,1352.2,11.32,20,1.25)
north,panel=[],[]
used=set()
for e in list(root.iter(S+'path',S+'use')):
    if any(a is defs for a in e.iterancestors()): continue
    if layer(e) not in KEEP|{None}: continue
    b=bbox(e)
    if b[2]-b[0]>900 or b[3]-b[1]>900: continue           # sheet frames: redrawn by the page
    if inside(b,LOC): continue
    cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    if any(r[0]<=cx<=r[2] and r[1]<=cy<=r[3] for r in VAR): continue
    if inside(b,MAP):
        if not inside(b,NORTH): continue
        dest=north
    elif b[0]>1850: dest=panel
    else:
        print('unclassified',layer(e),[round(v) for v in b]); continue
    clip=next((a.get('clip-path') for a in e.iterancestors() if a.get('clip-path')),None)
    pass
    for k in list(e.attrib):
        if k.startswith('data-'): del e.attrib[k]
    if e.get(XL):  # inline glyph: svg2pdf draws <use> of glyphs as dots
        g=defs.find(f".//*[@id='{e.get(XL)[1:]}']")
        s=f'<path d="{g.get("d")}" transform="{e.get("transform")}" fill="{e.get("fill") or "#000"}"/>'
    else: s=etree.tostring(e).decode()
    s=re.sub(r'\sxmlns(:\w+)?="[^"]*"','',s)
    dest.append(s)  # page-wide clips only: dropped
dd=[re.sub(r'\sxmlns(:\w+)?="[^"]*"','',etree.tostring(c).decode()) for c in defs if c.get('id') in used]
out={'defs':''.join(dd),'north':''.join(north),'panel':''.join(panel)}
json.dump(out,open('template.json','w'))
print({k:len(v) for k,v in out.items()}, len(north), len(panel))
svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2384" height="1684" viewBox="0 0 2384 1684"><defs>{out["defs"]}</defs><rect width="2384" height="1684" fill="#fff"/>{out["north"]}{out["panel"]}</svg>'
open('tplview.svg','w').write(svg)
