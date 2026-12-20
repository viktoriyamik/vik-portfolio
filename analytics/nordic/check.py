from lxml import etree as E
from pathlib import Path
src=Path('twb.xsd').read_text()
# Omitted imports only declare optional namespaced attributes. No workbook attributes in those namespaces.
for key,name,definition in [('user','http://www.tableausoftware.com/xml/user','<xs:attributeGroup name="UserAttributes-AG"/>'),('xml','http://www.w3.org/XML/1998/namespace','<xs:attribute name="base" type="xs:anyURI"/>')]:
 Path(key+'.xsd').write_text('<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema" targetNamespace="'+name+'">'+definition+'</xs:schema>')
 src=src.replace('namespace="'+name+'"/>','namespace="'+name+'" schemaLocation="'+key+'.xsd"/>')
schema=E.XMLSchema(E.fromstring(src.encode(),base_url=Path('twb.xsd').resolve().as_uri()))
doc=E.parse('Nordic.twb')
assert not doc.xpath('//@*[namespace-uri()!=""]')
print('valid',schema.validate(doc))
for err in schema.error_log[:6]:print(err.line,err.message[:340])
schema.assertValid(doc)
import zipfile
sheets=doc.xpath('/workbook/worksheets/worksheet/@name')
boards=doc.xpath('/workbook/dashboards/dashboard')
assert len(sheets)==len(set(sheets))==12 and len(boards)==3
assert sorted(doc.xpath('//zone/@name'))==sorted(sheets)
with zipfile.ZipFile('Nordic-Current.twbx') as z:
 assert z.testzip() is None
 assert z.read('Nordic.twb')==Path('Nordic.twb').read_bytes()
 for c in doc.xpath('//connection'):
  assert z.read(c.get('directory')+'/'+c.get('filename'))==Path('Nordic.csv').read_bytes()
