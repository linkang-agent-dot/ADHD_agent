"""Register a source-proven owned host extension after freezing and reviewing the prior revision."""
import argparse,hashlib,json,shutil
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);ap.add_argument('--base-archive',required=True);ap.add_argument('--types',nargs='*',default=[],type=Path);ap.add_argument('--changes',required=True);ap.add_argument('--nova-counter',action='store_true');args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;TL=ROOT/'scripts/lw_timeline_front_01a1f32a';PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119');STAGE=ROOT/'美术资产/交付暂存/A主城_20261119';BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert args.revision.replace('-','').isalnum() and '/' not in args.base_archive and '\\' not in args.base_archive
old=STAGE/args.base_archive;assert sha(PROJECT/'Assets/OriginalPreview/LwTimelinePlayer.cs')==sha(old/'LwTimelinePlayer.cs')
for p in (PROJECT/'Assets/OriginalRuntime').glob('*.cs'):assert sha(p)==sha(old/p.name)
previous=read(TL/'source_origins.json');current=next(r for r in previous['upstream_revisions'] if r['revision']==previous['current_revision'])
types=list(current.get('original_types',[]))
for source in args.types:
    assert source.resolve().parent==(BASE/'decompiled_retained').resolve()
    proof=read(source.with_suffix('.provenance.json'));assert not proof['semantic_edits'] and sha(source)==proof['source_sha256']
    assert sha(Path(proof['assembly']))==proof['assembly_sha256']
    for folder in [PROJECT/'Assets/OriginalRuntime',ROOT/'scripts/lw_city_original_preview/original_runtime']:
        dest=folder/source.name;assert not dest.exists();shutil.copyfile(source,dest);assert sha(dest)==sha(source)
    types.append({**proof,'runtime_path':str(PROJECT/'Assets/OriginalRuntime'/source.name),'runtime_installed':True})
if args.nova_counter:
    source=BASE/'decompiled_retained/Nova_Runtime_Core_Scripts_NovaDistortionCounter.cs'
    provenance=read(source.with_suffix('.provenance.json'));assert not provenance['semantic_edits'] and sha(source)==provenance['source_sha256'] and sha(Path(provenance['assembly']))==provenance['assembly_sha256']
    folder=PROJECT/'Assets/OriginalNova';folder.mkdir(exist_ok=True);target=folder/source.name
    assert not target.exists();shutil.copyfile(source,target)
    asmdef=folder/'Nova.asmdef';assert not asmdef.exists();asmdef.write_text(json.dumps({'name':'Nova','autoReferenced':True}),encoding='utf-8')
    types.append({**provenance,'runtime_path':str(target),'runtime_installed':True,'binding_assembly_definition':str(asmdef),'binding_assembly_definition_sha256':sha(asmdef)})
shutil.copyfile(TL/'LwTimelinePlayer.cs',PROJECT/'Assets/OriginalPreview/LwTimelinePlayer.cs')
p=TL/'source_origins.json';proof=read(p);assert not any(r['revision']==args.revision for r in proof['upstream_revisions'])
row={'revision':args.revision,'at':datetime.now().astimezone().isoformat(),'source':str(old/'LwTimelinePlayer.cs'),'source_sha256':sha(old/'LwTimelinePlayer.cs'),'our_timeline_sha256':sha(TL/'LwTimelinePlayer.cs'),'only_adaptations':[args.changes],'original_types':types,'authority':'leader04:12 continue retained28 using exact original prefab/controller/class evidence','render_verified':False}
row['our_simple_host_sha256']=sha(PROJECT/'Assets/OriginalPreview/LwCityPlayer.cs')
row['our_pipeline_sha256']=sha(PROJECT/'Assets/OriginalPreview/LwNativePipelineAsset.cs')
if any(t['type'].rsplit('.',1)[-1]=='NovaDistortionCounter' for t in types):
    row['original_nova_pass_sources']=[{'source':str(p),'sha256':sha(p)} for p in [BASE/'decompiled_retained'/('Nova_Runtime_Core_Scripts_'+name+'.cs') for name in ['ScreenSpaceDistortion','DistortedUvBufferPass','ApplyDistortionPass']]]
    row['original_nova_shader_proof']='E:/CompetitorRender/LWFront_01a1f32a_20261119/原APKShader/原Shader宿主容器_R2.json'
proof['upstream_revisions'].append(row);proof.update(current_revision=args.revision,current_revision_render_verified=False,current_revision_verified_captures=[])
p.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(row,ensure_ascii=False))
