"""Read-only Dark War original-resource investigation; all cache writes stay on D:."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(r'D:\gamelab_cache\dw_native_20261117')
READER=Path(__file__).with_name('gamelab_ui_read.py')
def fetch(action,name,parse=True,**params):
    out=ROOT/name;receipt=out.with_suffix(out.suffix+'.receipt.json')
    if out.is_file() and receipt.is_file():
        r=json.loads(receipt.read_text(encoding='utf-8'));assert r['http']==200 and r['bytes']==out.stat().st_size
    else:
        cmd=[sys.executable,'-X','utf8',str(READER),action,'--project','dark_war_survival','--out',str(out),'--quiet']
        for k,v in params.items():cmd.extend(['--'+k.replace('_','-'),str(v)])
        r=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace')
        if r.returncode:raise RuntimeError(r.stdout[:1000]+r.stderr[:300])
    return json.loads(out.read_text(encoding='utf-8')) if parse else out
if __name__=='__main__':
    root=fetch('entries','directories/root.json');print([(x['name'],x['dir']) for x in root['items']])
