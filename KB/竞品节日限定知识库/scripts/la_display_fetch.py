"""Read-only gamelab requests for the isolated LA display-chain investigation."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(r'D:\gamelab_cache\la_display_chain_20261117')
READER=Path(__file__).with_name('gamelab_ui_read.py')
def fetch(action,name,parse=True,**params):
    out=ROOT/name
    receipt=out.with_suffix(out.suffix+'.receipt.json')
    if out.is_file() and receipt.is_file():
        r=json.loads(receipt.read_text(encoding='utf-8'))
        assert r['http']==200 and r['bytes']==out.stat().st_size
    else:
        cmd=[sys.executable,'-X','utf8',str(READER),action,'--project','last_asylum','--out',str(out),'--quiet']
        for k,v in params.items():cmd.extend(['--'+k.replace('_','-'),str(v)])
        run=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace')
        if run.returncode:raise RuntimeError(run.stdout[:800]+run.stderr[:300])
    return json.loads(out.read_text(encoding='utf-8')) if parse else out
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    paths=['runtime','scene_export_v1.0.108','unity_project_scenes_v1.0.108','screenshots','levels','motion_effects','local_work','analysis']
    def one(path):
        d=fetch('entries','directories/'+path+'.json',path=path)
        return {'path':path,'total':len(d['items']),'items':[(x['name'],x['dir']) for x in d['items'][:45]]}
    with ThreadPoolExecutor(max_workers=5) as pool:
        for row in pool.map(one,paths):print(json.dumps(row,ensure_ascii=False),flush=True)
