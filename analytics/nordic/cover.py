import csv
rows=[r for r in csv.DictReader(open('Nordic.csv')) if r['Country']=='Finland']
s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 625"><rect width="1000" height="625" fill="#0d2b37"/><g font-family="Arial,sans-serif" fill="white"><text x="56" y="64" fill="#89e8cd" font-size="19" letter-spacing="3">TABLEAU   /   FINLAND</text><text x="51" y="154" font-size="76" letter-spacing="-3">Nordic Current</text>'
base=[0.0]*15
for key,c in [('Renewables','#5de4be'),('Nuclear','#bb9cf9'),('Fossil','#ff8b6a')]:
 top=[a+float(b[key]) for a,b in zip(base,rows)]
 def pts(vs):return [f'{56+i*63},{512-v*3.48:.1f}' for i,v in enumerate(vs)]
 s+='<polygon fill="'+c+'" points="'+' '.join(pts(top)+pts(base)[::-1])+'"/>'
 base=top
s+='<g font-size="20"><text x="56" y="568">2010</text><text x="890" y="568">2024</text>'
for x,c,t in [(242,'#5de4be','Renewables'),(445,'#bb9cf9','Nuclear'),(605,'#ff8b6a','Fossil')]:s+=f'<circle cx="{x}" cy="561" r="8" fill="{c}"/><text x="{x+18}" y="568">{t}</text>'
open('cover.svg','w').write(s+'</g></g></svg>')
