from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');M=Path('C:/x3-project')
g=json.loads((R/'界面接手实现_20261106/gui-evidence.json').read_text(encoding='utf-8'));changed=[]
for name in g['targets']:
 p=Path(name);rel=p.relative_to(W);a=p.read_bytes();b=(M/rel).read_bytes()
 if a==b:continue
 assert p.suffix=='.cs' and a.decode('utf-8-sig').replace('\r\n','\n')==b.decode('utf-8-sig').replace('\r\n','\n'),('Not a line-ending-only difference',str(rel))
 p.write_bytes(b);changed.append({'path':str(rel),'old_sha256':hashlib.sha256(a).hexdigest(),'actual_compiled_sha256':hashlib.sha256(b).hexdigest(),'only_line_endings':True})
(D/'交付源码_对齐实际编译字节.json').write_text(json.dumps(changed,ensure_ascii=False,indent=2),encoding='utf-8');print('OWN_WT_LINE_ENDINGS_ALIGNED',len(changed),flush=True)
