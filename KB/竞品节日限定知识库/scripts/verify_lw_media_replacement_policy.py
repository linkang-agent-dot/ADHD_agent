"""Isolated admission test: never apply the fixture or publish gallery files."""
import argparse,ast,copy,hashlib,json,sys
from pathlib import Path
from PIL import Image
from lw_approved_media_replacement import attach,POLICY_ID

S=Path(__file__).resolve().parent;A=S.parent/'美术资产'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--prior-evidence-dir',type=Path,required=True)
    ap.add_argument('--id',required=True);ap.add_argument('--evidence-dir',type=Path,required=True);args=ap.parse_args()
    e=args.evidence_dir;e.mkdir(exist_ok=True);(e/'inputs').mkdir(exist_ok=True)
    cache=Path('D:/gamelab_cache/skin_catalog_8games_20261117')
    protected=[cache/'demo/index.html',cache/'native_appearance_overlays.json',A/'网页接库_待接队列_20261119.json']
    before={str(p):sha(p) for p in protected}
    scope=read(args.prior_evidence_dir/'approved_scope.json')
    source=next(s for s in scope['sources'] if args.id in s['ids'])
    raw=read(source['path']);row=copy.deepcopy(next(r for r in raw['records'] if r['id']==args.id))
    prior=read(args.prior_evidence_dir/'inputs'/('prior_overlay_'+args.id+'.json'))
    # Only this derived fixture has missing paths; frozen manifests are never edited.
    row['old_original_frames']={'path':str(e/'does_not_exist_old.zip'),'sha256':'0'*64}
    row.pop('original_frames',None);row['native_input']=str(e/'does_not_exist_host');row.pop('native_receipt',None)
    row['old_cover']['path']=str(e/'does_not_exist_retired_cover.gif')
    policyfile=A/'LW媒体替换_旧帧清理口径_20261121.md'
    policy={'id':POLICY_ID,'authority':{'path':str(policyfile),'sha256':sha(policyfile)}}
    opened=[]
    def checked(info,gif=False):
        p=Path(info['path']);assert p.is_file(),str(p);assert sha(p)==info['sha256'],str(p);opened.append(str(p))
        v={'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
        if gif:
            with Image.open(p) as im:
                duration=0
                for n in range(im.n_frames):im.seek(n);duration+=im.info.get('duration',0)
                v.update(width=im.width,height=im.height,frames=im.n_frames,duration_ms=duration)
            assert v['frames']>1 and duration==info['duration_ms']
        return v
    cover=checked(row['cover'],True)
    out,action=attach(row,prior,source,scope,policy,e,prior['native_resource_key'],cover,checked)
    checks=[]
    def ok(name,condition):assert condition,name;checks.append({'case':name,'result':'PASS'})
    ok('missing_old_ZIP_host_and_new_PNG_do_not_block',action['source_proof']['old_original_frames']['status']=='旧原帧已按授权清理')
    ok('no_ZIP_APK_or_recovery_read',not any(Path(p).suffix.lower() in ['.zip','.apk'] or 'recovery' in p for p in opened))
    ok('no_old_frame_or_component_comparison_claim',not action['source_proof']['old_frame_archive_rehashed'] and not action['source_proof']['old_new_component_timing_comparison_performed'])
    ok('labels_configuration_root_preserved',all(out.get(k)==v for k,v in prior.items() if k not in ['preview_image','original_world_proof','additional_preview_media','approved_cover_excerpt']) and all(out['preview_image'].get(k)==prior['preview_image'].get(k) for k in ['label','quality_warning','binding','description']))
    ok('all_prior_media_SHA_and_IDs_retained',all(any(v['id']==old['id'] and v['sha256']==old['sha256'] for v in out['additional_preview_media']) for old in prior.get('additional_preview_media',[])))
    for name,mutate in [('wrong_old_cover_rejected',lambda r:r['old_cover'].update(sha256='1'*64)),('wrong_new_MP4_SHA_rejected',lambda r:r['mp4'].update(sha256='2'*64)),('wrong_root_rejected',lambda r:r.update(configured_root='wrong-root'))]:
        bad=copy.deepcopy(row);mutate(bad)
        try:attach(bad,prior,source,scope,policy,e,prior['native_resource_key'],cover,checked)
        except AssertionError:checks.append({'case':name,'result':'PASS'})
        else:raise AssertionError(name)
    scripts=['lw_approved_media_replacement.py','attach_lw_reviewed_media_batch.py','prepare_lw_lighting_combined_batch.py','verify_lw_reviewed_media_batch.py','finish_lw_lighting_combined_batch.py']
    for name in scripts:ast.parse((S/name).read_text(encoding='utf-8'))
    ok('production_page_overlay_queue_unchanged',all(sha(p)==digest for p,digest in before.items()))
    result={'result':'PASS','cases':checks,'derived_fixture_only':True,'production_overlay_apply':False,'publication':False,
        'checked_paths':sorted(set(opened)),'immutable_files':before,'source_manifest_sha256':sha(source['path']),
        'policy':policy,'script_SHA':{name:sha(S/name) for name in scripts}}
    (e/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'result':'PASS','cases':len(checks),'proof':str(e/'verification.json')},ensure_ascii=False))

if __name__=='__main__':main()
