import pandas as pd, numpy as np, json, zipfile, re, csv, calendar, datetime, sys, pathlib, os
from collections import Counter
data=pathlib.Path('/home/lihvool/mobility-ml-data')
root=pathlib.Path(sys.argv[1]); root.mkdir(parents=True,exist_ok=True)
geo=json.loads(pathlib.Path('/home/lihvool/him-work/stations.json').read_text())
coords={int(f['properties']['ID']):f['geometry']['coordinates'] for f in geo['features'] if str(f['properties']['ID']).isdigit()}
out={}; rows=[]
for y in [int(sys.argv[2])]:
 with zipfile.ZipFile(data/f'{y}.zip') as z:
  for f in sorted(z.namelist()):
   if not re.search(fr'{y}-(0[4-9]|10)\.csv$',f): continue
   k=f[-11:-4]
   with z.open(f) as stream:
    d=pd.read_csv(stream,usecols=range(8),dtype=str,encoding='utf-8-sig')
   d.columns=['departure','arrival','origin','origin_name','destination','destination_name','distance','duration']
   d['departure']=pd.to_datetime(d.departure,format='ISO8601',errors='coerce')
   d['arrival']=pd.to_datetime(d.arrival,format='ISO8601',errors='coerce')
   for c in ['origin','destination']:d[c]=pd.to_numeric(d[c],errors='coerce')
   valid=d.departure.notna()&d.arrival.notna()&d.origin.notna()&d.destination.notna()&d.departure.dt.year.eq(y)&d.departure.dt.month.eq(int(k[-2:]))&d.arrival.dt.normalize().ge(d.departure.dt.normalize())
   bad=int((~valid).sum()); d=d[valid].copy()
   d['origin']=d.origin.astype(int);d['destination']=d.destination.astype(int)
   d['origin_name']=d.origin_name.fillna(d.origin.astype(str));d['destination_name']=d.destination_name.fillna(d.destination.astype(str))
   days={str(dt.date()):int(n) for dt,n in d.groupby(d.departure.dt.normalize()).size().items()}
   # Calendar dates with no records are not asserted as zero demand.
   hours=d.groupby([d.departure.dt.weekday,d.departure.dt.hour]).size()
   hourly=[[int(hours.get((i,h),0)) for h in range(24)] for i in range(7)]
   top=[[str(s),str(t),int(n)] for (s,t),n in d.groupby(['origin_name','destination_name']).size().nlargest(60).items()]
   stations={}
   for t,i,n,off in [('departure','origin','origin_name',0),('arrival','destination','destination_name',1)]:
    dt=d[t]; g=d.groupby(i).size();names=d.drop_duplicates(i).set_index(i)[n]
    am=d[dt.dt.weekday.lt(5)&dt.dt.hour.between(7,9)].groupby(i).size()
    pm=d[dt.dt.weekday.lt(5)&dt.dt.hour.between(16,18)].groupby(i).size()
    for st,count in g.items():
     v=stations.setdefault(int(st),[str(names[st])+' ('+str(st)+')',*coords.get(int(st),[None,None]),0,0,0,0,0,0])
     v[3+off]=int(count);v[5+off]=int(am.get(st,0));v[7+off]=int(pm.get(st,0))
   distance=pd.to_numeric(d.distance,errors='coerce');duration=pd.to_numeric(d.duration,errors='coerce')
   good=distance.ge(0)&duration.ge(0); total=len(d)
   assert total==sum(days.values())==sum(map(sum,hourly))==sum(v[3] for v in stations.values())==sum(v[4] for v in stations.values())
   out[k]=dict(total=total,km=round(float(distance[good].sum())/1000),minutes=round(float(duration[good].mean())/60,1) if good.any() else None,missing=int((~good).sum()),bad=bad,days=days,hours=hourly,stations=list(stations.values()),routes=top)
   for day,n in days.items():
    prev=days.get(str(datetime.date.fromisoformat(day)-datetime.timedelta(days=7)))
    rows.append(['Daily',k,day,'',n,prev,None if prev is None else abs(n-prev)])
   for day,hs in enumerate(hourly):
    for h,n in enumerate(hs):rows.append(['Pulse',k,f'{h:02}:00',f'{day+1} {calendar.day_abbr[day]}',n,0,0])
   for s,t,n in top:rows.append(['Route',k,s+' → '+t,'',n,0,0])
   print(k,total,bad,flush=True)
(root/'mobility.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=True))
with (root/'facts.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f);w.writerow(['Grain','Month','Label','Segment','Count','Reference','Delta']);w.writerows(rows)
print('COMPLETE',len(out),sum(x['total'] for x in out.values()),flush=True)
