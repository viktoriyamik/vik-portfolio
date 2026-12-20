"""Structural and data integrity checks. Run with the rebuilt output directory."""
import io,json,sys,zipfile,base64,zlib,csv,collections
from pathlib import Path
root=Path(sys.argv[1])
raw=json.loads((root/'mobility.json').read_text())
for name in ['Mobility','Operations','Strategy']:
 z=zipfile.ZipFile(root/(name+'.zip'))
 assert z.testzip()==None
 model=json.loads(z.read(name+'.SemanticModel/model.bim'))['model']
 fields=set();names=set();rows={}
 for t in model['tables']:
  tab=t['name']
  for m in t.get('measures',[]):
   assert m['name'].lower() not in names
   names.add(m['name'].lower())
  fields.update(tab+'.'+x['name'] for x in t['columns']+t.get('measures',[]))
  expr=t['partitions'][0]['source']['expression'][1]
  data=expr.split('FromText("')[1].split('", BinaryEncoding')[0].replace('" & "','')
  rows[tab]=list(csv.DictReader(io.StringIO(zlib.decompress(base64.b64decode(data),-15).decode())))
 assert len(rows['Season'])==len(raw)==len(set(r['Period key'] for r in rows['Season']))
 for rel in model['relationships']:
  assert rel['toTable']=='Season'
  assert set(r[rel['fromColumn']] for r in rows[rel['fromTable']])==set(raw)
 for k,d in raw.items():
  def total(tab,f):return sum(int(r[f]) for r in rows[tab] if r['Period key']==k)
  for tab,field in [('Daily','Volume'),('Pulse','Volume'),('Dock','Out'),('Dock','In')]:
   if tab in rows:assert total(tab,field)==d['total']
  if 'Route' in rows:assert total('Route','Volume')==sum(r[-1] for r in d['routes'])
  if 'Daily' in rows:
   vs=list(d['days'].values())
   assert total('Daily','Eligible')==len(vs)-7 and total('Daily','Error')==sum(abs(a-b) for a,b in zip(vs,vs[7:]))
 count=0;areas=collections.defaultdict(list)
 for p in z.namelist():
  if p.endswith('visual.json'):
   v=json.loads(z.read(p));a=v['position'];x,y=a['x'],a['y'];w,h=a['width'],a['height']
   assert 0<=x<x+w<=1600 and 0<=y<y+h<=900
   rects=areas[p.split('/')[3]]
   for X,Y,W,H in rects:assert X+W<=x or Y+H<=y or x+w<=X or y+h<=Y
   rects.append((x,y,w,h))
   if 'query' not in v['visual']:continue
   count+=1
   q=v['visual']['query']
   for role in q['queryState'].values():
    for item in role['projections']:
     assert item['queryRef'] in fields
     ref=next(iter(item['field'].values()))
     assert ref['Expression']['SourceRef']['Entity']+'.'+ref['Property']==item['queryRef']
 print(name,len(areas),'pages',len(names),'measures',count,'data visuals')
