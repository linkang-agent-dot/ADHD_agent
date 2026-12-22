"""Persist a checked partition without resetting the full-regression clock."""
import argparse,json,subprocess,sys
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--receipt',type=Path,required=True);a=ap.parse_args();r=read(a.receipt);root=Path(__file__).resolve().parent.parent;art=root/'美术资产'
    gui=Path(r['gui_manifest']);assert sha(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html'))==r['page_sha256']
    check=subprocess.run([sys.executable,'-X','utf8',r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py','check','--manifest',str(gui),'--phase','finish'],capture_output=True,encoding='utf-8');assert check.returncode==0,check.stdout+check.stderr
    r.update(result='PASS',gui_finish=json.loads(check.stdout),accepted_at=datetime.now().astimezone().isoformat());write(a.receipt,r)
    p=art/'网页接库_批验收节奏_20261119.json';d=read(p);seen=d.setdefault('published_partition_receipts',[])
    if str(a.receipt) not in seen:seen.append(str(a.receipt));d['published_batches_since_full_regression']+=1
    d.update(last_incremental_at=r['accepted_at'],last_incremental_page_sha256=r['page_sha256'],last_incremental_receipt=str(a.receipt));write(p,d)
    p=art/'网页接库_待接队列_20261119.json';d=read(p);keys=set(r['keys']);pending=[]
    for v in d['approved_pending']:
        v['keys']=[k for k in v['keys'] if k not in keys]
        if v['keys']:pending.append(v)
    d.update(observed_at=r['accepted_at'],approved_pending=pending,approved_pending_batches=len(pending),approved_pending_keys=sum(len(v['keys']) for v in pending))
    if not any(v.get('receipt')==str(a.receipt) for v in d['completed_in_order']):d['completed_in_order'].append({'delivery':a.receipt.stem,'state':'已上线，增量key复制/手机/登录/性能及GUI通过','receipt':str(a.receipt)})
    write(p,d);print(json.dumps({'result':'PASS','remaining_keys':d['approved_pending_keys']}))
if __name__=='__main__':main()
