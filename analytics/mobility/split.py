from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from pathlib import Path
import json
def split(source):
    with ZipFile(source) as src:
        for report in ['Mobility','Operations','Strategy','Helsinki']:
            dst = Path(source).with_name(report+'.zip')
            with ZipFile(dst,'w',compression=ZIP_DEFLATED,compresslevel=6) as out:
                included = [n for n in src.namelist() if n.startswith('HIM05/'+report+'.') or n=='HIM05/README.md']
                folders = {str(p)+'/' for n in included for p in Path(n).parents if str(p)!='.'}
                for n in sorted(folders)+included:
                    item=ZipInfo(n,(2026,12,20,12,0,0))
                    item.create_system=0
                    item.external_attr=16 if n.endswith('/') else 32
                    if not n.endswith('/'):item.compress_type=ZIP_DEFLATED
                    out.writestr(item,b'' if n.endswith('/') else src.read(n))
            with ZipFile(dst) as z:
                assert z.testzip() is None
                assert all(z.read(n)==src.read(n) for n in included)
                assert json.loads(z.read('HIM05/'+report+'.pbip'))['artifacts'][0]['report']['path']==report+'.Report'
                print(dst,dst.stat().st_size)
if __name__=='__main__':
    import sys
    split(sys.argv[1])
