"""Resolve original legacy Default reference and authored duration, no manual playback."""
import json,sys,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120')
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=next(r for r in read(D/'后半原prefab动态审计.json')['records'] if r['id']=='29200086')
env=UnityPy.load(a['source_path']);af=next(o.assets_file for o in env.objects)
ref=a['original_legacy_animations'][0]['original_tree']['m_Animation']
cab=af.externals[ref['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower()
rows=read(E/'Night保留10闭包/原逻辑依赖已解包.json')['records']
src=next(r for r in rows if any(n['name'].lower()==cab for n in r['nodes']))
ce=UnityPy.load(src['path']);caf=next(o.assets_file for o in ce.objects if str(o.assets_file.name).lower()==cab)
clip=caf.objects[ref['m_PathID']];assert clip.type.name=='AnimationClip'
t=clip.read_typetree();out=E/'原时钟诊断/29200086';out.mkdir(exist_ok=True,parents=True)
(out/'原Default片段.json').write_text(json.dumps(t,ensure_ascii=False,indent=2),encoding='utf-8')
proof=dict(id=a['id'],source_root_path=a['source_path'],source_root_sha256=a['source_sha256'],original_component=a['original_legacy_animations'],clip_source_path=src['path'],clip_source_sha256=sha(Path(src['path'])),clip_reference=ref,clip_name=t['m_Name'],clip_fields={k:t[k] for k in ('m_Legacy','m_WrapMode','m_SampleRate','m_MuscleClip') if k in t},clip_tree_sha256=sha(out/'原Default片段.json'),source_mutated=False)
(out/'原Default片段证据.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(name=t['m_Name'],keys=list(t),muscle={k:v for k,v in t.get('m_MuscleClip',{}).items() if 'Time' in k},wrap=t.get('m_WrapMode'),legacy=t.get('m_Legacy')),ensure_ascii=False))
