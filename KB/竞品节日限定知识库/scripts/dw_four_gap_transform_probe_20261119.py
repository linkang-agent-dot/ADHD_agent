"""Read-only native Transform/hash coverage for four unprepared single-rig roots; no Blender."""
import json,zlib
from pathlib import Path
from dw_single_rig_batch_20261119 import CACHE,ROOT,OUT,read_json,write_json,load_bundle
targets={'WorldTroopSkin_Feiting','WorldTroopSkin_FoodCar','WorldTroopSkin_Huochetou','WorldTroopSkin_DiaoYuQianShuiTing'}
inventory=read_json(OUT/'inventory.json');cabmap=read_json(CACHE/'dark_war_survival/march_motion/original_index/cab_to_bundle.json')
old={f['bundle']:f['path'] for f in read_json(ROOT/'美术资产/DarkWar_原资源播放链/原资源播放清单.json')['files']};cache={}
def cached(cab):
    if cab not in cache:
        bundle=cabmap[cab];paths=([Path(old[bundle])] if bundle in old else [])+[OUT/'source'/Path(bundle).name,CACHE/'dark_war_survival/march_motion/raw_source'/Path(bundle).name]
        p=next(p for p in paths if p.is_file());env,objects=load_bundle(p);cache[cab]={'env':env,'objects':objects,'source':str(p)}
    return cache[cab]
root_source=read_json(CACHE/'march_prefab_original_components.json');rootcab=root_source['cab'];objects=cached(rootcab)['objects']
crc_checks=[]
for r in read_json(OUT/'prepared.json')['records'][:2]:
    cab=next(k for k,v in cabmap.items() if v==r['source_avatar_bundle']);avatar=cached(cab)['objects'][int(r['source_avatar_id'])].read_typetree()
    crc_checks.extend(int(h)&0xffffffff==zlib.crc32(path.encode('utf-8')) for h,path in avatar['m_TOS'])
assert crc_checks and all(crc_checks)
rows=[]
for row in inventory['rows']:
    if row['model'] not in targets:continue
    output={'model':row['model'],'name':row['name']}
    try:
        monos=[m for m in row['monos'] if m.get('verified_state_array')];assert len(monos)==1
        mono=monos[0];run=next(r for r in mono['verified_state_array'] if r['alias']=='run');output['original_run_pointer']=run['clip']
        assert int(run['clip']['m_PathID'])!=0,'Native run PPtr is null'
        cab=rootcab if not run['clip']['m_FileID'] else inventory['externals'][run['clip']['m_FileID']-1].rsplit('/',1)[-1].lower()
        clip=cached(cab)['objects'][int(run['clip']['m_PathID'])].read_typetree();bindings=clip['m_ClipBindingConstant']['genericBindings']
        output.update(clip_name=clip['m_Name'],source_clip=str(cached(cab)['source']),source_fps=clip['m_SampleRate'],source_duration=clip['m_MuscleClip']['m_StopTime'],source_loop=clip['m_MuscleClip']['m_LoopTime'],binding_types=sorted(set((b['typeID'],b['attribute']) for b in bindings)))
        actor=objects[int(mono['id'])].read(check_read=False).m_GameObject.m_PathID;queue=[(actor,'')];nodes={};seen=set()
        while queue:
            gid,path=queue.pop(0)
            if gid in seen:continue
            seen.add(gid);go=objects[gid].read_typetree()
            for ref in go['m_Component']:
                ptr=ref.get('component',ref)
                if ptr['m_FileID'] or not ptr['m_PathID']:continue
                obj=objects[int(ptr['m_PathID'])]
                if obj.type.name!='Transform':continue
                t=obj.read_typetree();hash_=zlib.crc32(path.encode('utf-8'));nodes.setdefault(hash_,[]).append({'path':path,'transform_id':str(obj.path_id),'position':t['m_LocalPosition'],'rotation':t['m_LocalRotation'],'scale':t['m_LocalScale']})
                for child in t['m_Children']:
                    if child['m_FileID']==0 and child['m_PathID'] in objects:
                        cg=objects[child['m_PathID']].read_typetree()['m_GameObject']['m_PathID'];cname=objects[cg].read_typetree()['m_Name'];queue.append((cg,(path+'/'+cname).lstrip('/')))
        hashes=sorted(set(b['path'] for b in bindings if b['typeID']==4));resolved=[h for h in hashes if h in nodes and len(nodes[h])==1];unresolved=[h for h in hashes if h not in resolved]
        output.update(actor_game_object_id=str(actor),actual_transform_count=sum(len(n) for n in nodes.values()),transform_binding_hashes=len(hashes),resolved_transform_hashes=len(resolved),unresolved_transform_hashes=unresolved,source_transform_rest_map={str(h):nodes[h][0] for h in resolved},can_use_original_transform_rest_without_avatar=not unresolved,avatar_constructed=False)
        if row['model']=='WorldTroopSkin_FoodCar':output['prior_failure_detail']='Old sampler guards sourceFPS==30; actualFPS='+str(clip['m_SampleRate']) if clip['m_SampleRate']!=30 else 'Investigate sample_clip binding support; detailed binding types retained'
    except Exception as error:output['gap']=str(error)
    rows.append(output)
write_json(OUT/'four_gap_transform_probe.json',{'rows':rows,'crc32_verified_against_original_avatar_tos_entries':len(crc_checks),'all_original_hash_checks_passed':True,'scope':'Read-only cached original prefabs/clips only; no Avatar invented, no Blender or GPU process launched.'})
print(json.dumps({'crc_checks':len(crc_checks),'rows':[{k:v for k,v in r.items() if k!='source_transform_rest_map'} for r in rows]},ensure_ascii=False)[:4500])
