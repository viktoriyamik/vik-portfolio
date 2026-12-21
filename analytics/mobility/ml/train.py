"""Reproduce the mobility model from HSL archives and FMI daily observations."""
import argparse, csv, json, zipfile, re, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
import joblib
P=argparse.ArgumentParser(); P.add_argument('--data',type=Path,required=True); P.add_argument('--output',type=Path,required=True); a=P.parse_args()
a.output.mkdir(parents=True,exist_ok=True)
data=a.data; out=a.output
def fetch(url,p):
    if not p.exists():
        with urllib.request.urlopen(url,timeout=120) as r: p.write_bytes(r.read())
    return p
def aggregate(y):
    cache=data/f'aggregated-{y}.pkl'
    if cache.exists(): return pd.read_pickle(cache)
    z=zipfile.ZipFile(fetch(f'https://dev.hsl.fi/citybikes/od-trips-{y}/od-trips-{y}.zip',data/f'{y}.zip'))
    parts=[]; counts=[]
    for f in z.namelist():
        if not re.search(fr'{y}-0[4-9]\.csv$|{y}-10\.csv$',f): continue
        with z.open(f) as stream:
            for d in pd.read_csv(stream,usecols=[0,1,2,3,4,5],dtype=str,chunksize=250000,encoding='utf-8-sig'):
                d.columns=['departure','arrival','origin','origin_name','destination','destination_name']
                d['date']=pd.to_datetime(d.departure,format='ISO8601',errors='coerce').dt.normalize()
                d['return_date']=pd.to_datetime(d.arrival,format='ISO8601',errors='coerce').dt.normalize()
                d['origin']=pd.to_numeric(d.origin,errors='coerce'); d['destination']=pd.to_numeric(d.destination,errors='coerce')
                valid=d.date.notna()&d.return_date.notna()&d.origin.notna()&d.destination.notna()&d.date.dt.year.eq(y)&d.date.dt.month.between(4,10)&d.return_date.ge(d.date)
                counts.append((len(d),int(valid.sum())))
                d=d[valid]
                for dt,st,n,kind in [('date','origin','origin_name','departures'),('return_date','destination','destination_name','arrivals')]:
                    g=d.groupby([dt,st,n],dropna=False).size().rename('n').reset_index();g.columns=['date','station','name','n']; g['kind']=kind; parts.append(g)
    g=pd.concat(parts).groupby(['date','station','name','kind'],dropna=False).n.sum().reset_index()
    result=(g, int(sum(x[0] for x in counts)), int(sum(x[1] for x in counts)))
    pd.to_pickle(result,cache); return result
def weather(y):
    p=data/f'fmi-{y}.xml'
    q=urllib.parse.urlencode(dict(service='WFS',version='2.0.0',request='getFeature',storedquery_id='fmi::observations::weather::daily::simple',fmisid='100971',starttime=f'{y}-04-01T00:00:00Z',endtime=f'{y}-10-31T23:59:59Z',parameters='tday,rrday'))
    root=ET.parse(fetch('https://opendata.fmi.fi/wfs?'+q,p)).getroot()
    ns={'b':'http://xml.fmi.fi/schema/wfs/2.0'}
    r=[]
    for e in root.findall('.//b:BsWfsElement',ns):
        r.append((e.findtext('b:Time',namespaces=ns)[:10],e.findtext('b:ParameterName',namespaces=ns),float(e.findtext('b:ParameterValue',namespaces=ns))))
    w=pd.DataFrame(r,columns=['date','param','value']).pivot_table(index='date',columns='param',values='value').reset_index();w.date=pd.to_datetime(w.date);w['rrday']=w.rrday.clip(lower=0);return w.rename(columns={'tday':'temperature','rrday':'rain'})
allg=[];summary=[];ws=[]
for y in range(2018,2026):
    g,n,v=aggregate(y);allg.append(g);summary.append({'year':y,'raw':n,'valid':v,'excluded':n-v});ws.append(weather(y));print(y,n,v,len(ws[-1]),flush=True)
g=pd.concat(allg,ignore_index=True)
g=g[g.date.dt.month.between(4,10)&g.date.dt.year.between(2018,2025)].copy()
g['station']=g.station.astype(int)
by=g.groupby(['date','kind']).n.sum().unstack().reset_index()
d=by.merge(pd.concat(ws),on='date',how='left')
d['year']=d.date.dt.year;d['month']=d.date.dt.month;d['weekday']=d.date.dt.weekday;d['day']=d.date.dt.dayofyear;d['weekend']=(d.weekday>=5).astype(int)
features=['month','weekday','day','weekend','temperature','rain']
d=d.dropna(subset=['departures','temperature','rain']).copy()
def estimators():
    return {'Histogram gradient boosting':HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=15,min_samples_leaf=15,l2_regularization=1,random_state=42),'Random forest':RandomForestRegressor(n_estimators=100,max_depth=10,min_samples_leaf=4,n_jobs=2,random_state=42)}
def scores(y,p):
    y=np.asarray(y);p=np.asarray(p);e=p-y
    return {'MAE':round(float(np.abs(e).mean()),2),'RMSE':round(float(np.sqrt(np.mean(e**2))),2),'WAPE':round(float(np.abs(e).sum()/y.sum()),5),'bias':round(float(e.mean()),2)}
tr=d[d.year<=2023];va=d[d.year==2024];te=d[d.year==2025].copy()
assert len(te)>200 and len(va)>200
validation={}
for n,m in estimators().items():
    m.fit(tr[features],tr.departures);validation[n]=scores(va.departures,m.predict(va[features]))
best=min(validation,key=lambda n:validation[n]['MAE'])
m=estimators()[best];fit=d[d.year<=2024];m.fit(fit[features],fit.departures)
te['predicted']=np.maximum(0,m.predict(te[features])).round().astype(int)
baseline=fit.groupby(['month','weekday']).departures.mean();te['baseline']=[round(baseline.loc[(r.month,r.weekday)]) for r in te.itertuples()]
te['error']=(te.predicted-te.departures).abs();te['baseline_error']=(te.baseline-te.departures).abs()
# Station allocation derived strictly from 2023–2024 observations, not the held-out year.
hist=g[g.date.dt.year.between(2023,2024)].copy();hist['month']=hist.date.dt.month;hist['weekend']=(hist.date.dt.weekday>=5).astype(int)
names=hist.sort_values('date').drop_duplicates('station',keep='last').set_index('station').name.fillna('Unnamed').to_dict()
profiles=hist.groupby(['month','weekend','kind','station']).n.sum().reset_index()
profiles['share']=profiles.n/profiles.groupby(['month','weekend','kind']).n.transform('sum')
shares={}
for (month,weekend), q in profiles.groupby(['month','weekend']):
    pivot=q.pivot(index='station',columns='kind',values='share').fillna(0)
    shares[f'{month}-{weekend}']=[{'id':int(i),'name':str(names[i]),'departures':round(float(r.departures),9),'arrivals':round(float(r.arrivals),9)} for i,r in pivot.iterrows()]
# Historical residual interval evaluated on 2024 with the 2018–23 model, before refit.
pre=estimators()[best];pre.fit(tr[features],tr.departures);residual=va.departures-pre.predict(va[features]);lo,hi=np.quantile(residual,[.1,.9])
te['lower']=np.maximum(0,te.predicted+lo).round().astype(int);te['upper']=np.maximum(0,te.predicted+hi).round().astype(int)
metrics={'model':best,'training':'2018–2024 (2024 candidate selection; then refit)','test':'April–October 2025','validation':validation,'test_model':scores(te.departures,te.predicted),'test_baseline':scores(te.departures,te.baseline),'interval_coverage':round(float(((te.departures>=te.lower)&(te.departures<=te.upper)).mean()),4),'test_days':len(te),'weather_days':len(d),'source_rows':summary,'total_valid':sum(r['valid'] for r in summary),'station_profiles':len(names),'interval_residuals':[float(lo),float(hi)]}
testrows=te[['date','month','weekday','temperature','rain','departures','predicted','baseline','lower','upper','error','baseline_error']].copy();testrows.date=testrows.date.dt.strftime('%Y-%m-%d');testrows.to_csv(out/'forecast-2025.csv',index=False)
# Compare station allocation only for observed 2025 stations, with absent predictions explicitly zero.
actual=g[(g.date.dt.year==2025)&(g.kind=='departures')].groupby(['date','station']).n.sum()
stationrows=[]
for r in te.itertuples():
    actualday=actual.loc[r.date] if r.date in actual.index.get_level_values(0) else pd.Series(dtype=float)
    profile={x['id']:x for x in shares[f'{r.month}-{r.weekend}']}
    for i in set(profile)|set(actualday.index):
        p=profile.get(i,{});v=float(r.predicted)*p.get('departures',0);truth=int(actualday.get(i,0));stationrows.append((r.month,i,p.get('name',str(i)),truth,v,abs(truth-v)))
s=pd.DataFrame(stationrows,columns=['month','station_id','station','actual','predicted','absolute_error']).groupby(['month','station_id','station'],as_index=False).sum();s.to_csv(out/'station-forecast-2025.csv',index=False,float_format='%.3f')
metrics['station_WAPE']=round(float(s.absolute_error.sum()/s.actual.sum()),5)
joblib.dump({'model':m,'features':features,'shares':shares,'metrics':metrics},out/'model.joblib',compress=3)
public={'metrics':metrics,'daily':testrows.to_dict(orient='records'),'stations':[{'id':int(i),'name':str(n)} for i,n in sorted(names.items(),key=lambda x:str(x[1]))]}
(out/'evidence.json').write_text(json.dumps(public,ensure_ascii=False,separators=(',',':'),allow_nan=False))
print(json.dumps(metrics,ensure_ascii=False,indent=2),flush=True)
