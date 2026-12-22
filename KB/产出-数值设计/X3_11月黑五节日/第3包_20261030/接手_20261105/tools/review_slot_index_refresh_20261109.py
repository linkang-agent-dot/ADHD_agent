"""Accept only a proven metadata-only index refresh; never touch staged entries."""
from pathlib import Path
from collections import Counter
import json,subprocess,hashlib,os,datetime
P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project');R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109'
base=json.loads((P/'baseline.json').read_text(encoding='utf-8'));env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*args):return subprocess.check_output(['git','-C',str(M),*args],env=env)
records=[x for x in (P/'status_before.z').read_bytes().split(b'\0') if x]
codes=Counter(x[:2].decode('ascii') for x in records)
assert all(x[0] in [' ','?'] for x in codes),('Original contained staged entries; cannot classify as metadata-only',dict(codes))
assert not git('diff','--cached','--name-only').strip(),'Another owner has staged changes; stop'
headtree=git('rev-parse','HEAD^{tree}').decode().strip()
# ls-files stage plus HEAD comparison is read-only; do not call write-tree on shared index.
assert git('diff-index','--cached','HEAD','--').strip()==b''
assert git('rev-parse','HEAD').decode().strip()==base['head']
idx=Path(git('rev-parse','--path-format=absolute','--git-path','index').decode().strip());data=idx.read_bytes();now=hashlib.sha256(data).hexdigest()
assert now!=base['index_sha256'],'No index refresh to review'
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'old_raw_sha256':base['index_sha256'],'current_raw_sha256':now,'original_porcelain_codes':dict(codes),'current_staged_diff_empty':True,'HEAD_tree':headtree,'reason':'Same empty staged delta as original; preserve current shared index rather than overwrite its refreshed cache','raw_original_index_not_available':True}
(P/'index_after_metadata_refresh.snapshot').write_bytes(data)
base.setdefault('index_metadata_refreshes',[]).append(receipt);base['index_sha256']=now
(P/'baseline.json').write_text(json.dumps(base,ensure_ascii=False,indent=2),encoding='utf-8');(D/'共享索引刷新_只读复核.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'original_codes':dict(codes),'staged_diff_empty':True,'index_preserved':True,'refresh_sha256':now}),flush=True)
