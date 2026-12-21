"""Loopback-only FastAPI service; nginx exposes only two read-only endpoints."""
import os, datetime, math
from pathlib import Path
from typing import Annotated
import joblib
import pandas as pd
from fastapi import FastAPI, Query, HTTPException
artifact=joblib.load(Path(os.environ['MOBILITY_MODEL']))
app=FastAPI(title='Helsinki Mobility Lab',docs_url=None,redoc_url=None,openapi_url=None)
@app.get('/api/mobility/health')
def health():return {'status':'ok','model':artifact['metrics']['model'],'test_days':artifact['metrics']['test_days']}
@app.get('/api/mobility/predict')
def predict(date: datetime.date, temperature: Annotated[float,Query(ge=-5,le=30)], rain: Annotated[float,Query(ge=0,le=40)], station: Annotated[int,Query(ge=0,le=99999)]=0):
    if date.year!=2027 or not 4<=date.month<=10:raise HTTPException(422,'Choose April–October 2027.')
    weekend=int(date.weekday()>=5)
    features=pd.DataFrame([[date.month,date.weekday(),date.timetuple().tm_yday,weekend,temperature,rain]],columns=artifact['features'])
    total=max(0,float(artifact['model'].predict(features)[0]))
    lo,hi=artifact['metrics']['interval_residuals']
    profile=artifact['shares'][f'{date.month}-{weekend}']
    rows=[]
    for p in profile:
        dep=total*p['departures'];arr=total*p['arrivals']
        rows.append(dict(id=p['id'],name=p['name'],departures=round(dep,1),arrivals=round(arr,1),net=round(arr-dep,1)))
    chosen=next((x for x in rows if x['id']==station),None)
    return dict(date=date.isoformat(),temperature=temperature,rain=rain,total=round(total),lower=round(max(0,total+lo)),upper=round(max(0,total+hi)),station=chosen,losses=sorted(rows,key=lambda x:x['net'])[:7],gains=sorted(rows,key=lambda x:-x['net'])[:7],activeStations=len(rows))
