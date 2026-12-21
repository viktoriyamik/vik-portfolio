"""Generate three portable PBIP projects and the portfolio artwork."""
from pathlib import Path
import base64,zlib,json,sys,zipfile,hashlib
root=Path(sys.argv[1])
d=json.loads((root/'mobility.json').read_text())['2024-06']
circles=''
for s,x,y,dep,arr,a,b,*rest in sorted(d['stations'],key=lambda v:abs(v[6]-v[5])):
 if x:
    color='#9ef5c2' if b>=a else '#ff9276'
    circles+=f'<circle cx="{(x-24.72)*1940+62:.1f}" cy="{515-(y-60.145)*3700:.1f}" r="{3+abs(a-b)**.5*.65:.1f}" fill="{color}" stroke="#0c2538"/>'
(root/'cover.svg').write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 625"><rect width="1000" height="625" fill="#0c2538"/><defs><pattern id="g" width="70" height="70" patternUnits="userSpaceOnUse"><path d="M70 0H0V70" fill="none" stroke="#264257"/></pattern></defs><rect width="1000" height="625" fill="url(#g)"/>{circles}<g fill="white" font-family="Arial,sans-serif"><text x="44" y="52" letter-spacing="3" font-size="18" fill="#9ef5c2">WEEKDAYS / 07–10</text><text x="40" y="126" font-size="68" letter-spacing="-3">469,132</text><text x="45" y="160" font-size="21">trips in June 2024</text><text x="44" y="575" font-size="32">Helsinki in Motion</text><text x="636" y="575" fill="#9ef5c2" font-size="21">+ Net gain</text><text x="804" y="575" fill="#ff9276" font-size="21">− Net loss</text></g></svg>""")
data=''
schema='https://developer.microsoft.com/json-schemas/fabric/item/'
def uid(s):return hashlib.sha256(s.encode()).hexdigest()[:20]
def save(path,kind,**props):
 if kind:props={'$schema':schema+kind+'/schema.json',**props}
 files[path]=json.dumps(props,indent=2,ensure_ascii=False)
import io,csv,uuid,datetime
from collections import Counter
import split
monthly=json.loads((root/'mobility.json').read_text())
raw=list(csv.DictReader((root/'facts.csv').open()))
def make_table(name,cols,rows,metrics):
    # Single immutable data expression. No references to queries, steps or files.
    payload=json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    block=base64.b64encode(zlib.compress(payload,9)[2:-4]).decode()
    joined='" & "'.join(block[i:i+10000] for i in range(0,len(block),10000))
    types={'string':'type text','int64':'Int64.Type','double':'type number'}
    cast=','.join('{"'+n+'",'+types[k]+'}' for n,k in cols.items())
    m=['Table.TransformColumnTypes(Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("'+joined+'", BinaryEncoding.Base64), Compression.Deflate)),{'+','.join('"'+n+'"' for n in cols)+'}),{'+cast+'},"en-US")']
    columns=[dict(name=n,dataType=k,sourceColumn=n,summarizeBy='none',isHidden=(n=='Period key' or k!='string')) for n,k in cols.items()]
    measures=[dict(name=n,expression=v[0],**({'formatString':v[1]} if v[1] else {})) for n,v in metrics.items()]
    for measure in measures:
        # Apply the linked period at the fact grain. Year comparisons override slicers upstream.
        if measure['name'] not in ['Trips 2024','Trips 2025','Volume change','Year change','Growth','Cost per move']:
            expr=measure['expression']
            if measure['name'] in ['Rank','Scale','Swing']:
                base={'Rank':'Journeys','Scale':'Departures','Swing':'Departures'}[measure['name']]
                expr='IF(NOT ISBLANK(['+base+']),'+expr+')'
            measure['expression']=f"CALCULATE({expr}, KEEPFILTERS(TREATAS(VALUES('Season'[Period key]), '{name}'[Period key])))"
    return dict(name=name,columns=columns,measures=measures,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=m))])
S='string';I='int64';F='double'
num='#,0'; signed='+#,0;-#,0;0';pct='0.0%'
months={'04':'Apr','05':'May','06':'Jun','07':'Jul','08':'Aug','09':'Sep','10':'Oct'}
period=make_table('Season',{'Period key':S,'Year':S,'Month':S},[(k,k[:4],k[5:]+'  '+months[k[5:]]) for k in monthly],{})
period['columns'][0]['isHidden']=False
daily=[];pulse=[];routes=[];stations=[]
for row in raw:
    k=row['Month'];v=int(row['Count']);l=row['Label'];g=row['Grain']
    if g=='Daily':
        dt=datetime.date.fromisoformat(l)
        daily.append([k,l,l[-2:],k[5:]+'-'+l[-2:],str(dt.weekday()+1)+' '+dt.strftime('%a'),'Weekday' if dt.weekday()<5 else 'Weekend',v,row['Reference'] or 0,row['Delta'] or 0,int(bool(row['Reference']))])
    if g=='Pulse':
        h=int(l[:2]);pulse.append([k,l,row['Segment'],'Weekday' if row['Segment'][0]<'6' else 'Weekend',('Night' if h<6 else 'Morning' if h<10 else 'Midday' if h<16 else 'Evening' if h<20 else 'Late'),v])
    if g=='Route':
        a,b=l.split(' → ',1);routes.append([k,l,a,b,'Loop' if a==b else 'One way',v])
for k,mth in monthly.items():
    for n,x,y,dep,ret,am,ar,pm,pr in mth['stations']:
        stations.append([k,n,x,y,dep,ret,am,ar,pm,pr,'Net gain' if ret>dep else 'Net loss' if ret<dep else 'Balanced','Gain' if ar>=am else 'Loss','Gain' if pr>=pm else 'Loss',max(0,am-ar)])
def totals(t,**kwargs):return {key:("SUM('"+t+"'["+value+"])",num) for key,value in kwargs.items()}
dm=totals('Daily',Trips='Volume')
dm.update({'Days':("COUNTROWS('Daily')",num),'Daily average':('DIVIDE([Trips],[Days])',num),'Peak day':("MAX('Daily'[Volume])",num),'Weekend share':("""DIVIDE(CALCULATE([Trips],'Daily'[Day type]="Weekend"),[Trips])""",pct),'Prior week':("""CALCULATE(SUM('Daily'[Baseline]),'Daily'[Eligible]=1)""",num),'Test actual':("""CALCULATE([Trips],'Daily'[Eligible]=1)""",num),'Absolute error':("SUM('Daily'[Error])",num),'MAE':("DIVIDE([Absolute error],SUM('Daily'[Eligible]))",num),'WAPE':("DIVIDE([Absolute error],[Test actual])",pct),'Baseline days':("SUM('Daily'[Eligible])",num),'Bias':('[Prior week]-[Test actual]',signed),'Forecast fit':("""IF([Baseline days]>0,1-[WAPE])""",pct)})
for yr in ('2024','2025'):
    dm['Trips '+yr]=('CALCULATE([Trips],\'Season\'[Year]="'+yr+'")',num)
dm['Year change']=('DIVIDE([Trips 2025]-[Trips 2024],[Trips 2024])','+0.0%;-0.0%;0.0%')
dm['Demand per day']=('DIVIDE([Trips],[Days])',num)
dm['Peak date']=("CONCATENATEX(TOPN(1,VALUES('Daily'[Date]),[Trips],DESC,'Daily'[Date],ASC),'Daily'[Date])",'')
dm['Volume change']=('[Trips 2025]-[Trips 2024]',signed)
dm['Daily brief']=(""""Peak day    " & [Peak date] & "      /      " & FORMAT([Peak day],"#,0") & " departures       •       Weekend share    " & FORMAT([Weekend share],"0.0%")""",'')
dailyT=make_table('Daily',dict(zip(['Period key','Date','Day','Month day','Weekday','Day type','Volume','Baseline','Error','Eligible'],[S]*6+[I]*4)),daily,dm)
pm=totals('Pulse',Rides='Volume')
pm.update({'Morning share':("""DIVIDE(CALCULATE([Rides],'Pulse'[Window]="Morning"),[Rides])""",pct),'Evening share':("""DIVIDE(CALCULATE([Rides],'Pulse'[Window]="Evening"),[Rides])""",pct),'Peak hour':("""CONCATENATEX(TOPN(1,VALUES('Pulse'[Hour]),[Rides],DESC,'Pulse'[Hour],ASC),'Pulse'[Hour])""",''),'Hourly share':("DIVIDE([Rides],CALCULATE([Rides],ALLSELECTED('Pulse'[Hour])))",pct)})
pulseT=make_table('Pulse',{'Period key':S,'Hour':S,'Weekday':S,'Day type':S,'Window':S,'Volume':I},pulse,pm)
rm=totals('Route',Journeys='Volume')
rm.update({'Distinct routes':("DISTINCTCOUNT('Route'[Connection])",num),'Origins':("DISTINCTCOUNT('Route'[Origin])",num),'Destinations':("DISTINCTCOUNT('Route'[Destination])",num),'Route share':("DIVIDE([Journeys],CALCULATE([Journeys],ALLSELECTED('Route'[Connection])))",pct),'Rank':("RANKX(ALLSELECTED('Route'[Connection]),[Journeys],,DESC,Dense)",num)})
routeT=make_table('Route',{'Period key':S,'Connection':S,'Origin':S,'Destination':S,'Trip type':S,'Volume':I},routes,rm)
sm=totals('Dock',Departures='Out',Returns='In',**{'AM out':'Start AM','AM in':'End AM','PM out':'Start PM','PM in':'End PM','Deficit':'Shortfall'})
sm.update({'Stations':("DISTINCTCOUNT('Dock'[Station])",num),'Net':('[Returns]-[Departures]',signed),'AM net':('[AM in]-[AM out]',signed),'PM net':('[PM in]-[PM out]',signed),'Activity':('[Returns]+[Departures]',num),'Magnitude':('ABS([Net])',num),'AM gap':('ABS([AM net])',num),'Longitude':("AVERAGE('Dock'[X])",'0.0000'),'Latitude':("AVERAGE('Dock'[Y])",'0.0000'),'Busiest':("MAXX(VALUES('Dock'[Station]),[Departures])",num),'AM gains':("SUMX('Dock',MAX(0,'Dock'[End AM]-'Dock'[Start AM]))",num),'PM deficit':("SUMX('Dock',MAX(0,'Dock'[Start PM]-'Dock'[End PM]))",num),'Flow share':("DIVIDE([Departures],CALCULATE([Departures],ALLSELECTED('Dock'[Station])))",pct)})
dockcols=dict(zip(['Period key','Station','X','Y','Out','In','Start AM','End AM','Start PM','End PM','Balance','Morning','Evening','Shortfall'],[S,S,F,F]+[I]*6+[S]*3+[I]))
sm['Largest loss']=("CONCATENATEX(TOPN(1,VALUES('Dock'[Station]),[AM net],ASC,'Dock'[Station],ASC),'Dock'[Station])",'')
sm['Largest gain']=("CONCATENATEX(TOPN(1,VALUES('Dock'[Station]),[AM net],DESC,'Dock'[Station],ASC),'Dock'[Station])",'')
sm['Scale']=('REPT(UNICHAR(9608),ROUND(8*DIVIDE([Departures],MAXX(ALLSELECTED(Dock[Station]),[Departures])),0))','')
sm['Swing']=('IF([AM net]<0 && [PM net]>0,"Loss to gain",IF([AM net]>0 && [PM net]<0,"Gain to loss","—"))','')
dock=make_table('Dock',dockcols,stations,sm)
growth=make_table('Assumption',{'Demand':S,'Rate':I},[[f'{i:+d}%',i] for i in [-20,-10,0,10,20,30,40]],{})
cost=make_table('Budget',{'Unit cost':S,'Euros':I},[['€'+str(i),i] for i in range(1,10)],{})
scenario=make_table('Dock',dockcols,stations,{**sm,'Growth':("DIVIDE(SELECTEDVALUE('Assumption'[Rate],10),100)",'+0%;-0%;0%'),'Cost per move':("SELECTEDVALUE('Budget'[Euros],3)",'€0'),'Moves':('ROUND([Deficit]*(1+[Growth]),0)',num),'Spend':('[Moves]*[Cost per move]','€#,0'),'Demand estimate':('ROUND([Departures]*(1+[Growth]),0)',num)})
# Independent forecast tables, not linked to the original 2023–2024 Season.
ml_enabled='--ml' in sys.argv
if ml_enabled:
    import calendar
    mlrows=[]
    for r in csv.DictReader((root/'forecast-2025.csv').open()):
        mlrows.append([r['date'],r['date'],r['month'].zfill(2)+' '+calendar.month_abbr[int(r['month'])],calendar.day_abbr[int(r['weekday'])],float(r['temperature']),float(r['rain']),int(r['departures']),int(r['predicted']),int(r['baseline']),int(r['lower']),int(r['upper']),int(r['error']),int(r['baseline_error'])])
    mlmetrics={'Actual trips':("SUM('MLForecast'[Actual])",num),'Model trips':("SUM('MLForecast'[Prediction])",num),'Baseline trips':("SUM('MLForecast'[Baseline])",num),'Lower bound':("SUM('MLForecast'[Lower])",num),'Upper bound':("SUM('MLForecast'[Upper])",num),'Test days':("COUNTROWS('MLForecast')",num),'Model MAE':("AVERAGE('MLForecast'[Abs error])",num),'Model WAPE':("DIVIDE(SUM('MLForecast'[Abs error]),[Actual trips])",pct),'Baseline WAPE':("DIVIDE(SUM('MLForecast'[Baseline error]),[Actual trips])",pct),'Model bias':("AVERAGEX('MLForecast','MLForecast'[Prediction]-'MLForecast'[Actual])",signed),'Coverage':("DIVIDE(COUNTROWS(FILTER('MLForecast','MLForecast'[Actual]>='MLForecast'[Lower] && 'MLForecast'[Actual]<='MLForecast'[Upper])),[Test days])",pct),'Error':("SUM('MLForecast'[Abs error])",num)}
    mlf=make_table('MLForecast',dict(zip(['Period key','Date','Month','Weekday','Temperature','Rain','Actual','Prediction','Baseline','Lower','Upper','Abs error','Baseline error'],[S,S,S,S,F,F,I,I,I,I,I,I,I])),mlrows,{})
    mlf['measures']=[dict(name=k,expression=v[0],formatString=v[1]) for k,v in mlmetrics.items()]
    mlst=[]
    for r in csv.DictReader((root/'station-forecast-2025.csv').open()):
        mlst.append([r['month'].zfill(2)+' '+calendar.month_abbr[int(r['month'])],r['station']+' ('+r['station_id']+')',float(r['actual']),float(r['predicted']),float(r['absolute_error'])])
    mls=make_table('MLStation',{'Period key':S,'Station':S,'Actual':F,'Prediction':F,'Abs error':F},mlst,{})
    stmetrics={'Station actual':"SUM('MLStation'[Actual])",'Station predicted':"SUM('MLStation'[Prediction])",'Station error':"SUM('MLStation'[Abs error])"}
    mls['measures']=[dict(name=k,expression="CALCULATE("+v+",TREATAS(VALUES('MLForecast'[Month]),'MLStation'[Period key]))",formatString=num) for k,v in stmetrics.items()]
    # 2027 weather scenarios use the same frozen, independently tested model as the website.
    frows=[]
    for r in csv.DictReader((root/'scenario-2027.csv').open()):
        frows.append([r['date'],r['date'],r['month'],r['scenario'],float(r['temperature']),float(r['rain']),int(r['prediction']),int(r['lower']),int(r['upper'])])
    f27=make_table('ML2027',dict(zip(['Period key','Date','Month','Scenario','Temperature','Rain','Prediction','Lower','Upper'],[S,S,S,S,F,F,I,I,I])),frows,{})
    scen27=make_table('Scenario2027',{'Scenario':S},[['Typical'],['Cool / wet'],['Warm / dry']],{})
    selection='SELECTEDVALUE(\'Scenario2027\'[Scenario],"Typical")'
    fmetrics={'2027 trips':"SUM('ML2027'[Prediction])",'2027 mean daily':"AVERAGE('ML2027'[Prediction])",'2027 peak day':"MAX('ML2027'[Prediction])",'2027 days':"COUNTROWS('ML2027')",'2027 temperature':"AVERAGE('ML2027'[Temperature])",'2027 rain':"AVERAGE('ML2027'[Rain])",'2027 lower daily':"AVERAGE('ML2027'[Lower])",'2027 upper daily':"AVERAGE('ML2027'[Upper])"}
    f27['measures']=[dict(name=k,expression=f"VAR Chosen = {selection} RETURN CALCULATE({v},'ML2027'[Scenario]=Chosen)",formatString='0.0' if k in ['2027 temperature','2027 rain'] else num) for k,v in fmetrics.items()]
    for sc in ['Typical','Cool / wet','Warm / dry']:
        f27['measures'].append(dict(name=sc+' trips',expression=f"CALCULATE(SUM('ML2027'[Prediction]),'ML2027'[Scenario]=\"{sc}\")",formatString=num))
navy='#102938';blue='#285EA6';teal='#007367';coral='#BD4A34';purple='#314C65';white='#FFFFFF';muted='#40596A';paper='#EAF0F2'
palette=[teal,blue,'#EA8463','#9172CD','#E8B246','#60B6D7','#526375']
def lit(v):
    if type(v)==bool:s=str(v).lower()
    elif type(v)==int:s=str(v)+'D'
    else:s="'"+str(v).replace("'","''")+"'"
    return {'expr':{'Literal':{'Value':s}}}
def color(c):return {'solid':{'color':lit(c)}}
def prop(**kw):return [{'properties':kw}]
def box(bg):
    return {'background':prop(show=lit(True),color=color(bg),transparency=lit(0)),'border':prop(show=lit(False)),'visualHeader':prop(show=lit(False))}
def add(x,y,w,h,body):
    global order
    order+=1
    key=uid(page+str(order))
    save(folder+'visuals/'+key+'/visual.json','report/definition/visualContainer/2.1.0',name=key,position=dict(x=x,y=y,width=w,height=h,z=order,tabOrder=order),visual=body)
def text(x,y,w,h,label,sz=12,bg=navy,ink=white,bold=True,align='left'):
    style=dict(fontFamily='Segoe UI',fontSize=str(sz)+'pt',color=ink,fontWeight='bold' if bold else 'normal')
    paragraph=dict(textRuns=[dict(value=label,textStyle=style)],horizontalTextAlignment=align)
    add(x,y,w,h,dict(visualType='textbox',objects={'general':prop(paragraphs=[paragraph])},visualContainerObjects=box(bg)))
def field(s):
    entity,n=s.split('.',1)
    typ='Column' if n in cols[entity] else 'Measure'
    if typ=='Measure':assert n in meas[entity],s
    return {typ:dict(Expression=dict(SourceRef=dict(Entity=entity)),Property=n)}
def viz(typ,x,y,w,h,roles,objects=None,sort=None,bg=white,alt=''):
    q={'queryState':{r:{'projections':[dict(field=field(a),queryRef=a,nativeQueryRef=a.split('.')[1]) for a in fs]} for r,fs in roles.items()}}
    if sort:q['sortDefinition']=dict(sort=[dict(field=field(sort[0]),direction=sort[1])])
    vc=box(bg);vc['title']=prop(show=lit(False))
    if alt:vc['general']=prop(altText=lit(alt))
    add(x,y,w,h,dict(visualType=typ,query=q,objects=objects or {},visualContainerObjects=vc))
def slicer(x,y,w,s,caption):
    text(x,y,w,30,'  '+caption,10,navy,'#B2ECDC')
    viz('slicer',x,y+30,w,53,{'Values':[s]},dict(data=prop(mode=lit('Tile' if s in ('Season.Year','Season.Month','MLForecast.Month','ML2027.Month','Scenario2027.Scenario') else 'Dropdown')),header=prop(show=lit(False)),items=prop(fontColor=color(navy),textSize=lit(10 if s in ('Season.Year','Season.Month','MLForecast.Month','ML2027.Month','Scenario2027.Scenario') else 12))),alt=caption)
def metric(i,label,s):
    x=20+i*393
    dark=[navy,teal,blue,navy][i]
    bg=[navy,'#D6F4E9','#E0EBFE',white][i]
    ink=white if i==0 else dark
    text(x,103,381,36,'  '+label,12,bg,ink)
    viz('card',x,139,381,78,{'Values':[s]},dict(labels=prop(color=color(ink),fontSize=lit(16 if s.startswith('Dock.Largest') else 30),labelDisplayUnits=lit(1)),categoryLabels=prop(show=lit(False))),bg=bg,alt=label)
def panel(a,title):
    x,y,w,h=a
    text(x,y,w,37,'  '+title,12,white,navy)
    return (x,y+37,w,h-37)
A=(20,232,734,292);B=(20,538,734,318);C=(768,232,308,292);D=(768,538,308,318);E=(1090,232,490,624)
def plot(slot,title,typ,cat,ys,series=None,rank=False,c=teal):
    r={'Category':[cat],'Y':ys}
    if series:r['Series']=[series]
    ob=dict(categoryAxis=prop(show=lit(True),showAxisTitle=lit(False),fontSize=lit(10),labelColor=color(muted)),valueAxis=prop(show=lit(True),showAxisTitle=lit(False),fontSize=lit(10),labelColor=color(muted),gridlineColor=color('#E3EAF0')),legend=prop(show=lit(len(ys)>1 or bool(series)),position=lit('TopCenter'),showTitle=lit(False),fontSize=lit(10)))
    if len(ys)==1 and not series:ob['dataPoint']=prop(defaultColor=color(c))
    if typ in ['lineChart','areaChart']:ob['lineStyles']=prop(strokeWidth=lit(3),showMarker=lit(False))
    viz(typ,*panel(slot,title),r,ob,(ys[0],'Descending') if rank else (cat,'Ascending'),alt=title)
def ring(slot,title,cat,m):
    viz('donutChart',*panel(slot,title),{'Category':[cat],'Y':[m]},dict(legend=prop(show=lit(True),position=lit('BottomCenter'),showTitle=lit(False),fontSize=lit(10)),labels=prop(show=lit(True),labelStyle=lit('Percent of total'),fontSize=lit(10)),slices=prop(innerRadiusRatio=lit(67))),alt=title)
def table(title,fields,by,slot=E,asc=False):
    viz('tableEx',*panel(slot,title),{'Values':fields},dict(grid=prop(gridVertical=lit(False),gridHorizontal=lit(True),gridHorizontalColor=color('#E1E9EB'),rowPadding=lit(5)),columnHeaders=prop(fontColor=color(navy),backColor=color('#CFEBE8'),fontSize=lit(11),wordWrap=lit(True)),values=prop(fontColorPrimary=color(navy),backColorPrimary=color(white),backColorSecondary=color('#EFF6F7'),fontSize=lit(10),wordWrap=lit(True)),total=prop(totals=lit(False))), (by,'Ascending' if asc else 'Descending'),alt=title)
def geography(title,size):
    viz('scatterChart',*panel(B,title),{'Category':['Dock.Station'],'X':['Dock.Longitude'],'Y':['Dock.Latitude'],'Size':[size],'Tooltips':['Dock.Departures','Dock.Net']},dict(categoryAxis=prop(show=lit(False)),valueAxis=prop(show=lit(False)),dataPoint=prop(defaultColor=color('#18B698')),legend=prop(show=lit(False))),alt=title)
def generate(name,tables,layouts):
 global files,folder,page,order,cols,meas
 files={};rd=name+'.Report/';md=name+'.SemanticModel/'
 cols={t['name']:{c['name'] for c in t['columns']} for t in tables}
 meas={t['name']:{c['name'] for c in t.get('measures',[])} for t in tables}
 save(name+'.pbip',None,version='1.0',artifacts=[dict(report=dict(path=rd[:-1]))],settings=dict(enableAutoRecovery=True))
 save(rd+'definition.pbir','report/definitionProperties/2.0.0',version='4.0',datasetReference={'byPath':{'path':'../'+md[:-1]}})
 save(md+'definition.pbism','semanticModel/definitionProperties/1.0.0',version='1.0',settings={})
 save(rd+'definition/version.json','report/definition/versionMetadata/1.0.0',version='2.0.0')
 theme='Baltic.json'
 files[rd+'StaticResources/RegisteredResources/'+theme]=json.dumps(dict(name='Baltic',dataColors=palette,background=white,foreground=navy,tableAccent=teal,good=teal,bad=coral,neutral=purple))
 save(rd+'definition/report.json','report/definition/report/2.0.0',themeCollection={'customTheme':dict(name=theme,reportVersionAtImport='5.55',type='RegisteredResources')},resourcePackages=[dict(name='RegisteredResources',type='RegisteredResources',items=[dict(name=theme,path=theme,type='CustomTheme')])])
 ids=[uid(name+p[0]) for p in layouts]
 save(rd+'definition/pages/pages.json','report/definition/pagesMetadata/1.0.0',pageOrder=ids,activePageName=ids[0])
 relations=[]
 save(md+'model.bim',None,name=name+'05',compatibilityLevel=1600,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables,relationships=relations))
 for ix,(title,headline,kpis,note,layout) in enumerate(layouts):
    page=ids[ix];order=0
    folder=rd+'definition/pages/'+page+'/'
    save(folder+'page.json','report/definition/page/2.0.0',name=page,displayName=title,displayOption='FitToPage',height=900,width=1600,objects={'background':prop(color=color(paper),transparency=lit(0))})
    text(20,8,90,83,'0'+str(ix+1),32,'#A7EDCB',navy,True,'center')
    text(110,8,948,52,'  '+headline,22)
    if ml_enabled and title=='Forecast':
        text(110,60,948,31,'    HELSINKI IN MOTION / PYTHON ML / HELSINKI + ESPOO / APR–OCT 2025 HELD-OUT TEST',10,navy,'#99E8D6')
        text(1070,8,246,83,'  TEST YEAR 2025',14,white,navy)
        slicer(1328,8,252,'MLForecast.Month','TEST MONTH')
    elif title=='2027 demand':
        text(110,60,948,31,'    HELSINKI IN MOTION / 2027 CONDITIONAL SCENARIOS / APR–OCT',10,navy,'#99E8D6')
        slicer(1070,8,246,'Scenario2027.Scenario','WEATHER SCENARIO');slicer(1328,8,252,'ML2027.Month','MONTH')
    else:
        text(110,60,948,31,'    HELSINKI IN MOTION / HELSINKI + ESPOO / APR–OCT 2018–2025',10,navy,'#99E8D6')
        slicer(1070,8,246,'Season.Year','YEAR');slicer(1328,8,252,'Season.Month','MONTH')
    for i,(l,m) in enumerate(kpis):metric(i,l,m)
    layout()
    if title=='Overview':
        viz('card',20,859,1560,40,{'Values':['Daily.Daily brief']},dict(labels=prop(color=color(white),fontSize=lit(13)),categoryLabels=prop(show=lit(False))),bg=navy,alt='Peak date, departures and weekend share')
    else:text(20,865,1560,33,'  '+note+'     ·     City Bike Finland / HSL   •   CC BY 4.0',10,paper,muted,False)
 allfiles.update(files)
def overview():
 plot(A,'Monthly departures / historical trend','lineChart','Season.Period key',['Daily.Trips'])
 geography('Station coordinates   /   circles sized by trips','Dock.Departures')
 ring(C,'Trips by day type','Daily.Day type','Daily.Trips')
 ring(D,'Time of day','Pulse.Window','Pulse.Rides')
 table('Busiest stations   /   net = returns − starts',['Dock.Station','Dock.Departures','Dock.Scale','Dock.Net'],'Dock.Departures')
def rhythm():
 plot(A,'Hourly demand   /   weekday vs weekend','areaChart','Pulse.Hour',['Pulse.Rides'],'Pulse.Day type')
 plot(B,'When do people ride?   /   weekday by time window','columnChart','Pulse.Weekday',['Pulse.Rides'],'Pulse.Window')
 ring(C,'Days of the week','Pulse.Weekday','Pulse.Rides')
 ring(D,'Time windows','Pulse.Window','Pulse.Rides')
 table('Hourly profile   /   busiest first',['Pulse.Hour','Pulse.Rides','Pulse.Hourly share'],'Pulse.Rides')
def journeys():
 plot(A,'Leading departure stations','clusteredBarChart','Route.Origin',['Route.Journeys'],rank=True)
 plot(B,'Leading return stations','clusteredBarChart','Route.Destination',['Route.Journeys'],rank=True,c=blue)
 ring(C,'Trips by month','Season.Month','Route.Journeys')
 ring(D,'Trips by year','Season.Year','Route.Journeys')
 table('Directional pairs   /   share of selected trips',['Route.Rank','Route.Connection','Route.Journeys','Route.Route share'],'Route.Journeys')
def network():
 plot(A,'Station activity   /   departures and returns','clusteredBarChart','Dock.Station',['Dock.Departures','Dock.Returns'],rank=True)
 geography('Where flows diverge   /   absolute net flow','Dock.Magnitude')
 ring(C,'Activity by balance','Dock.Balance','Dock.Activity')
 ring(D,'Departures by month','Season.Month','Dock.Departures')
 table('Station activity   /   net = returns − departures',['Dock.Station','Dock.Departures','Dock.Returns','Dock.Net'],'Dock.Departures')
def rebalance():
 plot(A,'Station deficits by month   /   weekday rush hours','clusteredColumnChart','Season.Month',['Dock.Deficit','Dock.PM deficit'])
 plot(B,'Morning deficits   /   largest first','clusteredBarChart','Dock.Station',['Dock.Deficit'],rank=True,c=coral)
 ring(C,'AM rides by balance','Dock.Morning','Dock.AM out')
 ring(D,'PM rides by balance','Dock.Evening','Dock.PM out')
 table('Check first   /   weekday net flows',['Dock.Station','Dock.AM net','Dock.PM net','Dock.Deficit','Dock.Swing'],'Dock.Deficit')
def forecast():
 if ml_enabled:
    plot(A,'Daily departures / actual vs ML prediction and historical baseline','lineChart','MLForecast.Date',['MLForecast.Actual trips','MLForecast.Model trips','MLForecast.Baseline trips'])
    plot(B,'Model vs historical baseline / weighted absolute error','clusteredColumnChart','MLForecast.Month',['MLForecast.Model WAPE','MLForecast.Baseline WAPE'])
    plot(C,'Mean daily error by weekday','clusteredColumnChart','MLForecast.Weekday',['MLForecast.Model MAE'],c=purple)
    plot(D,'Empirical interval coverage','clusteredColumnChart','MLForecast.Month',['MLForecast.Coverage'])
    table('Station allocation / largest total absolute daily errors',['MLStation.Station','MLStation.Station actual','MLStation.Station predicted','MLStation.Station error'],'MLStation.Station error')
    return
 plot(A,'Daily totals   /   actual vs seven-day baseline','lineChart','Daily.Day',['Daily.Test actual','Daily.Prior week'])
 plot(B,'Mean absolute error   /   by weekday','clusteredColumnChart','Daily.Weekday',['Daily.MAE'],c=purple)
 ring(C,'Error by month','Season.Month','Daily.Absolute error')
 ring(D,'Error by day type','Daily.Day type','Daily.Absolute error')
 table('Largest misses   /   absolute error in trips',['Daily.Date','Daily.Test actual','Daily.Prior week','Daily.MAE'],'Daily.MAE')
def future():
    plot(A,'Daily departures / selected weather scenario','lineChart','ML2027.Date',['ML2027.2027 trips'])
    plot(B,'Monthly departures / all three scenarios','clusteredColumnChart','ML2027.Month',['ML2027.Typical trips','ML2027.Cool / wet trips','ML2027.Warm / dry trips'])
    plot(C,'Mean temperature assumption (°C)','columnChart','ML2027.Month',['ML2027.2027 temperature'],c=coral)
    plot(D,'Mean rainfall assumption (mm)','columnChart','ML2027.Month',['ML2027.2027 rain'],c=blue)
    table('Daily estimates / empirical daily outcome bounds',['ML2027.Date','ML2027.2027 trips','ML2027.2027 lower daily','ML2027.2027 upper daily'],'ML2027.Date',asc=True)
def plan():
 plot(A,'AM transfers   /   baseline vs scenario','clusteredColumnChart','Season.Month',['Dock.Deficit','Dock.Moves'])
 plot(B,'Indicative cost by station   /   euros','clusteredBarChart','Dock.Station',['Dock.Spend'],rank=True,c=purple)
 slicer(768,232,308,'Assumption.Demand','CHANGE IN DEMAND')
 slicer(768,329,308,'Budget.Unit cost','COST PER MOVE')
 text(768,427,308,97,'  Choose one per list. Defaults for All or multiple selections are +10% and €3 per move.',11,navy,white,False)
 ring(D,'Spend by month','Season.Month','Dock.Spend')
 table('Budget allocation   /   morning deficits',['Dock.Station','Dock.Deficit','Dock.Moves','Dock.Spend'],'Dock.Spend')
allfiles={}
mobility_pages=[
('Overview','Helsinki in Motion   /   Ridership',[('TOTAL TRIPS','Daily.Trips'),('DAILY AVERAGE','Daily.Daily average'),('2025 vs 2024   ·   same months','Daily.Year change'),('ACTIVE STATIONS','Dock.Stations')],'Daily totals combine the selected months. Locations use available 2026 coordinates. Net = returns − departures.',overview),
('City pulse','The rhythm of a day',[('TOTAL RIDES','Pulse.Rides'),('PEAK HOUR','Pulse.Peak hour'),('MORNING  /  06–10','Pulse.Morning share'),('EVENING  /  16–20','Pulse.Evening share')],'Local time. Hourly values sum trips across selected dates. Night 00–06, midday 10–16, late 20–24.',rhythm),
('Journeys','The busiest connections',[('TRIPS ON LEADING ROUTES','Route.Journeys'),('DISTINCT PAIRS','Route.Distinct routes'),('ORIGINS','Route.Origins'),('DESTINATIONS','Route.Destinations')],'Only the 60 most travelled directional pairs in each month are included. Shares use that subset.',journeys)]
operations_pages=[
('Stations','Station performance',[('STATIONS','Dock.Stations'),('DEPARTURES','Dock.Departures'),('RETURNS','Dock.Returns'),('TOP STATION  /  departures','Dock.Busiest')],'Balance groups use individual station-months. Dot positions use available coordinates. Trip flows exclude fleet transfers.',network),
('Rebalancing','Morning losses and evening returns',[('BIGGEST AM LOSS','Dock.Largest loss'),('AM DEFICIT','Dock.Deficit'),('AM SURPLUS','Dock.AM gains'),('BIGGEST AM GAIN','Dock.Largest gain')],'Weekdays 07–10 and 16–19. Deficits sum station-month losses. Balance groups count ties as gains. Verify stock before dispatch.',rebalance)]
strategy_pages=[
('Forecast','How well does last week predict today?',[('TEST DAYS','Daily.Baseline days'),('MEAN ABSOLUTE ERROR','Daily.MAE'),('WEIGHTED ABSOLUTE ERROR','Daily.WAPE'),('BIAS  /  prediction − actual','Daily.Bias')],'Backtest after day 7 of each month. Day numbers combine selected months. Weighted error = total absolute error / actual trips.',forecast),
('Scenario','Redistribution budget simulator',[('DEMAND CHANGE','Dock.Growth'),('COST PER MOVE','Dock.Cost per move'),('ESTIMATED MOVES','Dock.Moves'),('BUDGET PROXY','Dock.Spend')],'Illustrative only. One move per unit of AM net deficit, scaled by assumed demand. Excludes dock limits, capacity and travel costs.',plan)]
if ml_enabled:
 strategy_pages[0]=('Forecast','Python ML / independent 2025 test',[('TEST DAYS','MLForecast.Test days'),('MODEL MAE / TRIPS','MLForecast.Model MAE'),('MODEL WAPE','MLForecast.Model WAPE'),('BASELINE WAPE','MLForecast.Baseline WAPE')],'Observed 2025 weather, frozen model. Station allocation uses historical station shares; not real-time dock inventory.',forecast)
generate('Mobility',[period,dailyT,pulseT,routeT,dock],mobility_pages)
generate('Operations',[period,dock],operations_pages)
generate('Strategy',[period,dailyT,scenario,growth,cost]+([mlf,mls] if ml_enabled else []),strategy_pages)
generate('Helsinki',[period,dailyT,pulseT,routeT,scenario,growth,cost]+([mlf,mls,f27,scen27] if ml_enabled else []),mobility_pages+operations_pages+strategy_pages+([('2027 demand','Demand outlook / 2027 weather scenarios',[('ESTIMATED TRIPS','ML2027.2027 trips'),('MEAN DAILY TRIPS','ML2027.2027 mean daily'),('PEAK DAILY TRIPS','ML2027.2027 peak day'),('SCENARIO DAYS','ML2027.2027 days')],'Conditional weather scenarios, not weather forecasts. If no single scenario is selected, Typical is shown. Daily bounds are not season-total intervals.',future)] if ml_enabled else []))
archive=root/'Helsinki-in-Motion.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p,v in allfiles.items():z.writestr('HIM05/'+p,v)
 z.write(Path(__file__).with_name('README.md'),'HIM05/README.md')
 z.write(root/'facts.csv','HIM05/facts.csv')
split.split(archive)
