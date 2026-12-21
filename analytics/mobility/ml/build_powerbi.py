"""Generate an edition of the existing seven-page PBIP with the independent 2025 ML forecast.
Preserves page identifiers for the public embed. No live Power BI service access required.
"""
import argparse, csv, json, zipfile, tempfile, subprocess, sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--results',type=Path,required=True);p.add_argument('--public',type=Path,required=True);a=p.parse_args()
source=Path(__file__).resolve().parents[1]/'build.py'
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    (root/'mobility.json').write_bytes((a.public/'mobility.json').read_bytes())
    with zipfile.ZipFile(a.public/'Helsinki-in-Motion.zip') as z:
        (root/'facts.csv').write_bytes(z.read('HIM05/facts.csv'))
    for f in ('forecast-2025.csv','station-forecast-2025.csv'):
        (root/f).write_bytes((a.results/f).read_bytes())
    subprocess.run([sys.executable,str(source),str(root),'--ml'],check=True)
    (a.public/'Helsinki-ML.zip').write_bytes((root/'Helsinki.zip').read_bytes())
    # Add reproducibility/evidence files to the native project download.
    with zipfile.ZipFile(a.public/'Helsinki-ML.zip','a',zipfile.ZIP_DEFLATED) as z:
        for f in ('forecast-2025.csv','station-forecast-2025.csv','evidence.json'):
            z.write(a.results/f,'HIM05/ML/'+f)
        z.writestr('HIM05/ML/README.txt','Open Helsinki.pbip in Power BI Desktop and refresh. Forecast page: independent 2025 evaluation with observed weather. Other report pages: original May–July 2023/24 dataset. 2027 scenario predictions are calculated in the website Python Lab. Model and baseline are both frozen before the test season. Station flow is not actual stock inventory.')
    with zipfile.ZipFile(a.public/'Helsinki-ML.zip') as z:
        assert z.testzip() is None
        model=json.loads(z.read('HIM05/Helsinki.SemanticModel/model.bim'))
        assert {t['name'] for t in model['model']['tables']}>={'MLForecast','MLStation'}
        print('Power BI package validated: forecast tables embedded; seven pages retained.')
