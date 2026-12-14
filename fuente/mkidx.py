import json
s=open('/home/claude/plano/src.html').read()
j=lambda p: json.dumps(json.load(open(p)),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
s=s.replace('__TPL__',j('template.json')).replace('__HERSHEY__',j('hershey.json')).replace('__CAD__',j('cad.json')).replace('__UBIGEO__',j('ubigeo.json'))
open('/home/claude/plano/index.html','w').write(s)
