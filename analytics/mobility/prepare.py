"""Run in a working directory with Python 3.11+. Pass the website output directory."""
import csv, json, sys, urllib.request, collections, datetime, pathlib
root=pathlib.Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=True)
def fetch(name,url):
    p=pathlib.Path(name)
    if not p.exists():
        urllib.request.urlretrieve(url,p)
    return p
geo=json.loads(fetch('stations.json','https://services1.arcgis.com/sswNXkUiRoWtrx0t/arcgis/rest/services/Helsingin_ja_Espoon_kaupunkipy%C3%B6r%C3%A4asemat_avoin/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson').read_text())
coords={int(f['properties']['ID']):f['geometry']['coordinates'] for f in geo['features'] if str(f['properties']['ID']).isdigit()}
out={}
rows=[]
for year in (2023,2024):
 for month in (5,6,7):
    key=f'{year}-{month:02}'
    f=fetch(key+'.csv',f'https://dev.hsl.fi/citybikes/od-trips-{year}/{key}.csv')
    hourly=[[0]*24 for _ in range(7)]
    daily=collections.Counter()
    routes=collections.Counter()
    stations={}
    meters=seconds=bad=missing=0
    with f.open(encoding='utf-8-sig') as file:
        reader=csv.reader(file);next(reader)
        for row in reader:
            try:
                d,e,i,s,j,t,m,l=row
                x=datetime.datetime.fromisoformat(d);y=datetime.datetime.fromisoformat(e)
                i=int(i);j=int(j)
            except ValueError:
                bad+=1;continue
            hourly[x.weekday()][x.hour]+=1
            daily[d[:10]]+=1
            routes[s,t]+=1
            try:
                a,b=int(float(m)),int(float(l))
                if min(a,b)<0:raise ValueError
                meters+=a;seconds+=b
            except ValueError:missing+=1
            for z,k,name,offset in [(x,i,s,0),(y,j,t,1)]:
                if k not in stations:stations[k]=[name,*coords.get(k,[None,None]),0,0,0,0,0,0]
                v=stations[k]
                v[3+offset]+=1
                if z.weekday()<5:
                    if 7<=z.hour<10:v[5+offset]+=1
                    if 16<=z.hour<19:v[7+offset]+=1
    days=dict(sorted(daily.items()))
    total=sum(days.values())
    top=[[s,t,n] for (s,t),n in routes.most_common(60)]
    assert total==sum(v[3] for v in stations.values())==sum(v[4] for v in stations.values())
    out[key]=dict(total=total,km=round(meters/1000),minutes=round(seconds/60/(total-missing),1),missing=missing,bad=bad,days=days,hours=hourly,stations=list(stations.values()),routes=top)
    for date,n in days.items():
        prev=days.get(str(datetime.date.fromisoformat(date)-datetime.timedelta(days=7)))
        rows.append(['Daily',key,date,'',n,prev,abs(n-prev) if prev!=None else None])
    for day,hours in enumerate(hourly):
        for h,n in enumerate(hours):rows.append(['Pulse',key,f'{h:02}:00',('1 Mon','2 Tue','3 Wed','4 Thu','5 Fri','6 Sat','7 Sun')[day],n,0,0])
    for s,t,n in top:rows.append(['Route',key,s+' → '+t,'',n,0,0])
    for name,lon,lat,*vs in stations.values():
        for h,period in enumerate(['Station','Morning','Evening']):
            dep,arr=vs[2*h:2*h+2]
            rows.append([period,key,name,'',dep,arr,arr-dep])
    print(key,total,missing,bad,len(stations),sum(v[1]!=None for v in stations.values()),top[0])
(root/'mobility.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
with (root/'facts.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f);w.writerow(['Grain','Month','Label','Segment','Count','Reference','Delta']);w.writerows(rows)

