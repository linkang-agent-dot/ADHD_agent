"""Read-only audit of owned after-images and unrelated paths before restoration."""
from pathlib import Path
import sys,json,hashlib,subprocess,os
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project')
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from x3_controlled_integration import status_paths
base=json.loads((P/'baseline.json').read_text(encoding='utf-8'));journal=json.loads((P/'applied.json').read_text(encoding='utf-8'));rows={x['path']:x for x in journal['files']};env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
raw=subprocess.check_output(['git','-C',str(M),'status','--porcelain=v1','-uall','-z'],env=env);paths=set(status_paths(raw));known=set(base['files'])|set(base['scene_sha256'])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
owned_drift=[{'path':p,'expected':r['after_sha256'],'actual':sha(M/p)} for p,r in rows.items() if sha(M/p)!=r['after_sha256']]
foreign_drift=[{'path':p,'original':v.get('sha256'),'actual':sha(M/p)} for p,v in base['files'].items() if p not in rows and sha(M/p)!=v.get('sha256')]
out={'unknown_paths':sorted(paths-known),'owned_after_drift':owned_drift,'unrelated_original_drift':foreign_drift,'shared_index_sha256':sha(Path(subprocess.check_output(['git','-C',str(M),'rev-parse','--path-format=absolute','--git-path','index'],env=env).decode().strip())),'scene_drift':[p for p,h in base['scene_sha256'].items() if sha(M/p)!=h]}
(D/'共享还原范围_只读审计.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False)[:8000],flush=True)
