"""Record only the explicitly approved original-null-slot captures in their matching frozen runtime."""
import argparse,hashlib,json
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--directories',nargs='+',required=True);args=ap.parse_args();root=Path(__file__).resolve().parent.parent;stage=root/'美术资产/交付暂存/A主城_20261119';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=root/'scripts/lw_timeline_front_01a1f32a/source_origins.json';origins=read(p);version=next(v for v in origins['upstream_revisions'] if v['revision']==origins['current_revision'])
for name in args.directories:
    dest=stage/name;assert dest.resolve().is_relative_to(stage.resolve());m=read(dest/'manifest.json');assert m['ready_for_gallery'] and m['configuration_count']==1
    row=m['records'][0];assert row['source_unassigned_material_as_is_approved'];receipt=read(Path(row['leader_acceptance_receipt']));assert receipt['approved_id']==row['id'] and receipt['exact_source_null_exception']
    frozen=row['frozen_runtime'];assert sha(Path(frozen['path']))==frozen['sha256'];snapshot=read(Path(frozen['path']));files={Path(x['archive']).name:x for x in snapshot['files']}
    assert files['LwTimelinePlayer.cs']['sha256']==version['our_timeline_sha256'] and files['LwNativePipelineAsset.cs']['sha256']==version['our_pipeline_sha256']
    item={'id':row['id'],'job':m['source_job'],'revision':origins['current_revision'],'review':str(dest/'视觉核验.json'),'leader_receipt':row['leader_acceptance_receipt'],'archived_host_sha256':files['LwTimelinePlayer.cs']['sha256'],'exact_source_as_is_exception':True}
    captures=origins.setdefault('current_revision_verified_captures',[])
    if item not in captures:captures.append(item)
version['render_verified']=True;version.setdefault('verified_feature_flags',{})['exactOriginalNullSlotsAsIs']=True;origins['current_revision_render_verified']=True
p.write_text(json.dumps(origins,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'revision':origins['current_revision'],'source_as_is_verified_ids':[r['id'] for r in origins['current_revision_verified_captures'] if r.get('exact_source_as_is_exception')]},ensure_ascii=False))
