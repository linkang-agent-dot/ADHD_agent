"""Record compile-only corrections before a new owned runtime has any verified capture."""
import argparse,hashlib,json,shutil
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--types',nargs='*',type=Path,default=[]);ap.add_argument('--reason',required=True);args=ap.parse_args()
root=Path(__file__).resolve().parent.parent;tl=root/'scripts/lw_timeline_front_01a1f32a';project=Path('D:/CompetitorRender/LWCity_20261119');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
p=tl/'source_origins.json';value=read(p);row=next(r for r in value['upstream_revisions'] if r['revision']==value['current_revision'])
assert not value['current_revision_render_verified'] and not row['render_verified'] and not value['current_revision_verified_captures']
native=project/'Assets/OriginalPreview/LwTimelinePlayer.cs';assert sha(native)==row['our_timeline_sha256']
stamp=datetime.now().strftime('%Y%m%d-%H%M%S');archive=tl/'compile_attempts'/stamp;archive.mkdir(parents=True,exist_ok=False)
for source in [native,p,project/'outputs/android-process-result.json',project/'outputs/android-original-build.log']:shutil.copyfile(source,archive/source.name)
for source in args.types:
    proof=read(source.with_suffix('.provenance.json'));assert not proof['semantic_edits'] and sha(source)==proof['source_sha256'] and sha(Path(proof['assembly']))==proof['assembly_sha256']
    for folder in [project/'Assets/OriginalRuntime',root/'scripts/lw_city_original_preview/original_runtime']:
        target=folder/source.name;assert not target.exists();shutil.copyfile(source,target)
    row['original_types'].append({**proof,'runtime_path':str(project/'Assets/OriginalRuntime'/source.name),'runtime_installed':True})
shutil.copyfile(tl/'LwTimelinePlayer.cs',native);row['our_timeline_sha256']=sha(native)
row.setdefault('compile_corrections',[]).append({'at':datetime.now().astimezone().isoformat(),'reason':args.reason,'prior_attempt_archive':str(archive),'new_host_sha256':sha(native)})
p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'revision':value['current_revision'],'sha256':sha(native),'added_types':len(args.types)}))
