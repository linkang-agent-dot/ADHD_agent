import json,re
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_display_chain_20261117/model_unity');rs=[]
for folder in P.iterdir():
 f=next((folder/'Unity/Prefab').glob('*.prefab'));s=f.read_text(encoding='utf-8');classes=[int(x) for x in re.findall(r'^--- !u!(\d+)',s,re.M)];u=json.loads((folder/'Unity/unity_source.json').read_text(encoding='utf-8'));rs.append({'assetPath':folder.name,'prefab':str(f),'source':str(folder/'Unity/unity_source.json'),'staticDisplay':u.get('staticDisplay'),'rigEvaluatedToStatic':u.get('rigEvaluatedToStatic'),'animationVerified':u.get('animationVerified'),'shaderRestoration':u.get('shaderRestoration'),'class_counts':{str(c):classes.count(c) for c in sorted(set(classes))},'particleSystem_count':classes.count(198),'playableDirector_count':classes.count(320)})
(Path(r'D:\gamelab_cache\la_display_chain_20261117')/'converted_static_export_limits.json').write_text(json.dumps(rs,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps([{'name':r['assetPath'],'particles':r['particleSystem_count'],'directors':r['playableDirector_count'],'static':r['staticDisplay']} for r in rs],ensure_ascii=False))
