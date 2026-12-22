"""Exact16088: preserve the source null root director and native external child Timeline."""
import hashlib,json,shutil,sys,warnings
from pathlib import Path
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/LWNova_01a1f316_20261120');V=E/'source_view';P=R/'美术资产/交付暂存/A主城_20261119';sid='16088'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sid in read(P/'LW_Nova重试_01a1f316/重试队列.json')['dual_Director_ids']
src=R/'scripts/export_lw_city_runtime_support.py';code=src.read_text(encoding='utf-8-sig');old="Path(r'D:\\gamelab_cache\\last_war\\city_dlc_20261119')";assert code.count(old)==1;code=code.replace(old,repr(V).replace('WindowsPath','Path'));sys.argv=[str(src),'--skin-ids',sid];exec(compile(code,str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
mapping=read(V/'city_root_dlc_map.json');rec=next(r for r in mapping['records'] if r['id']==sid);index=mapping['bundle_index'];seen=set();todo=[b['id'] for b in rec['bundles']]
while todo:
 bid=todo.pop()
 if bid in seen:continue
 seen.add(bid);todo.extend(index[str(bid)]['dependencies'])
env=UnityPy.load(*[str(V/'original_cdn'/index[str(b)]['name']) for b in sorted(seen)]);assets={o.assets_file.name.casefold():o.assets_file for o in env.objects};audit=read(R/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定/16088.json')
source=V/'original_cdn'/rec['bundles'][0]['name'];assert sha(source)==audit['source']['sha256'];rootenv=UnityPy.load(source.read_bytes());root=next(o for o in rootenv.objects if str(o.path_id)==audit['root_path_id']);af=assets[root.assets_file.name.casefold()]
proof=read(V/'night/16088_playback_topology.json');assert len(proof['directors'])==2 and not proof['source_empty_default_specs']
for d in proof['directors']:
 ref=d['fields']['m_PlayableAsset']
 if not ref['m_PathID']:continue
 target=af if not ref['m_FileID'] else assets[af.externals[ref['m_FileID']-1].path.replace('\\','/').split('/')[-1].casefold()];obj=target.objects[ref['m_PathID']];t=obj.read_typetree();d.update(playable_asset_name=t['m_Name'],external_asset_source_file=target.name,external_asset_path_id=str(obj.path_id))
primary=[d for d in proof['directors'] if d['source_active_in_hierarchy'] and d['fields']['m_Enabled']==1 and d['fields']['m_InitialState']==1 and d['fields']['m_WrapMode']==1 and d.get('playable_asset_name')];assert len(primary)==1 and primary[0]['path']==[1]
nulls=[d for d in proof['directors'] if not d['fields']['m_PlayableAsset']['m_PathID']];assert len(nulls)==1 and nulls[0]['path']==[]
f=V/'night/16088_playback_topology_resolved.json';f.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
src=R/'scripts/stage_lw_particle_batch.py';code=src.read_text(encoding='utf-8-sig');assert code.count(old)==1;code=code.replace(old,repr(V).replace('WindowsPath','Path'))
oldguard="assert output_root.resolve().is_relative_to((ROOT/'美术资产/交付暂存/A主城_20261119/原AWM输入').resolve()) or output_root.resolve().is_relative_to(Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM输入').resolve())";assert oldguard in code;code=code.replace(oldguard,"assert output_root.resolve()==Path('E:/CompetitorRender/LWNova_01a1f316_20261120/原生输入').resolve()")
start=code.index('    scope=json.loads(');end=code.index('\ngroups={}',start);code=code[:start]+"    assert wanted=={'16088'}\n"+code[end:]
oldgate="assert audit['component_counts'].get('PlayableDirector')==1 or (args.source_authored_playback and primary_director) or args.source_managed_timeline";assert oldgate in code;code=code.replace(oldgate,"assert r['id']=='16088' and audit['component_counts'].get('PlayableDirector')==2 and not support['scripts']")
revision='owned25-dual16088-0827';srcargv=[str(src),'--skin-ids',sid,'--timeline','--revision',revision,'--output-root',str(E/'原生输入'),'--width','1024','--height','1024'];sys.argv=srcargv
exec(compile(code,str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
out=E/'原生输入'/('lwcity_'+revision)
for label in ['diagnostic','cycle']:
 request=out/'requests'/(sid+'-'+label+'.json');cfg=read(request);cfg.update(sourcePrimaryDirectorPath=primary[0]['path'],sourcePrimaryDirectorAssetName=primary[0]['playable_asset_name'],sourcePlaybackTopologyProof={'path':str(f),'sha256':sha(f),'source_root_sha256':audit['source']['sha256']},originalEmptySimpleDefaults=[]);assert cfg['expectedDirectors']==2 and not cfg['restoreSimpleAnimations'];request.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
archive=P/'原宿主_v25-before-managed-timeline-0723';m=read(archive/'manifest.json');frozen=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM输入/lwcity_v25-authored-OO2-0714');ident=read(frozen/'input.json');assert sha(frozen/'LwCityOriginal.apk')==m['apk_sha256']==ident['sha256']
for f in m['files']:assert sha(Path(f['archive']))==f['sha256']
for name in ['LwCityOriginal.apk','device_batch.py','png_probe.py']:shutil.copyfile(frozen/name,out/name)
ident.update(revision=revision,source_archive=str(archive),source_archive_manifest_sha256=sha(archive/'manifest.json'),source_primary_director_proof=str(V/'night/16088_playback_topology_resolved.json'));(out/'input.json').write_text(json.dumps(ident,indent=2),encoding='utf-8')
print(json.dumps({'input':str(out),'primary':primary[0]['playable_asset_name'],'original_null_root_director_retained':True,'APK_sha256':ident['sha256']},ensure_ascii=False))
