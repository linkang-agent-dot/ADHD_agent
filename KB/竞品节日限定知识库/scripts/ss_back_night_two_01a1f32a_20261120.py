"""Read original serialized NightElement values for the two otherwise static-looking roots."""
import json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));audit=read(D/'后半原prefab动态审计.json');result=[]
for r in audit['records']:
 if r['id'] not in ('29200832','29200690'):continue
 env=UnityPy.load(r['source_path']);objs={o.path_id:o for o in env.objects};scripts=[]
 for m in r['original_attached_scripts']:scripts.append({'script':m,'tree':objs[int(m['path_id'])].read_typetree()})
 result.append({'id':r['id'],'name':r['name'],'source_path':r['source_path'],'source_sha256':r['source_sha256'],'original_scripts':scripts,'dynamic_verdict_not_changed':True})
out=D/'Night两根原字段.json';out.write_text(json.dumps({'records':result,'source_mutated':False},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False)[:6200])
