"""Read-only media/state audit for a delayed delivery dispatch; no reattachment."""
import argparse,base64,hashlib,json
from datetime import datetime
from pathlib import Path
from core_appearance_scope import compliant
from verify_approved_delta4_gallery import script_blocks
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';STAGE=ART/'交付暂存/LastZ_20261119';CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
parser=argparse.ArgumentParser(__doc__);parser.add_argument('--include-s4',action='store_true');parser.add_argument('--trail-details',action='store_true');args=parser.parse_args()
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
approval=load(STAGE/'leader验收_1757.json');delivery=load(STAGE/'交付清单.json')['records'];assert approval['library_accepted'] and len(delivery)==15
index={r['key']:r for r in load(ART/'八款游戏皮肤索引.json')['records']}
page=CACHE/'demo/index.html';payload=json.loads(next(value for ident,value in script_blocks(page,{'resource-data'})));web={r['id']:r for r in payload['records']}
report=load(ART/'已批增量4_线上交付_20261119.json');page_sha=sha(page);assert report['published'] and report['page_sha256']==page_sha
complete=set(approval['full_source_components_complete_ids']);body=set(approval['body_pass_tire_mark_gap_ids']);particle=approval['particle_gap']['id'];assert len(complete)==3 and len(body)==11 and particle=='50016'
checks=[];refs={};frames=0
for source in delivery:
    ident=source['id'];key=source['key'];row=index[key];front=web[key];image=row['preview_image'];review=row['march_motion_review'];expected=approval['accepted_gif_sha256'][ident]
    assert source['type_gain']=='1' and source['source_row']['type_gain']=='1'
    assert row['default_acquisition'] is True and front['default_acquisition'] is True and not compliant(row)
    assert row['resource_keys']['model_world']==source['model']==front['resource_key']
    assert sha(source['gif'])==sha(image['path'])==expected==front['image']['ref']
    assert image['frames']==source['gif_frames'];frames+=image['frames'];refs[front['image']['ref']]=key
    assert review['complete_visible_appearance']==(ident in complete)
    if ident in body:assert review['initial_enabled_trails_unrestored']>0 and '尾迹' in image['description']
    if ident==particle:assert review['active_visible_particle_branches_unrestored']==41 and '41' in image['description']
    checks.append({'key':key,'name':row['name'],'model':source['model'],'type_gain':'1','default_acquisition':True,'counts_as_nondefault_B':False,'status':'完整（已知初始可见表现）' if ident in complete else '主体通过／轮胎地痕待补' if ident in body else '主体通过／原粒子41个待补','gif_sha256':expected,'frames':image['frames'],'later_detail_media_preserved':len(front.get('additional_preview_media',[]))})
assert frames==1248
s4_frames=0
if args.include_s4:
    s4_approval=load(STAGE/'S4恐龙3款/leader验收_1803.json');s4=load(STAGE/'S4恐龙3款/交付清单.json')['records']
    assert s4_approval['library_accepted'] and s4_approval['current_sale']=='未证' and len(s4)==3
    for source in s4:
        ident=source['id'];key=source['key'];row=index[key];front=web[key];image=row['preview_image'];expected=s4_approval['gif_sha256'][ident]
        assert source['type_gain']=='10' and source['source_row']['type_gain']=='10'
        assert row['default_acquisition'] is False and front['default_acquisition'] is False and compliant(row)
        assert row['resource_keys']['model_world']==source['model']==front['resource_key']
        assert sha(source['gif'])==sha(image['path'])==expected==front['image']['ref']
        assert image['frames']==source['gif_frames'];s4_frames+=image['frames'];refs[front['image']['ref']]=key
        assert '在售未证' in front['image']['description'] and '在售未证' in front['acquisition_classification']
        assert row['march_motion_review']['complete_visible_appearance'] is True
        checks.append({'key':key,'name':row['name'],'model':source['model'],'type_gain':'10','default_acquisition':False,'counts_as_nondefault_B':True,'status':'非默认B／S4原run通过／在售未证','gif_sha256':expected,'frames':image['frames'],'later_detail_media_preserved':0})
    assert s4_frames==84
    p=next(r for r in payload['core_progress'] if r['game']=='Last Z' and r['category']=='march_skin')
    assert p['resource_gif_configurations']==3 and p['default_source_configurations']==15
trail_checks=[];cover_size_gaps=[]
if args.trail_details:
    mapping=load(STAGE/'网页接库映射_1843.json');assert len(mapping['records'])==11 and len(mapping['all_15_cover_records'])==15
    for source in mapping['all_15_cover_records']:
        key='lastz-skin-'+source['id'];front=web[key];assert sha(source['cover_gif'])==source['sha256']==front['image']['ref']
        size=Path(source['cover_gif']).stat().st_size
        if size>3*2**20:cover_size_gaps.append({'key':key,'name':index[key]['name'],'path':source['cover_gif'],'bytes':size,'MiB':round(size/2**20,3),'status':'原封面绑定保持；超新增3MiB门槛，待制作窗轻量版'})
    for source in mapping['records']:
        key='lastz-skin-'+source['id'];front=web[key];path=Path(source['detail_gif']);expected=source['gif_sha256']
        extra=next(x for x in front['additional_preview_media'] if x['id']=='lz-trail-straight-approx-1843-'+source['id'])
        assert sha(path)==expected==extra['sha256']==extra['ref']
        assert path.stat().st_size==source['gif_bytes'] and path.stat().st_size<=3*2**20
        with Image.open(path) as im:
            assert im.format=='GIF' and im.size==(384,384)
            duration=0
            for frame in range(im.n_frames):im.seek(frame);duration+=im.info['duration']
        assert 0<duration<=6000 and abs(duration/1000-source['duration_seconds'])<.011
        assert extra['label']==source['label'] and '基准直线近似' in extra['label'] and '非真机路径' in extra['label']
        assert extra['cover_excerpt']['usage']=='detail_only' and extra['cover_excerpt']['native_runtime_equivalent'] is False
        assert front['image']['ref']==source['cover_gif_sha256'] and front['image']['ref']!=expected
        refs[expected]=key
        trail_checks.append({'key':key,'label':extra['label'],'bytes':path.stat().st_size,'duration_ms':duration,'sha256':expected,'usage':'detail_only','source_kind':extra['source_kind']})
tags={payload['image_pool'][ref]['embedded_id']:ref for ref in refs};seen=set()
for ident,raw in script_blocks(page,set(tags)):
    uri=json.loads(raw)['data_uri'];assert hashlib.sha256(base64.b64decode(uri.split(',',1)[1],validate=True)).hexdigest()==tags[ident];seen.add(ident)
assert seen==set(tags)
for path in report['proofs']:
    proof=load(path);assert proof['result']=='PASS' and all(v['tested_targets'][str(page)]==page_sha for v in proof['views'])
assert load(report['finish_check'])['passed'] and load(report['complete_output'])['passed']
ledger=load(report['gui_evidence']);assert all(sha(p)==digest for p,digest in ledger['targets'].items())
assert sum(x['later_detail_media_preserved'] for x in checks)==11
result={'at':datetime.now().astimezone().isoformat(),'result':'PASS','operation':'already_published_no_mutation','counts':{'default_march':15,'frames':frames,'complete_default':3,'body_tire_gap':11,'particle_gap_41':1,'nondefault_B_added':0,'later_detail_approximations_preserved':11},'page_sha256':page_sha,'url':report['url'],'existing_local_online_GUI_proof':str(ART/'已批增量4_线上交付_20261119.json'),'proofs':report['proofs'],'gui_evidence':report['gui_evidence'],'rows':checks,'source_media_or_web_modified':False}
if args.include_s4:result['counts'].update(S4_nondefault_B_existing=3,S4_frames=s4_frames,total_march=18,total_frames=frames+s4_frames)
if args.trail_details:
    result.update(trail_details=trail_checks,original_cover_size_gaps=cover_size_gaps,cover_size_rule_result='GAPS_FOUND' if cover_size_gaps else 'PASS',cover_binding_policy='按19:02映射保持原15封面；本次不擅自重编码或回退',all_new_detail_limits_pass=True)
    result['counts'].update(detail_GIFs_verified=11,detail_total_bytes=sum(x['bytes'] for x in trail_checks),detail_total_MiB=round(sum(x['bytes'] for x in trail_checks)/2**20,3),detail_max_MiB=round(max(x['bytes'] for x in trail_checks)/2**20,3),detail_max_ms=max(x['duration_ms'] for x in trail_checks),original_covers_above_3MiB=len(cover_size_gaps))
out=ART/('LastZ地痕11_1902派单_已上线核对_20261119.json' if args.trail_details else 'LastZ18含S4_迟到派单_已上线核对_20261119.json' if args.include_s4 else 'LastZ15_迟到派单_已上线核对_20261119.json');out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','receipt':str(out),'counts':result['counts'],'operation':result['operation']},ensure_ascii=False))
