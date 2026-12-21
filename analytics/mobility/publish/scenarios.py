import pandas as pd,numpy as np,joblib,datetime,calendar,xml.etree.ElementTree as ET
from pathlib import Path
d=Path('/home/lihvool/mobility-ml-data')
a=joblib.load(d/'results/model.joblib')
ns={'b':'http://xml.fmi.fi/schema/wfs/2.0'}
r=[]
for y in range(2018,2025):
 for e in ET.parse(d/f'fmi-{y}.xml').getroot().findall('.//b:BsWfsElement',ns):
  r.append((e.findtext('b:Time',namespaces=ns)[:10],e.findtext('b:ParameterName',namespaces=ns),float(e.findtext('b:ParameterValue',namespaces=ns))))
w=pd.DataFrame(r,columns=['date','parameter','value']).pivot_table(index='date',columns='parameter',values='value').reset_index()
w['month']=pd.to_datetime(w.date).dt.month;w['rrday']=w.rrday.clip(lower=0)
frames=[]
for label,tq,rq in [('Typical',.5,.5),('Cool / wet',.25,.75),('Warm / dry',.75,.25)]:
 dates=pd.date_range('2027-04-01','2027-10-31')
 rows=[]
 for date in dates:
  m=w[w.month==date.month]
  rows.append([date.month,date.weekday(),date.dayofyear,int(date.weekday()>=5),float(m.tday.quantile(tq)),float(m.rrday.quantile(rq))])
 x=pd.DataFrame(rows,columns=a['features']);p=a['model'].predict(x).clip(min=0)
 lo,hi=a['metrics']['interval_residuals']
 frames.append(pd.DataFrame({'date':dates.strftime('%Y-%m-%d'),'month':[f'{x:02} {calendar.month_abbr[x]}' for x in dates.month],'scenario':label,'temperature':x.temperature,'rain':x.rain,'prediction':np.rint(p).astype(int),'lower':np.rint(np.maximum(0,p+lo)).astype(int),'upper':np.rint(np.maximum(0,p+hi)).astype(int)}))
out=pd.concat(frames);assert len(out)==642 and out.prediction.ge(0).all()
out.to_csv(d/'publish/scenario-2027.csv',index=False)
print(out.groupby('scenario').prediction.sum())
