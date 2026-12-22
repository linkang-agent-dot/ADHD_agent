"""Inspect remaining exact roots, including NightElement's named runtime Sprite references."""
import hashlib,importlib.util,json,struct,sys,zlib,warnings
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';B=E/'批量303';A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
spec=importlib.util.spec_from_file_location('ss_original_unwrap',R/'scripts/ss_city_dlc_assemble_01a1f316_20261120.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
plan=read(B/'原生84_取源计划.json');extras=read(B/'补查12根_原源计划.json');job=E/'下载作业/20261120-004431-9817c7';extra=read(job/'out/download_manifest.json');assert extra['complete']
locators={r['catalog']['id']:r for r in read(B/'必要物理源定位.json')['records']}
for r in extra['receipts']:
 p=job/r['path'];assert r['accepted'] and sha(p)==r['sha256'];locators[r['physical_source']['id']]={'catalog':r['physical_source'],'path':str(p),'sha256':r['sha256']}
allrows=read(O/'bundle_rows_GR.json');bundles={r['id']:r for r in allrows};names={(r['group'],r['name']):r for r in allrows};assets=read(O/'asset_rows_GR.json');asset_names={}
for r in assets:asset_names.setdefault(r['name'].casefold(),[]).append(r)
original={r['id']:r for r in read(A/'加载映射总账.json')['records']};selected={r['id']:r for r in extras['selected_roots']}
for r in plan['remaining_script_candidates']:selected[r['id']]={'id':r['id'],'name':r['name'],'resource_key':r['resource_key'],'bundle':bundles[r['bundle_id']]}
assert len(selected)==219;cache={};results=[];out=B/'其余219原根';out.mkdir(exist_ok=True)
for sid,row in selected.items():
 c=row['bundle'];parent=names[(c['group'],c['vfs'])] if c['vfs'] else c;physical=Path(locators[parent['id']]['path'])
 if c['vfs']:
  if parent['id'] not in cache:
   raw=physical.read_bytes();assert len(raw)==parent['size'] and zlib.crc32(raw)==parent['crc'];_,page,count=struct.unpack_from('<III',raw,4);members=sorted([r for r in allrows if r['group']==c['group'] and r['vfs']==c['vfs']],key=lambda r:r['id']);assert len(members)==count;table={}
   for i in range(count):idx,block,size=struct.unpack_from('<III',raw,16+12*i);table[members[idx]['id']]=(block*page,size)
   cache[parent['id']]=(raw,table)
  raw,table=cache[parent['id']];start,size=table[c['id']];chunk=raw[start:start+size]
 else:chunk=physical.read_bytes()
 assert len(chunk)==c['size'] and zlib.crc32(chunk)==c['crc'];bundle,proof=mod.unwrap(chunk);p=out/(sid+'.unity3d')
 if p.exists():assert p.read_bytes()==bundle
 else:p.write_bytes(bundle)
 env=UnityPy.load(bundle);objects={o.path_id:o for o in env.objects};ab=next(o for o in objects.values() if o.type.name=='AssetBundle');binding=[v for k,v in ab.read_typetree()['m_Container'] if k.casefold()==row['resource_key'].casefold()];assert len(binding)==1 and binding[0]['asset']['m_FileID']==0;gid=binding[0]['asset']['m_PathID'];trs={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};tid=next(i for i,t in trs.items() if t['m_GameObject']['m_PathID']==gid);paths={};todo=[(tid,[])];counts=Counter();scripts=[];sprite_refs=[]
 while todo:
  tid,path=todo.pop();t=trs[tid];goid=t['m_GameObject']['m_PathID'];paths[goid]=path;go=objects[goid].read_typetree();todo.extend((c['m_PathID'],path+[i]) for i,c in enumerate(t['m_Children']))
  for cp in go['m_Component']:
   obj=objects[cp['component']['m_PathID']];counts[obj.type.name]+=1
   if obj.type.name!='MonoBehaviour':continue
   mt=obj.read_typetree();ref=mt['m_Script'];st=objects[ref['m_PathID']].read_typetree() if not ref['m_FileID'] else {};sc={'class':st.get('m_ClassName','external_unresolved'),'namespace':st.get('m_Namespace'),'assembly':st.get('m_AssemblyName'),'gameobject':go['m_Name'],'object_path':path,'component_path_id':str(obj.path_id),'source_fields':mt};scripts.append(sc)
   if sc['class']=='NightElement' and mt.get('SpriteName'):
    matches=asset_names.get(mt['SpriteName'].casefold(),[]);sprite_refs.append({'object_path':path,'SpriteName':mt['SpriteName'],'source_renderer_ref':mt.get('SpriteRenderer'),'type':mt.get('type'),'light':mt.get('light'),'night':mt.get('night'),'asset_matches':matches})
 result={'id':sid,'name':row['name'],'resource_key':row['resource_key'],'original_config_key':original[sid]['kingdom']['resource_key'],'source_bundle':c,'source_file':str(p),'source_sha256':sha(p),'root_gameobject_path_id':str(gid),'component_counts':dict(counts),'scripts':scripts,'runtime_named_Sprite_refs':sprite_refs,'native_only_dynamic_candidate':not scripts and any(counts.get(k,0) for k in ['Animator','ParticleSystem','Animation']),'qualified':False};(out/(sid+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');results.append({'id':sid,'evidence':str(out/(sid+'.json')),'counts':dict(counts),'script_classes':dict(Counter(s['class'] for s in scripts)),'named_sprites':len(sprite_refs),'named_sprite_missing':sum(not r['asset_matches'] for r in sprite_refs),'native_only_dynamic_candidate':result['native_only_dynamic_candidate']})
report={'count':len(results),'records':results,'new_native_candidates':[r['id'] for r in results if r['native_only_dynamic_candidate']],'source_body_not_modified':True,'original_casefold_matches_preserved':True,'qualified_count':0};(B/'其余219_原根结构总账.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'scanned':len(results),'new_native':report['new_native_candidates'],'scripts':dict(sum((Counter(r['script_classes']) for r in results),Counter())),'named_sprites':sum(r['named_sprites'] for r in results),'named_sprites_missing':sum(r['named_sprite_missing'] for r in results)},ensure_ascii=False))
