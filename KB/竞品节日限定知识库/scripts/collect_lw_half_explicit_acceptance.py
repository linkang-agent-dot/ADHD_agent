import json
from pathlib import Path
from gallery_external_media import sha
A=Path(__file__).resolve().parent.parent/'美术资产';E=A/'网页验收_LW后半明确8_20261120'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
targets={p:sha(p) for p in load(E/'inspection.json')['targets']};runtime={}
paths=[E/'local/verification.json',E/'online/verification.json',E/'shared-regression/online-verification.json',E/'performance-online/verification.json']
for p in paths:
 d=load(p);assert d['result']=='PASS'
 for v in d['views']:
  assert all(v['tested_targets'].get(k)==h for k,h in targets.items());runtime[v['view']]={**v,'tested_targets':targets,'receipt':str(p)}
g=load(E/'gui-evidence.json');g.update(targets=targets,runtime=list(runtime.values()),build={'status':'not_applicable','reason':'Static data attachment and small DOM warning branch, JS exercised by current Chromium suites.'});(E/'gui-evidence.json').write_text(json.dumps(g,ensure_ascii=False,indent=2),encoding='utf-8')
r={'result':'RUNTIME_PASS_GUI_PENDING','url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','new_A_B_C':[8,0,0],'approved_delivery_count':48,'this_subset':8,'remaining':40,'page_sha256':targets[str(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html'))],
 'proofs':[{'path':str(p),'sha256':sha(p)} for p in paths],'gui_manifest':str(E/'gui-evidence.json'),'gui_views':len(runtime),'performance':load(E/'performance-online/verification.json')['performance'],'quality_warning_ids':['16184','16189'],'keys':load(E/'attachment.json')['keys'],'contact_sheet':str(A/'审查接触表/20261120/LW后半明确8_首中帧.png')}
(A/'LW后半8_分批上线_20261120.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'result':r['result'],'proofs':4,'views':len(runtime)},ensure_ascii=False))
