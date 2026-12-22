"""Reconcile eight fresh browser receipts against actual production sources."""
import json
import py_compile
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha

ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
E=ART/'网页验收_媒体外置_20261119'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
paths=[E/'local/verification.json',E/'online/verification.json',
 CACHE/'external_native_local_20261119/verification.json',CACHE/'external_native_online_20261119/online-verification.json',
 CACHE/'external_delta_local_20261119/verification.json',CACHE/'external_delta_online_20261119/online-verification.json',
 CACHE/'external_abc_local_20261119/verification.json',CACHE/'external_abc_online_20261119/online-verification.json']
targets={p:sha(p) for p in load(E/'inspection.json')['targets']}
views={};proofs=[]
for path in paths:
    proof=load(path);assert proof['result']=='PASS',path
    tested=proof.get('tested_targets') or proof['views'][0]['tested_targets']
    assert all(tested.get(p)==digest for p,digest in targets.items()),path
    for row in proof['views']:
        assert all(row['tested_targets'].get(p)==digest for p,digest in targets.items()),(path,row['view'])
        # Only production files are GUI targets; older supersets also recorded
        # test-code hashes. Normalize to this exact inspected production subset.
        views[row['view']]={**row,'tested_targets':targets,'evidence_receipt':str(path)}
    proofs.append({'path':str(path),'sha256':sha(path),'online':proof['online'],'result':'PASS'})
for name in ['build_resource_hub.py','gallery_external_media.py','prepare_skin_demo.py']:
    py_compile.compile(str(ROOT/'scripts'/name),doraise=True)
log=E/'build-check.json';log.write_text(json.dumps({'result':'PASS','exit_code':0,'scope':'Python syntax; generated production JS exercised by eight Chromium suites','files':list(targets)},indent=2),encoding='utf-8')
ledger=load(E/'gui-evidence.json');ledger.update(targets=targets,runtime=list(views.values()),build={'status':'pass','path':str(log),'exit_code':0})
(E/'gui-evidence.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
online=load(E/'online/verification.json')
receipt={'at':datetime.now().astimezone().isoformat(),'result':'RUNTIME_PASS_GUI_PENDING','url':'https://demo.tap4fun.com/gamelab-skin-library_c201/',
 'authority':'2026-11-19 19:48 LEADER_DISPATCH: user19:1x approved exception only for this gallery',
 'before_page_bytes':650217683,'after_page_bytes':7383824,'page_sha256':targets[str(CACHE/'demo/index.html')],
 'performance':online['performance'],'media_files':online['media_files'],'media_bytes':online['media_bytes'],
 'full_web_regression_proofs':proofs,'gui_manifest':str(E/'gui-evidence.json'),'gui_views':len(views),
 'new_appearances':{'A':0,'B':0,'C':0},'unchanged':'Original bytes, LA4 resource cover priority, LA12 excerpts, LZ detail-only approximation, LW snow2, full original provenance and 36 MP4s',
 'limits':online['limits'],'cover_size_gaps_unresolved':'Existing LastZ11 >3MiB cover gaps remain; this external-media permission does not waive cover size rule.'}
(ART/'图库媒体外置_线上交付_20261119.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'RUNTIME_PASS_GUI_PENDING','proofs':len(proofs),'views':len(views),'production_targets':len(targets)},ensure_ascii=False))
