from pathlib import Path
import json,hashlib,subprocess,collections,datetime
root=Path(__file__).parent;w=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')
names=subprocess.check_output(['git','-C',str(w),'diff','--name-only']).decode().splitlines()
result={'count':len(names),'extensions':dict(collections.Counter(Path(n).suffix for n in names)),'outside_protogen':[n for n in names if not n.startswith('client/Assets/Res/Config/ProtoGen/')],'examples':[]}
for n in names[:4]:
    p=w/n;b=p.read_bytes();official=root/'exports-master/official-handbook-merge/ProtoGen'/Path(n).relative_to('client/Assets/Res/Config/ProtoGen')
    index=subprocess.check_output(['git','-C',str(w),'show','HEAD:'+n])
    result['examples'].append({'file':n,'bytes':len(b),'prefix':repr(b[:12]),'mtime':datetime.datetime.fromtimestamp(p.stat().st_mtime).isoformat(),'is_index_pointer':index.startswith(b'version https://git-lfs'),'same_official_export':official.exists() and b==official.read_bytes(),'sha256':hashlib.sha256(b).hexdigest(),'resolve':str(p.resolve())})
(root/'master-dirty-diagnostic.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
