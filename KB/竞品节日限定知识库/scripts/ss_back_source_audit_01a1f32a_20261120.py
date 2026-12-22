"""Read-only exact root hierarchy audit; component evidence is not render acceptance."""
import collections,gc,hashlib,json,sys,struct,zlib
from pathlib import Path
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope=read(D/'范围与进度.json');logical_path=U/'批量303/全部原逻辑源.json';logical=read(logical_path);bybundle={r['catalog']['id']:r for r in logical['records']};assets=read(U/'官方DLC_0554/asset_rows_GR.json');byname=collections.defaultdict(list)
for a in assets:byname[a['name']].append(a)
caps={r['id']:r for r in read(U/'官方DLC_0554/样本可行性预检.json')['records']};records=[]
catalog_rows=read(U/'官方DLC_0554/bundle_rows_GR.json');catalog={b['id']:b for b in catalog_rows};catalog_names={(b['group'],b['name']):b for b in catalog_rows};vfs_cache={};extra_sources=[]
def resolve_original(bid):
 if bid in bybundle:return bybundle[bid]
 b=catalog[bid];parent=catalog_names[(b['group'],b['vfs'])] if b['vfs'] else b;physical=U/'官方DLC_0554/physical'/parent['group']/parent['hash']
 if not physical.is_file():physical=E/'原根补取/physical'/parent['group']/parent['hash']
 assert physical.is_file(),('original physical source not locally available',bid,str(physical))
 if parent['id'] not in vfs_cache:
  raw=physical.read_bytes();assert len(raw)==parent['size'] and zlib.crc32(raw)==parent['crc'];chunks={}
  if b['vfs']:
   assert raw[:4]==b'\0SOS';_,page,count=struct.unpack_from('<III',raw,4);members=sorted([x for x in catalog_rows if x['group']==parent['group'] and x['vfs']==parent['name']],key=lambda x:x['id']);assert len(members)==count
   for i in range(count):idx,block,size=struct.unpack_from('<III',raw,16+12*i);chunks[members[idx]['id']]=(block*page,size)
  else:chunks[bid]=(0,len(raw))
  vfs_cache[parent['id']]=(raw,chunks)
 raw,chunks=vfs_cache[parent['id']];pos,size=chunks[bid];chunk=raw[pos:pos+size];assert len(chunk)==b['size'] and zlib.crc32(chunk)==b['crc'];prefix=chunk.find(b'UnityFS\0');assert 0<=prefix<=4096;h=chunk.index(b'\0',prefix+12);v=chunk.index(b'\0',h+1);length,=struct.unpack_from('>q',chunk,v+1);unity=chunk[prefix:prefix+length];assert len(unity)==length
 out=E/'原根补取'/b['group']/(str(bid)+'.unity3d');out.parent.mkdir(parents=True,exist_ok=True)
 if out.exists():assert out.read_bytes()==unity
 else:out.write_bytes(unity)
 item={'catalog':b,'source_path':str(physical),'path':str(out),'sha256':sha(out),'original_member_CRC_verified':True,'physical_crc_verified':True,'UnityFS_header_and_payload_unchanged':True,'stripped_prefix_bytes':prefix,'trailing_bytes':len(chunk)-prefix-length};extra_sources.append(item);bybundle[bid]=item;return item
for own in scope['records']:
 sid=own['id'];key=own['resource_key'];rec={'id':sid,'ordinal':own['ordinal'],'name':own['name'],'resource_key':key,'has_dynamic':None,'dynamic_verdict':'未确定','qualified':False,'source_qualification_distinct_from_media':True}
 try:
  matches=byname[key];assert len(matches)==1,('original asset-name match count',len(matches));asset=matches[0];bundle=resolve_original(asset['bundle']);p=Path(bundle['path']);assert p.is_file() and sha(p)==bundle['sha256'];env=UnityPy.load(str(p));objects=list(env.objects);byid={o.path_id:o for o in objects};ab=next(o for o in objects if o.type.name=='AssetBundle');bindings=[v for k,v in ab.read_typetree()['m_Container'] if k==key];assert len(bindings)==1 and bindings[0]['asset']['m_FileID']==0;rootgo=bindings[0]['asset']['m_PathID'];trs={o.path_id:o.read_typetree() for o in objects if o.type.name=='Transform'};roots=[pid for pid,t in trs.items() if t['m_GameObject']['m_PathID']==rootgo];assert len(roots)==1
  todo=roots[:];gids=set();counts=collections.Counter();ps=[];animators=[];scripts=[];legacy=[]
  while todo:
   t=trs[todo.pop()];gid=t['m_GameObject']['m_PathID'];assert gid not in gids;gids.add(gid);go=byid[gid].read_typetree();todo.extend(c['m_PathID'] for c in t['m_Children'])
   for c in go['m_Component']:
    ptr=c['component'];assert ptr['m_FileID']==0;obj=byid[ptr['m_PathID']];kind=obj.type.name;counts[kind]+=1
    if kind=='ParticleSystem':
     q=obj.read_typetree();ps.append({'path_id':str(obj.path_id),'game_object_name':go['m_Name'],'playOnAwake':q['playOnAwake'],'looping':q['looping'],'lengthInSec':q['lengthInSec'],'simulationSpeed':q['simulationSpeed']})
    elif kind=='Animator':
     q=obj.read_typetree();animators.append({'path_id':str(obj.path_id),'game_object_name':go['m_Name'],'enabled':q['m_Enabled'],'controller':q['m_Controller']})
    elif kind=='Animation':
     q=obj.read_typetree();legacy.append({'path_id':str(obj.path_id),'game_object_name':go['m_Name'],'original_tree':q})
    elif kind=='MonoBehaviour':
     q=obj.read_typetree();sp=q['m_Script'];ms=byid[sp['m_PathID']].read_typetree() if sp['m_FileID']==0 else {};scripts.append({'path_id':str(obj.path_id),'game_object_name':go['m_Name'],'enabled':q.get('m_Enabled'),'original_m_Script':sp,'class':ms.get('m_ClassName'),'namespace':ms.get('m_Namespace'),'assembly':ms.get('m_AssemblyName')})
  rec.update(source_path=str(p),source_sha256=bundle['sha256'],source_physical_path=bundle['source_path'],original_member_CRC_verified=bundle['original_member_CRC_verified'],original_asset_index=asset,root_game_object_path_id=str(rootgo),root_hierarchy_game_objects=len(gids),component_counts=dict(counts),original_particle_systems=ps,original_animators=animators,original_attached_scripts=scripts,script_class_candidates_from_bundle=caps.get(sid,{}).get('scripts',[]))
  rec['original_legacy_animations']=legacy
  if ps or animators or legacy:
   rec.update(has_dynamic=True,dynamic_verdict='有动态',dynamic_evidence=f'原索引精确容器根的Transform子树：{len(ps)} ParticleSystem、{len(animators)} Animator、{len(legacy)} Animation；不使用整bundle计数代替根层级证据。',render_capability='requires_original_script_semantics' if scripts else 'native_component_candidate_not_visual_qualification')
  else:rec['unknown_reason']='根层级未见PS/Animator/Animation；尚未穷尽原脚本、UV/材质序列和其他动态机制，不能判静态。'
  del env,objects,byid,trs;gc.collect()
 except Exception as ex:rec['unknown_reason']=repr(ex)
 records.append(rec)
extra_path=E/'原根补取/原逻辑补取.json';extra_path.parent.mkdir(parents=True,exist_ok=True)
if extra_path.exists():
 previous=read(extra_path)['records'];merged={r['catalog']['id']:r for r in previous};merged.update({r['catalog']['id']:r for r in extra_sources});extra_sources=list(merged.values())
extra_path.write_text(json.dumps({'records':extra_sources,'no_network_download':True,'source_mutated':False},ensure_ascii=False,indent=2),encoding='utf-8')
out=D/'后半原prefab动态审计.json';result={'at':datetime.now().astimezone().isoformat(),'source_mapping_sha256':scope['source_mapping_sha256'],'logical_index':str(logical_path),'logical_index_sha256':sha(logical_path),'extra_original_sources':str(extra_path),'scope_count':len(records),'dynamic':sum(r['has_dynamic'] is True for r in records),'static':0,'unknown':sum(r['has_dynamic'] is None for r in records),'source_mutated':False,'media_count':0,'records':records};out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='records'},ensure_ascii=False));print(json.dumps({'unknown':[{'id':r['id'],'reason':r.get('unknown_reason')} for r in records if r['has_dynamic'] is None]},ensure_ascii=False))
