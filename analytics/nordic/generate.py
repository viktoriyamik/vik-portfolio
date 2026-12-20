"""Generate Nordic Current using the local, attributed Nordic.csv snapshot."""
from pathlib import Path
import csv,zipfile,uuid
from lxml import etree as E
def tag(parent,kind,**args):
 return E.SubElement(parent,kind,{k.replace('_','-'):str(v) for k,v in args.items()})
def idtag(p,name):
 tag(p,'simple-id',uuid='{'+str(uuid.uuid5(uuid.NAMESPACE_URL,'vik.ooo/nordic/'+name)).upper()+'}')
def run(p,label,size,color='#102E38'):
 tag(tag(p,'formatted-text'),'run',bold='true',fontname='Tableau Semibold',fontsize=size,fontcolor=color).text=label
root=E.Element('workbook',{'version':'18.1','original-version':'18.1','source-build':'2026.1.0 (20261.26.0211.1127)','source-platform':'win','locale':'en_US'})
tag(root,'document-format-change-manifest')
ds=tag(tag(root,'datasources'),'datasource',name='nordic',caption='Nordic electricity · Ember via OWID',inline='true',version='18.1')
con=tag(ds,'connection',**{'class':'textscan'},directory='Data',filename='Nordic.csv',separator=',',header='yes',charset='UTF-8',locale='en_US')
rel=tag(con,'relation',name='Nordic',table='[Nordic#csv]',type='table')
columns=tag(rel,'columns',header='yes',**{'character-set':'UTF-8','separator':','})
data=list(csv.DictReader(open('Nordic.csv')))
assert len(data)==len({(r['Country'],r['Year']) for r in data})==75
assert all(abs(float(r['Generation'])-sum(float(r[k]) for k in ['Nuclear','Fossil','Renewables']))<0.001 for r in data)
fields=list(data[0]); dims=fields[:2]
for i,f in enumerate(fields):tag(columns,'column',datatype='string' if f=='Country' else 'integer' if f=='Year' else 'real',name=f,ordinal=i)
meta=tag(con,'metadata-records')
for i,f in enumerate(fields):
 r=tag(meta,'metadata-record',**{'class':'column'})
 for k,v in [('remote-name',f),('remote-type',[129,20,5][min(2,i)]),('local-name','['+f+']'),('parent-name','[Nordic]'),('remote-alias',f),('ordinal',i),('local-type',['string','integer','real'][min(2,i)]),('aggregation','Count' if i==0 else 'Sum'),('contains-null','false')]:
  tag(r,k).text=str(v)
calcs={'Renewable share' :'100 * SUM([Renewables]) / SUM([Generation])','Low carbon share':'100 * (SUM([Renewables]) + SUM([Nuclear])) / SUM([Generation])','Wind share':'100 * SUM([Wind]) / SUM([Generation])','Hydro share':'100 * SUM([Hydro]) / SUM([Generation])','Nuclear share':'100 * SUM([Nuclear]) / SUM([Generation])','Fossil share':'100 * SUM([Fossil]) / SUM([Generation])','Solar share':'100 * SUM([Solar]) / SUM([Generation])'}
def col(p,f):
 c=tag(p,'column',name='['+f+']',role='dimension' if f in dims else 'measure',datatype='string' if f=='Country' else 'integer' if f=='Year' else 'real',type='nominal' if f=='Country' else 'ordinal' if f=='Year' else 'quantitative')
 if f in calcs:tag(c,'calculation',**{'class':'tableau'},formula=calcs[f])
for f in fields+list(calcs):col(ds,f)
def key(f):
 return '[none:Country:nk]' if f=='Country' else '[none:Year:ok]' if f=='Year' else '['+('usr' if f in calcs else 'avg' if f=='Intensity' else 'sum')+':'+f+':qk]'
def ref(f):return '[nordic].'+key(f)
sheets=tag(root,'worksheets')
palette={'Denmark':'#AB4A35','Finland':'#1962BC','Iceland':'#774D9F','Norway':'#00796A','Sweden':'#A57212'}
def sheet(n,m,kind):
 w=tag(sheets,'worksheet',name=n)
 run(tag(tag(w,'layout-options'),'title'),n,13)
 t=tag(w,'table');v=tag(t,'view')
 tag(tag(v,'datasources'),'datasource',name='nordic',caption='Nordic electricity · Ember via OWID')
 dep=tag(v,'datasource-dependencies',datasource='nordic')
 use=dims+[m]
 for f in fields+list(calcs):
  if f in use or f in fields and '['+f+']' in calcs.get(m,''):col(dep,f)
 for f in use:tag(dep,'column-instance',column='['+f+']',derivation='None' if f in dims else 'User' if f in calcs else 'Avg' if f=='Intensity' else 'Sum',name=key(f),pivot='key',type='nominal' if f=='Country' else 'ordinal' if f=='Year' else 'quantitative')
 if kind!='trend':
  fil='Year' if kind=='bar' else 'Country'
  fl=tag(v,'filter',**{'class':'categorical'},column=ref(fil))
  tag(fl,'groupfilter',function='member',level=key(fil),member='2024' if fil=='Year' else '"Finland"')
  tag(tag(v,'slices'),'column').text=ref(fil)
 tag(v,'aggregation',value='true')
 style=tag(t,'style')
 if kind!='focus':
  enc=tag(tag(style,'style-rule',element='mark'),'encoding',attr='color',field=ref('Country'),type='palette',palette='tableau10')
  for country,color in palette.items():tag(tag(enc,'map',to=color),'bucket').text='"'+country+'"'
 p=tag(tag(t,'panes'),'pane',selection_relaxation_option='selection-relaxation-allow')
 tag(tag(p,'view'),'breakdown',value='auto')
 tag(p,'mark',**{'class':'Line' if kind=='trend' else 'Bar'})
 enc=tag(p,'encodings')
 if kind!='focus':tag(enc,'color',column=ref('Country'))
 if kind=='bar':tag(enc,'text',column=ref(m))
 if kind=='focus':tag(tag(tag(p,'style'),'style-rule',element='mark'),'format',attr='color',value='#126E75')
 tag(t,'rows').text=ref('Country') if kind=='bar' else ref(m)
 tag(t,'cols').text=ref(m) if kind=='bar' else ref('Year')
 idtag(w,n)
pages=[
 ('01   Generation mix','How the Nordics generated 465.92 TWh in 2024','2024   /   Share of domestic electricity generation. Renewables and nuclear together accounted for 97.4%.','bar',[('Generation by country · TWh','Generation'),('Low-carbon share · %','Low carbon share'),('Wind share · %','Wind share'),('Hydropower share · %','Hydro share')]),
 ('02   Transition','The path to lower emissions','2010–2024   /   Each line tracks one country. Intensity includes emissions across the generation life cycle.','trend',[('Carbon intensity · gCO₂e per kWh','Intensity'),('Fossil share · %','Fossil share'),('Renewable share · %','Renewable share'),('Wind in the mix · %','Wind share')]),
 ('03   Finland','Finland’s changing power system','2010–2024   /   Wind generated 20.48 TWh in 2024, overtaking hydro at 14.30 TWh. All panels use TWh.','focus',[('Wind generation','Wind'),('Hydro generation','Hydro'),('Nuclear generation','Nuclear'),('Fossil generation','Fossil')])]
for n,title,desc,kind,items in pages:
 for label,m in items:sheet(label,m,kind)
boards=tag(root,'dashboards')
for n,title,desc,kind,items in pages:
 b=tag(boards,'dashboard',name=n)
 tag(b,'style')
 tag(b,'size',sizing_mode='fixed',maxwidth=1320,minwidth=1320,maxheight=860,minheight=860)
 zs=tag(b,'zones')
 def zone(i,x,y,w,h,**a):
  return tag(zs,'zone',id=i,x=x,y=y,w=w,h=h,**a)
 def label(i,x,y,w,h,txt,sz,c):
  z=zone(i,x,y,w,h,type_v2='text');run(z,txt,sz,c)
 label(1,1800,600,96000,3700,'NORDIC CURRENT    /    '+n.upper(),10,'#00796A')
 label(2,1800,4300,96500,5500,title,22,'#142B40')
 label(3,1800,10200,96000,4200,desc,11,'#385066')
 for i,(l,m) in enumerate(items):
  zone(4+i,1800+i%2*48700,15100+i//2*38800,47500,37500,name=l,show_title='true')
 if kind!='focus':
  for i,(country,c) in enumerate(palette.items()):label(10+i,2000+19000*i,92700,18200,3600,'●  '+country,11,c)
 label(15,2000,96400,94000,3400,'Ember via Our World in Data   /   CC BY 4.0      •      Portfolio study by Viktoriya Lihvoinen',9,'#49616D')
 idtag(b,n)
windows=tag(root,'windows')
for n,title,desc,kind,items in pages:
 win=tag(windows,'window',**{'class':'dashboard'},name=n)
 vp=tag(win,'viewpoints')
 for label,m in items:tag(tag(vp,'viewpoint',name=label),'zoom',type='entire-view')
 tag(win,'active',id='-1')
for w in sheets:
 win=tag(windows,'window',**{'class':'worksheet'},name=w.get('name'))
 tag(tag(tag(win,'viewpoints'),'viewpoint',name=w.get('name')),'zoom',type='entire-view')
 tag(win,'active',id='-1')
E.ElementTree(root).write('Nordic.twb',encoding='utf-8',xml_declaration=True,pretty_print=True)
with zipfile.ZipFile('Nordic-Current.twbx','w',zipfile.ZIP_DEFLATED) as z:
 z.write('Nordic.twb');z.write('Nordic.csv','Data/Nordic.csv')
