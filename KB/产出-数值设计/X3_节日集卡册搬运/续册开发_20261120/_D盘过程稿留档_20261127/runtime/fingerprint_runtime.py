from pathlib import Path
import json,hashlib,subprocess
root=Path(__file__).parent;main=Path(r'C:\x3-project');w=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
plan=json.loads((root/'overlay-applied.json').read_text(encoding='utf-8'))
for rel,item in plan.items():assert hashlib.sha256((main/rel).read_bytes()).hexdigest()==item['sha256'],rel
ui=['client/Assets/Scripts/UI/CardBook/'+f for f in ['UICardBook.cs','UICardBookEntrance.cs','CardGroupItem.cs','UICardBookHandbook.cs','UICardBookFestival.cs']]+['client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab']
values=[]
for rel in ui:
    a=(main/rel).read_bytes();b=(w/rel).read_bytes()
    exact=a.replace(b'\r\n',b'\n')==b.replace(b'\r\n',b'\n')
    values.append({'file':rel,'main_sha256':hashlib.sha256(a).hexdigest(),'feature_sha256':hashlib.sha256(b).hexdigest(),'same_source_normalized':exact})
    if not exact:
        diff=subprocess.run(['git','diff','--no-index','--ignore-space-at-eol','--',str(w/rel),str(main/rel)],capture_output=True).stdout
        (root/(Path(rel).name+'.main-vs-feature.diff')).write_bytes(diff)
assert all(x['same_source_normalized'] for x in values),values
(root/'tested-source-fingerprints.json').write_text(json.dumps({'overlay_files':len(plan),'ui_sources':values,'normalized_UI_sources_equal_feature':True},indent=2),encoding='utf-8')
p=root.parent/'gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'))
m['targets']={path:hashlib.sha256(Path(path).read_bytes()).hexdigest() for path in m['targets']}
m['build']={'status':'pass','log':str(root.parent/'df/client-build.log'),'exit_code':0,'actual_editor_compile':str(root/'compiled-candidate.json')}
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('All',len(plan),'overlay hashes exact; 6 UI source/prefab contents match delivered feature (LF normalized)')
