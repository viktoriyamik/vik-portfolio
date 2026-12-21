import json,zipfile,base64,zlib,sys,collections,re,graphlib,math
from pathlib import Path
r=Path(sys.argv[1]); z=zipfile.ZipFile(r/'Helsinki.zip')
assert z.testzip() is None
model=json.loads(z.read('HIM05/Helsinki.SemanticModel/model.bim'))['model']
rows={}; fields=set(); names=set(); exprs={}
for t in model['tables']:
 cols=[c['name'] for c in t['columns']]
 for n in t.get('measures',[]):
  assert n['name'].lower() not in names,n['name'];names.add(n['name'].lower());exprs[n['name']]=n['expression']
 fields.update(t['name']+'.'+n for n in cols+[n['name'] for n in t.get('measures',[])])
 b=t['partitions'][0]['source']['expression'][0].split('FromText("')[1].split('", BinaryEncoding')[0].replace('" & "','')
 rows[t['name']]=[dict(zip(cols,x)) for x in json.loads(zlib.decompress(base64.b64decode(b),-15))]
deps={n:set(re.findall(r"(?<![a-zA-Z0-9_'])\[([^\]]+)\]",e)) for n,e in exprs.items()}
assert all(v<=set(exprs) for v in deps.values()),{k:v-set(exprs) for k,v in deps.items() if v-set(exprs)}
assert len(list(graphlib.TopologicalSorter(deps).static_order()))==len(names)
expected=json.loads((r/'mobility.json').read_text())
assert len(expected)==56 and len(rows['Season'])==56
totals=collections.defaultdict(int)
for k,v in expected.items():
 for tab,field in [('Daily','Volume'),('Pulse','Volume'),('Dock','Out'),('Dock','In')]:
  assert sum(int(x[field]) for x in rows[tab] if x['Period key']==k)==v['total'],(k,tab)
 totals[k[:4]]+=v['total']
 assert set(x['Period key'] for x in rows['Daily'])==set(expected)
assert len(rows['MLForecast'])==214
assert len(rows['ML2027'])==642
assert len({(x['Date'],x['Scenario']) for x in rows['ML2027']})==642
pages=json.loads(z.read('HIM05/Helsinki.Report/definition/pages/pages.json'))['pageOrder']
with zipfile.ZipFile('/home/lihvool/viki/public/power-bi/Helsinki-OneClick.zip') as old:
 oldpages=json.loads(old.read('HIM05/Helsinki.Report/definition/pages/pages.json'))['pageOrder']
 assert pages[:7]==oldpages and len(pages)==8
areas=collections.defaultdict(list);count=0
for p in z.namelist():
 if not p.endswith('visual.json'):continue
 v=json.loads(z.read(p));a=v['position'];x,y,w,h=[a[i] for i in ['x','y','width','height']]
 assert 0<=x<x+w<=1600 and 0<=y<y+h<=900
 rects=areas[p.split('/')[4]]
 for X,Y,W,H in rects:assert X+W<=x or Y+H<=y or x+w<=X or y+h<=Y,(p,x,y,w,h,X,Y,W,H)
 rects.append((x,y,w,h))
 for role in v['visual'].get('query',{}).get('queryState',{}).values():
  for item in role['projections']:
   assert item['queryRef'] in fields,item['queryRef']
 if 'query' in v['visual']:count+=1
print('VERIFIED',len(pages),'pages',count,'data visuals',len(names),'measures',sum(totals.values()),'actual trips',dict(totals))
print('Table rows', {k:len(v) for k,v in rows.items()})
print('2025 observed total',sum(x['Actual'] for x in rows['MLForecast']),'2025 historical total',totals['2025'])
print('2027 scenario totals',{s:sum(x['Prediction'] for x in rows['ML2027'] if x['Scenario']==s) for s in ['Typical','Cool / wet','Warm / dry']})
