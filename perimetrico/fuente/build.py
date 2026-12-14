# src.html + tpl.json (+ ../../fuente/hershey.json) -> perimetrico/index.html; ubigeo.json is a copy of ../../fuente/ubigeo.json
# lib/ holds LibreDWG compiled to WebAssembly (npm @mlightcad/libredwg-web 0.9.11, dist/ and wasm/), GPL-3.0: see lib/COPYING
import json, shutil, os
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.dirname(here); common = os.path.join(here, '..', '..', 'fuente')
j = lambda p: json.dumps(json.load(open(p)), ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
s = open(os.path.join(here, 'src.html')).read().replace('__TPL__', j(os.path.join(here, 'tpl.json'))).replace('__HERSHEY__', j(os.path.join(common, 'hershey.json')))
open(os.path.join(out, 'index.html'), 'w').write(s)
shutil.copy(os.path.join(common, 'ubigeo.json'), out)
