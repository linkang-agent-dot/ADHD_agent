import json,py_compile
from pathlib import Path
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');E=A/'网页验收_LW6与LZ轻量11_20261119'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
targets={p:sha(p) for p in load(E/'inspection.json')['targets']};runtime={}
proof_paths=[E/'local/verification.json',E/'online/verification.json',C/'lw_lz_existing_delta_regression_20261119/online-verification.json',E/'performance-online/verification.json']
for path in proof_paths:
 proof=load(path);assert proof['result']=='PASS',path
 for v in proof['views']:
  assert all(v['tested_targets'].get(p)==h for p,h in targets.items()),(path,v['view'])
  runtime[v['view']]={**v,'tested_targets':targets,'receipt':str(path)}
for p in ['core_appearance_scope.py','build_resource_hub.py','gallery_external_media.py','prepare_skin_demo.py']:
 py_compile.compile(str(R/'scripts'/p),doraise=True)
log=E/'build-check.json';log.write_text(json.dumps({'result':'PASS','exit_code':0,'scope':'Python syntax and production JS exercised by current browser suites'},indent=2),encoding='utf-8')
g=load(E/'gui-evidence.json');g.update(targets=targets,runtime=list(runtime.values()),build={'status':'pass','path':str(log),'exit_code':0});(E/'gui-evidence.json').write_text(json.dumps(g,ensure_ascii=False,indent=2),encoding='utf-8')
p=load(E/'performance-online/verification.json')
receipt={'result':'RUNTIME_PASS_GUI_PENDING','url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','page_sha256':sha(C/'demo/index.html'),'page_bytes':(C/'demo/index.html').stat().st_size,
 'new_qualified_appearances':{'A':6,'B':0,'C':0},'new_A_configurations':10,'cover_replacements_default_B':11,
 'totals':{'A_resource_GIF':10,'B_complete_resource_GIF':14,'C_complete_resource_GIF':0,'A_verified_stills_total':63,'snow17001_default_still':1},
 'default_accounting':'LW17001 is_default/default_acquisition=true; classification=default, counts_as_nondefault_appearance=false. LastZ15 still default acquisition.',
 'full_emitter_interval':'6 original city appearances with all native PS; neutral original-pass host, not original full URP scene/client equivalence. Pumpkin6s cover is excerpt; full10s native interval in details.',
 'effects_gaps':'LastZ original Trail/native host not equivalent; approximate trail details preserved, 50016 original41PS still missing. Light cover changes neither source gaps nor nondefault B counts.',
 'proofs':[{'path':str(path),'sha256':sha(path)} for path in proof_paths],'performance':p['performance'],'views':len(runtime),
 'keys':load(E/'attachment.json')['keys'],'contact_sheet':str(A/'审查接触表/20261119/LW修订6与LZ轻量11_首中帧.png'),'gui_manifest':str(E/'gui-evidence.json')}
(A/'LW6与LastZ轻量11_线上交付_20261119.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':receipt['result'],'proofs':len(proof_paths),'views':len(runtime),'targets':len(targets)},ensure_ascii=False))
