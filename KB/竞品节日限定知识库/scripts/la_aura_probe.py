"""Read small observed LA aura manifests/directories; no Unity/device/media writes."""
import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path

BASE=Path(r'D:\gamelab_cache\la_aura_20261118')
READER=Path(__file__).with_name('gamelab_ui_read.py')
def fetch(action,name,parse=True,**params):
    path=BASE/name
    if not path.exists():
        args=[sys.executable,'-X','utf8',str(READER),action,'--project','last_asylum','--out',str(path),'--quiet']
        for k,v in params.items(): args.extend(['--'+k.replace('_','-'),str(v)])
        run=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace')
        if run.returncode: return {'error':run.stdout[:300]+run.stderr[:300]}
    return json.loads(path.read_text(encoding='utf-8-sig')) if parse else path
if __name__=='__main__':
    cache=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\vfx')
    jobs=[]
    for file in cache.glob('*_files.json'):
        data=json.loads(file.read_text(encoding='utf-8-sig'))
        entry=next(f for f in data['files'] if f['path']=='manifest.json')
        jobs.append(('download',file.stem+'_manifest.json',dict(url=entry['url'])))
    jobs += [('entries','raw_root.json',dict(path='raw')),('entries','index_root.json',dict(path='index')),('entries','art_extracted_root.json',dict(path='art_extracted'))]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for (action,name,params),data in zip(jobs,pool.map(lambda j:fetch(j[0],j[1],**j[2]),jobs)):
            print(name,str(data)[:2200])
    print('TOTAL_ADDED_BYTES',sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file()))
