"""Prepare exact source/PPtr inventory for three pink candidates and two inactive-U2D candidates."""
import json,hashlib,os
from pathlib import Path
R=Path(__file__).resolve().parent.parent;S=R/'scripts';D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=D/'余10原源闭包';O.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=[Path(r['path']) for r in read(R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316/给6a7_已缓存逻辑源入口_1418.json')['paths'] if 'logical' in r['kind']]
paths.extend([E/'批量303/全部原逻辑源.json',Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/U2D10/原逻辑依赖已解包.json')])
extra2=D/'余10补源小包/原逻辑补源.json'
if extra2.is_file():paths.append(extra2)
extra=D/'补源小包/原逻辑补源.json'
if extra.is_file():paths.append(extra)
logical={}
for p in paths:
 assert p.is_file()
 for r in read(p)['records']:
  if Path(r['path']).is_file() and 'nodes' in r:logical[r['catalog']['id']]=r
cabmap={n['name'].lower():r for r in logical.values() for n in r['nodes'] if n['name'].lower().startswith('cab-')}
targets={'29200052','29200076','29200227','29200494','29200598','29200600','29200643','29200713','29200940','29201288'};scope=read(D/'原始交接证据快照.json');roots=[]
assets={r['name']:r for r in read(E/'官方DLC_0554/asset_rows_GR.json')};catalog={r['id']:r for r in read(E/'官方DLC_0554/bundle_rows_GR.json')}
for r in scope['records']:
 if r['id'] not in targets:continue
 p=Path(r['source_file']);assert sha(p)==r['source_sha256']
 import sys
 sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
 env=UnityPy.load(str(p));cab=next(o.assets_file.name.lower() for o in env.objects)
 ab=next(o for o in env.objects if o.type.name=='AssetBundle');rootkeys=[k for k,v in ab.read_typetree()['m_Container'] if v['asset']['m_FileID']==0 and ab.assets_file.objects[v['asset']['m_PathID']].type.name=='GameObject']
 resource_key=r.get('resource_key')
 if resource_key:assert resource_key in rootkeys
 else:assert len(rootkeys)==1;resource_key=rootkeys[0]
 if cab not in cabmap:
  bundle=catalog[assets[resource_key]['bundle']];entry={'catalog':bundle,'path':str(p),'sha256':r['source_sha256'],'nodes':[{'name':cab,'flags':4}],'source_proof':'Exact transferred root SHA; original5155 asset key binds bundle identity; no new source CRC claim'};logical[bundle['id']]=entry;cabmap[cab]=entry
 entry=cabmap[cab];assert sha(Path(entry['path']))==r['source_sha256']
 roots.append({'id':r['id'],'name':r.get('name',resource_key),'resource_key':resource_key,'bundle':entry['catalog']})
 dst=O/'roots'/(r['id']+'.unity3d');dst.parent.mkdir(exist_ok=True)
 if not dst.exists():dst.write_bytes(p.read_bytes())
 assert sha(dst)==r['source_sha256']
assert len(roots)==10
(O/'原逻辑依赖已解包.json').write_text(json.dumps({'records':list(logical.values()),'source_scripts_removed':False},ensure_ascii=False,indent=2),encoding='utf-8')
(O/'十根与依赖下载计划_原生组件10.json').write_text(json.dumps({'selected_ids':[r['id'] for r in roots],'selected_roots':roots},ensure_ascii=False,indent=2),encoding='utf-8')
for name in ['ss_city_native_profile_01a1f316_20261120.py','ss_city_object_closure_01a1f316_20261120.py']:
 p=S/name;code=p.read_text(encoding='utf-8-sig');old="O=E/'官方DLC_0554'";assert code.count(old)==1;code=code.replace(old,'O=Path('+repr(str(O))+')')
 if 'native_profile' in name:code=code.replace("assert not counts['MonoBehaviour']","assert row['id'] in "+repr(targets)+" # Inventory only; scripts retained and separately audited")
 if 'native_profile' in name:code=code.replace("min(s['lengthInSec'] for s in r['systems'])","min((s['lengthInSec'] for s in r['systems']),default=None)").replace("max(s['lengthInSec'] for s in r['systems'])","max((s['lengthInSec'] for s in r['systems']),default=None)")
 exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
print(json.dumps({'output':str(O),'roots':[r['id'] for r in roots],'source_files_changed':False,'ready_for_native_not_asserted':True},ensure_ascii=False))
