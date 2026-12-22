"""Record same-URL redeployments with source bytes and explicit verification state."""
import argparse,hashlib,json
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--proof',type=Path,action='append',default=[]);ap.add_argument('--receipt',type=Path);ap.add_argument('--change');a=ap.parse_args()
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');source=CACHE/'demo';target=source/'index.html'
sha=hashlib.sha256(target.read_bytes()).hexdigest();history=Path.home()/'.demo-tap4fun-history.json';raw=history.read_text(encoding='utf-8');records=json.loads(raw)
matches=[r for r in records if r.get('source')==str(source)];assert matches and matches[-1]['login'] is True
for proof_path in a.proof:
    p=json.loads(proof_path.read_text(encoding='utf-8'));assert p['result']=='PASS' and p['online']
    assert all(v['tested_targets'][str(target)]==sha for v in p['views'])
same=[r for r in matches if r.get('source_sha256')==sha]
if same:entry=same[-1]
else:
    entry={'name':'gamelab-skin-library_c201','url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','source':str(source),'login':True,'time':datetime.now().astimezone().isoformat(),'source_sha256':sha,'deployment_receipt':str(a.receipt or CACHE/'dw-batch2-deployment-response.json'),'change':a.change or 'ABC三类；新增DW10根原动作GIF，默认样例单列；has_dynamic证据接入；全图仍内嵌，惰性分块解析和390px长路径换行修正。'}
    records.append(entry)
entry['verification']='online_three_checks_passed' if a.proof else entry.get('verification','uploaded_http200_online_checks_pending')
if a.proof:entry['online_proofs']=list(map(str,a.proof))
assert history.read_text(encoding='utf-8')==raw,'Concurrent history writer; retry after rereading'
staged=history.with_suffix('.json.staging');staged.write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8');staged.replace(history)
print(json.dumps({'history':str(history),'source_sha256':sha,'login':True,'verification':entry['verification']},ensure_ascii=False))
