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
def visual(typ,x,y,w,h,fields,title):
 name=uid(page+str(x)+str(y))
 roles={}
 for role,items in fields.items():
    projections=[]
    for item in items:
        entity,field=item.split('.')
        kind='Column' if field in ['Month','Label','Segment','Growth'] else 'Measure'
        projections.append(dict(field={kind:dict(Expression=dict(SourceRef=dict(Entity=entity)),Property=field)},queryRef=item,nativeQueryRef=field))
    roles[role]=dict(projections=projections)
 obj=dict(show={'expr':{'Literal':{'Value':'true'}}},text={'expr':{'Literal':{'Value':"'"+title+"'"}}})
 save(folder+'visuals/'+name+'/visual.json','report/definition/visualContainer/2.1.0',name=name,position=dict(x=x,y=y,width=w,height=h,z=y+x,tabOrder=y+x),visual=dict(visualType=typ,query=dict(queryState=roles),visualContainerObjects={'title':[{'properties':obj}]}))
files={}
for name,pages in [('Mobility',[('Overview','Daily'),('City pulse','Pulse'),('Journeys','Route')]),('Operations',[('Stations','Station'),('Rebalancing','Morning')]),('Strategy',[('Forecast','Daily'),('Scenario','Morning')])]:
 report=name+'.Report/'
 model=name+'.SemanticModel/'
 save(name+'.pbip',None,version='1.0',artifacts=[dict(report=dict(path=report[:-1]))],settings=dict(enableAutoRecovery=True))
 save(report+'definition.pbir','report/definitionProperties/2.0.0',version='4.0',datasetReference={'byPath':{'path':'../'+model[:-1]}})
 save(model+'definition.pbism','semanticModel/definitionProperties/1.0.0',version='1.0',settings={})
 save(report+'definition/version.json','report/definition/versionMetadata/1.0.0',version='2.0.0')
 save(report+'definition/report.json','report/definition/report/2.0.0',themeCollection={})
 ids=[uid(p) for p,g in pages]
 save(report+'definition/pages/pages.json','report/definition/pagesMetadata/1.0.0',pageOrder=ids,activePageName=ids[0])
 tables=[]
 if name=='Strategy':
    tables.append(dict(name='Scenario',columns=[dict(name='Growth',sourceColumn='Growth',dataType='int64',summarizeBy='none')],partitions=[dict(name='Scenario',mode='import',source=dict(type='m',expression='Table.FromColumns({List.Numbers(-30,19,5)}, type table [Growth=Int64.Type])'))]))
 for title,grain in pages:
    page=uid(title)
    folder=report+'definition/pages/'+page+'/'
    save(folder+'page.json','report/definition/page/2.0.0',name=page,displayName=title,displayOption='FitToPage',height=720,width=1280)
    cols=['Month','Label','Segment','Count','Reference','Delta']
    columns=[dict(name=c,dataType='string' if i<3 else 'int64',sourceColumn=c,summarizeBy='none',isHidden=i>=3) for i,c in enumerate(cols)]
    m=['let','  Bytes = Binary.Decompress(Binary.FromText("'+data+'", BinaryEncoding.Base64), Compression.Deflate),','  CSV = Table.PromoteHeaders(Csv.Document(Bytes,[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv])),','  Filtered = Table.SelectRows(CSV, each [Grain] = "'+grain+'"),','  Facts = Table.TransformColumnTypes(Filtered,{{"Count",Int64.Type},{"Reference",Int64.Type},{"Delta",Int64.Type}})','in Facts']
    # Keep only the relevant grain per table and avoid an oversized M literal.
    import csv,io
    buf=io.StringIO()
    with (root/'facts.csv').open(encoding='utf-8',newline='') as source:
        reader=csv.reader(source)
        writer=csv.writer(buf)
        writer.writerow(next(reader))
        writer.writerows(r for r in reader if r[0]==grain)
    data=base64.b64encode(zlib.compress(buf.getvalue().encode(),9)[2:-4]).decode()
    data='" & "'.join(data[i:i+12000] for i in range(0,len(data),12000))
    m[1]='  Bytes = Binary.Decompress(Binary.FromText("'+data+'", BinaryEncoding.Base64), Compression.Deflate),'
    measures=[]
    def measure(label,expr):
        if grain in ('Pulse','Route','Station'):
            label={'Pulse':'Hourly','Route':'Route','Station':'Station'}[grain]+' '+label.lower()
        measures.append(dict(name=label,expression=expr,formatString='#,0'))
        return grain+'.'+label
    actual=measure('Departures' if grain in ['Station','Morning'] else 'Trips','SUM('+grain+'[Count])')
    series=[actual]
    extra=None
    if grain in ['Station','Morning']:
        series.append(measure('Returns','SUM('+grain+'[Reference])'))
        extra=measure('Net flow','SUM('+grain+'[Delta])')
    if title=='Forecast':
        series.append(measure('Prior week','SUM(Daily[Reference])'))
        extra=measure('Mean absolute error','AVERAGE(Daily[Delta])')
    if title=='Scenario':
        extra=measure('Estimated moves','ROUND(SUMX(Morning, MAX(0, -Morning[Delta])) * (1 + SELECTEDVALUE(Scenario[Growth],10)/100), 0)')
    tables.append(dict(name=grain,columns=columns,measures=measures,partitions=[dict(name=grain,mode='import',source=dict(type='m',expression=m))]))
    visual('slicer',24,16,280,178,{'Values':[grain+'.Month']},'Choose month')
    visual('card',322,16,386,178,{'Values':[actual]},'Top 60 trips by month' if grain=='Route' else 'Recorded departures')
    if title=='Scenario':visual('slicer',716,16,265,178,{'Values':['Scenario.Growth']},'Growth % | default 10')
    if extra:visual('card',990,16,270,178,{'Values':[extra]},extra.split('.')[1])
    if not extra:visual('clusteredColumnChart',720,16,540,178,{'Category':[grain+'.Month'],'Y':[actual]},'Monthly volume')
    fields={'Category':[grain+'.Label'],'Y':series}
    if grain=='Pulse':fields['Series']=['Pulse.Segment']
    label={'Forecast':'Seven-day baseline vs actual | first week excluded from error','Scenario':'Weekday AM | estimated moves by station','Rebalancing':'Weekday AM | returns minus departures','Journeys':'Top 60 routes per month | origin to destination','Overview':'Daily trips | Helsinki and Espoo','City pulse':'Trips by hour and weekday','Stations':'Departures and returns by station'}[title]
    if title in ['Scenario','Rebalancing']:fields['Y']=[extra]
    visual('lineChart' if grain in ['Daily','Pulse'] else 'clusteredBarChart',24,214,1236,484,fields,label)
 save(model+'model.bim',None,name=name,compatibilityLevel=1600,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables))
with zipfile.ZipFile(root/'Helsinki-in-Motion.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p,v in files.items():z.writestr(p,v)
 z.write(Path(__file__).with_name('README.md'),'README.md')
 z.write(root/'facts.csv','facts.csv')

