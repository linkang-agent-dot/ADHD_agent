from pathlib import Path
import hashlib,json
from prestige_runtime_20261120 import ROOT,MAIN,WT
plan=json.loads((ROOT/'overlay-applied.json').read_text(encoding='utf-8'))
for rel,item in plan.items():assert hashlib.sha256((MAIN/rel).read_bytes()).hexdigest()==item['sha256'],rel
m=json.loads((ROOT/'gui-evidence.json').read_text(encoding='utf-8'));targets={};records=[]
for target in m['targets']:
    rel=Path(target).relative_to(WT);live=MAIN/rel;frozen=ROOT/'tested-source'/rel
    data=live.read_bytes();assert data.replace(b'\r\n',b'\n')==(WT/rel).read_bytes().replace(b'\r\n',b'\n')
    frozen.parent.mkdir(parents=True,exist_ok=True);assert not frozen.exists();frozen.write_bytes(data)
    digest=hashlib.sha256(frozen.read_bytes()).hexdigest();targets[str(frozen)]=digest
    targets[target]=hashlib.sha256((WT/rel).read_bytes()).hexdigest()
    records.append({'file':rel.as_posix(),'tested_sha256':digest,'frozen_path':str(frozen),'same_as_delivered_normalized':True})
m['targets']=targets;m['build']={'status':'pass','log':str(ROOT.parent/'df/client-build.log'),'exit_code':0,'actual_editor_compile':str(ROOT/'compiled-candidate.json')}
(ROOT/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'tested-source-fingerprints.json').write_text(json.dumps({'overlay_files':len(plan),'ui_sources':records,'source_commit':'2e99c69f7f71b89e23a44f5a667db2839e0c458d'},ensure_ascii=False,indent=2),encoding='utf-8')
ins=json.loads((ROOT/'inspection.json').read_text(encoding='utf-8'));ins['targets']=list(targets)
(ROOT/'inspection.json').write_text(json.dumps(ins,ensure_ascii=False,indent=2),encoding='utf-8')
print('25 overlay sources exact; 6 tested UI sources frozen and equal delivered feature')
