"""Summarize Roslyn results and verify current changed sources still equal frozen input."""
from pathlib import Path
import argparse
import datetime
import hashlib
import json
import re
import subprocess

ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--out',required=True)
a=ap.parse_args()
r=Path(a.out).resolve()
assert r.is_relative_to(Path(__file__).resolve().parent)
o=r/'GameMainLogic'
m=json.loads((r/'input_manifest.json').read_text(encoding='utf-8'))
j=json.loads((o/'result.json').read_text(encoding='utf-8'))
log=(o/'compile.log').read_text(encoding='utf-8',errors='replace')
repo=Path(j['repo'])
errors=[l for l in log.splitlines() if re.search(r'\berror [A-Z]+\d+',l)]
warnings=[l for l in log.splitlines() if re.search(r'\bwarning [A-Z]+\d+',l)]
generators=[l for l in log.splitlines() if re.search(r'\b(?:CS8032|CS8034|CS8785)\b',l)]
changed=[]
for row in m['overlays']:
    p=repo/row['path']
    same=not p.exists() if row.get('deleted') else p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
    if not same:
        changed.append(row['path'])
def git(*args):
    return subprocess.check_output(['git','-C',str(repo),*args]).decode('utf-8').strip()
actual=set(filter(None,git('diff','HEAD','--name-only','-z','--','client').split('\0')))
actual|=set(filter(None,git('ls-files','--others','--exclude-standard','-z','--','client').split('\0')))
actual={p for p in actual if p.endswith(('.cs','.asmdef'))}
path_diff=sorted(actual^{d['path'] for d in m['overlays']})
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
receipt={'created_at':datetime.datetime.now().astimezone().isoformat(),'cwd':str(r),'branch':m['branch'],'head':m['head'],'frozen_tree':m['frozen_tree'],'GameMainLogic_source_subtree':m['dependency_source_comparison'][0]['input_subtree'],'source_count':j['source_count'],'exit_code':j['exit_code'],'errors':len(errors),'warnings':len(warnings),'warning_codes':{c:len(re.findall(r'\bwarning '+c+r'\b',log)) for c in sorted(set(re.findall(r'\bwarning ([A-Z]+\d+)',log)))},'generator_load_errors':len(generators),'dependency_count':len(j['references']),'overlaid_client_source_count':len(m['overlays']),'overlays_changed_after_compile':changed,'current_vs_frozen_changed_source_path_difference':path_diff,'log':str(o/'compile.log'),'log_sha256':sha(o/'compile.log'),'rsp':str(o/'GameMainLogic.rsp'),'rsp_sha256':sha(o/'GameMainLogic.rsp'),'dll_sha256':sha(o/'GameMainLogic.dll') if (o/'GameMainLogic.dll').exists() else None,'invocation':str(r/'invocation.json'),'result':str(o/'result.json'),'result_sha256':sha(o/'result.json'),'Unity_connected':False,'main_workspace_written':False,'source_or_config_edits':False,'runtime_verified':False,'dependency_reuse_evidence':m['dependency_source_comparison'][1:]}
(r/'offline_compile_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False,indent=2))
assert j['exit_code']==0 and not errors and not generators
assert not changed and not path_diff,'Sources changed after freezing; repeat the build'
