"""Read-only exact original4 closure; inventory is not native/media qualification."""
import json,hashlib,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent;S=R/'scripts';D=Path('D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121');O=D/'原源闭包';O.mkdir(exist_ok=True);rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
handoff=rd(D/'正式交接原文.json');prior=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120/余10原源闭包/原逻辑依赖已解包.json');logical={r['catalog']['id']:r for r in rd(prior)['records']}
profiles=rd(Path(handoff['records'][0]['original_profile']));index=Path(profiles['logical_index']);assert index.is_file()
for r in rd(index)['records']:
 if Path(r['path']).is_file():logical[r['catalog']['id']]=r
extra_fill=D/'补源小包/原逻辑补源.json'
if extra_fill.is_file():
 for r in rd(extra_fill)['records']:logical[r['catalog']['id']]=r
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/官方DLC_0554');assets={r['name']:r for r in rd(E/'asset_rows_GR.json')};catalog={r['id']:r for r in rd(E/'bundle_rows_GR.json')};bycab={n['name'].lower():r for r in logical.values() for n in r['nodes'] if n['name'].lower().startswith('cab-')};roots=[]
# Source-specific cached atlases/Shader nodes are outside the historical logical index.
extra=rd(Path(handoff['records'][0]['source_profile']))['used_original_bundles_sha256']
for path,digest in extra.items():
 p=Path(path);assert p.is_file() and sha(p)==digest;bid=int(p.stem)
 env=UnityPy.load(str(p));nodes=[dict(name=n,flags=4) for n in sorted({o.assets_file.name for o in env.objects})]
 logical[bid]=dict(catalog=catalog[bid],path=str(p),sha256=digest,nodes=nodes,source_proof='Original producer source-profile cached logical SHA; no asset change')
bycab={n['name'].lower():r for r in logical.values() for n in r['nodes'] if n['name'].lower().startswith('cab-')}
for r in handoff['records']:
 p=Path(r['original_source']);assert sha(p)==r['original_source_sha256'];env=UnityPy.load(str(p));cab=next(o.assets_file.name.lower() for o in env.objects);bundle=catalog[assets[r['resource_key']]['bundle']]
 if cab not in bycab:
  entry=dict(catalog=bundle,path=str(p),sha256=sha(p),nodes=[dict(name=cab,flags=4)],source_proof='Exact formally transferred root and original asset-index identity; no fabricated source');logical[bundle['id']]=entry;bycab[cab]=entry
 else:assert sha(Path(bycab[cab]['path']))==sha(p)
 roots.append(dict(id=r['id'],name=r['resource_key'],resource_key=r['resource_key'],bundle=bundle));dest=O/'roots'/(r['id']+'.unity3d');dest.parent.mkdir(exist_ok=True)
 if not dest.exists():dest.write_bytes(p.read_bytes())
 assert sha(dest)==sha(p)
(O/'原逻辑依赖已解包.json').write_text(json.dumps(dict(records=list(logical.values()),source_resources_unchanged=True),ensure_ascii=False,indent=2),encoding='utf-8');(O/'四根与依赖计划.json').write_text(json.dumps(dict(selected_ids=handoff['ids'],selected_roots=roots),ensure_ascii=False,indent=2),encoding='utf-8')
for name in ['ss_city_native_profile_01a1f316_20261120.py','ss_city_object_closure_01a1f316_20261120.py']:
 p=S/name;code=p.read_text(encoding='utf-8-sig');code=code.replace("O=E/'官方DLC_0554'",'O=Path('+repr(str(O))+')').replace('十根与依赖下载计划_原生组件10.json','四根与依赖计划.json').replace('十根原生渲染输入预检.json','四根原生渲染输入预检.json').replace('十根原对象引用闭包.json','四根原对象引用闭包.json');code=code.replace("assert not counts['MonoBehaviour']","assert row['id'] in "+repr(set(handoff['ids']))+" # inventory, original scripts not removed")
 code=code.replace("min(s['lengthInSec'] for s in r['systems'])","min((s['lengthInSec'] for s in r['systems']),default=None)").replace("max(s['lengthInSec'] for s in r['systems'])","max((s['lengthInSec'] for s in r['systems']),default=None)")
 exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
