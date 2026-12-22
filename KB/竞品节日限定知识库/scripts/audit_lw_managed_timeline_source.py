"""Trace the exact configured root's original SimpleTimelinePlayer first autoplay entry."""
import argparse,hashlib,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);args=ap.parse_args()
root=Path(__file__).resolve().parent.parent;base=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
audit=read(root/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定'/(args.id+'.json'))
mapping=read(base/'city_root_dlc_map.json');record=next(r for r in mapping['records'] if r['id']==args.id);index=mapping['bundle_index'];todo=[b['id'] for b in record['bundles']];seen=set()
while todo:
    bid=todo.pop()
    if bid in seen:continue
    seen.add(bid);todo.extend(index[str(bid)]['dependencies'])
files=[base/'original_cdn'/index[str(bid)]['name'] for bid in seen];missing=[str(p) for p in files if not p.is_file()];assert not missing,missing
env=UnityPy.load(*[str(p) for p in files]);assets={o.assets_file.name.casefold():o.assets_file for o in env.objects}
def resolve(origin,ptr):
    if not ptr['m_PathID']:return None
    af=origin.assets_file
    if ptr['m_FileID']:af=assets[af.externals[ptr['m_FileID']-1].path.replace('\\','/').split('/')[-1].casefold()]
    return af.objects[ptr['m_PathID']]
roots=[]
for obj in env.objects:
    if obj.type.name!='AssetBundle':continue
    for name,item in obj.read_typetree()['m_Container']:
        if name.lower()==record['manifest_paths'][0].lower():roots.append(resolve(obj,item['asset']))
assert len(roots)==1;configured=roots[0];objects=configured.assets_file.objects
transforms={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};paths={};todo=[(next(pid for pid,t in transforms.items() if t['m_GameObject']['m_PathID']==configured.path_id),[])]
while todo:
    tid,path=todo.pop();t=transforms[tid];paths[t['m_GameObject']['m_PathID']]=path;todo.extend((c['m_PathID'],path+[i]) for i,c in enumerate(t['m_Children']))
players=[]
for obj in objects.values():
    if obj.type.name!='MonoBehaviour':continue
    t=obj.read_typetree();gid=t['m_GameObject']['m_PathID']
    if gid not in paths:continue
    script=resolve(obj,t['m_Script'])
    if script.read_typetree()['m_ClassName']=='SimpleTimelinePlayer':players.append((obj,t,paths[gid]))
assert len(players)==1;player,fields,path=players[0];assert fields['m_Enabled']==1 and fields['playOnAwake'] and fields['timelines']
first=fields['timelines'][0];origin=resolve(player,first['origin']);optimization=resolve(player,first['optimization']);director=resolve(player,first['timelineDirector']);assert origin and optimization and director and first['name']=='idle' and first['duration']>0
native_spec={'managerPath':path,'name':first['name'],'duration':first['duration'],'originAssetName':origin.read_typetree()['m_Name'],'optimizationAssetName':optimization.read_typetree()['m_Name'],'timelines':len(fields['timelines']),'controlClips':len(first['controlClips']),'animationClips':len(first['animationClips']),'timePoints':len(first['timePoints']),'nonnullControls':sum(bool(c['gameObject']['m_PathID']) for c in first['controlClips']),'nonnullAnimations':sum(bool(c['animation']['m_PathID']) for c in first['animationClips'])}
value={'id':args.id,'source':audit['source'],'source_manager_component_id':str(player.path_id),'source_manager_fields':fields,'source_first_entry':first,'native_spec':native_spec,'scope':'Original automatic first entry only; all original classes, assets, controls and clocks must be restored. No host Play/SetTime or synthetic replacement.'}
p=base/'night'/(args.id+'_original_managed_timeline.json');text=json.dumps(value,ensure_ascii=False,indent=2)
if p.exists():assert p.read_text(encoding='utf-8')==text,'Preserve an already-referenced source proof'
else:p.write_text(text,encoding='utf-8')
print(json.dumps({'proof':str(p),'native_spec':native_spec},ensure_ascii=False))
