"""Audit an older cropped delivery against its later approved published excerpt."""
import argparse,base64,hashlib,io,json,zipfile
from datetime import datetime
from pathlib import Path
from core_appearance_scope import verified_motion
from verify_approved_delta4_gallery import script_blocks
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser(__doc__);ap.add_argument('--crop-manifest',type=Path,required=True);ap.add_argument('--current-manifest',type=Path,required=True);ap.add_argument('--crop-archive',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def hash_stream(stream):
    h=hashlib.sha256()
    for b in iter(lambda:stream.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def sha(p):
    with Path(p).open('rb') as f:return hash_stream(f)
def decoded_timeline(source):
    # Lossless recompression may merge equal adjacent frames or change names.
    # Compare fully composited RGBA + duration, never encoded GIF bytes alone.
    timeline=[]
    with Image.open(source) as im:
        for i in range(im.n_frames):
            im.seek(i);duration=int(im.info['duration']);assert duration>0
            digest=hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()
            if timeline and timeline[-1][0]==digest:timeline[-1][1]+=duration
            else:timeline.append([digest,duration])
    return timeline
old=[r for r in load(a.crop_manifest)['records'] if r['game']=='Last Asylum'];current_data=load(a.current_manifest);new={r['key']:r for r in current_data['records'] if r['game']=='Last Asylum'}
assert len(old)==len(new)==12 and current_data['ready_for_gallery']
approval=load(a.current_manifest.parent/'leader验收_1948.json');assert approval['ready_for_gallery'] and sha(a.current_manifest)==approval['manifest_sha256']
index={r['key']:r for r in load(ART/'八款游戏皮肤索引.json')['records']}
page=CACHE/'demo/index.html';payload=json.loads(next(raw for ident,raw in script_blocks(page,{'resource-data'})));web={r['id']:r for r in payload['records']}
publication=load(ART/'已批增量4_线上交付_20261119.json');page_sha=sha(page);assert publication['published'] and page_sha==publication['page_sha256']
protected={'last_asylum-skin-'+i for i in ['1002','1005','1013','1017']};rows=[];refs=set();archive_names=[]
with zipfile.ZipFile(a.crop_archive) as archive:
    members={}
    for name in archive.namelist():
        if name.lower().endswith('.gif'):members.setdefault(Path(name).name,[]).append(name)
    for source in old:
        key=source['key'];n=new[key];r=index[key];front=web[key];expected=source['media_sha256']
        assert source['name']==n['name']==r['name']==front['name']
        assert sha(source['media'])==expected==n['original_lossless_crop_gif']['sha256']
        assert Path(n['original_lossless_crop_gif']['path']).resolve()==Path(source['media']).resolve()
        assert source['crop']['box_ltrb']==[0,112,480,590] and source['crop']['source_pixels_exact']
        archived= json.loads(archive.read('逐款JSON/'+key+'.json'))
        assert archived['key']==key and archived['name']==source['name']
        choices=members[Path(archived['media']).name];assert len(choices)==1
        original_bytes=archive.read(choices[0]);assert hashlib.sha256(original_bytes).hexdigest()==archived['media_sha256']
        assert decoded_timeline(io.BytesIO(original_bytes))==decoded_timeline(source['media'])
        archive_names.append(choices[0])
        extra=next(x for x in front['additional_preview_media'] if x['id']=='la-client-excerpt-6s-'+source['id'])
        assert sha(n['media'])==n['media_sha256']==extra['sha256']==extra['ref']
        assert n['duration_seconds']==6 and n['cover_excerpt']['original_speed_preserved'] and n['cover_excerpt']['speed_multiplier']==1
        refs.add(extra['ref'])
        if key in protected:
            assert source['gallery_slot']=='detail_reference_only' and source['replace_existing_cover'] is False
            assert verified_motion(r) and not front.get('approved_cover_excerpt')
            assert sha(source['existing_primary_resource_gif']['path'])==sha(r['preview_image']['path'])==front['image']['ref']
        else:
            assert front['image']['ref']==n['media_sha256'] and front['approved_cover_excerpt']['approved']
            assert front['approved_cover_excerpt']['complete_original_cycle_approved'] is False and not verified_motion(r)
        client=front['original_client_preview'];video_sha=source['original_source']['sha256']
        assert sha(source['original_source']['path'])==client['video_sha256']==video_sha
        assert hashlib.sha256(base64.b64decode(client['data_uri'].split(',',1)[1],validate=True)).hexdigest()==video_sha
        assert any(x['sha256']==source['original_fullscreen_gif']['sha256'] for x in extra['source_evidence']['archived_full_gifs'])
        rows.append({'key':key,'name':r['name'],'old_cropped_gif_sha256':expected,'crop_archive_member':choices[0],'archive_original_gif_sha256':archived['media_sha256'],'archive_to_lossless_crop_RGBA_and_timeline_exact':True,'current_6s_excerpt_sha256':n['media_sha256'],'cover':'原资源GIF，真机仅详情' if key in protected else '19:48已批6秒原速裁切封面','original_fullscreen_MP4_sha256':video_sha,'original_fullscreen_in_details':True})
tags={payload['image_pool'][ref]['embedded_id']:ref for ref in refs};seen=set()
for ident,raw in script_blocks(page,set(tags)):
    uri=json.loads(raw)['data_uri'];assert hashlib.sha256(base64.b64decode(uri.split(',',1)[1],validate=True)).hexdigest()==tags[ident];seen.add(ident)
assert seen==set(tags)
for path in publication['proofs']:
    p=load(path);assert p['result']=='PASS' and all(v['tested_targets'][str(page)]==page_sha for v in p['views'])
assert load(publication['finish_check'])['passed'] and load(publication['complete_output'])['passed']
ledger=load(publication['gui_evidence']);assert all(sha(p)==value for p,value in ledger['targets'].items())
result={'at':datetime.now().astimezone().isoformat(),'result':'PASS','operation':'already_published_later_approved_excerpt_no_mutation','counts':{'LA_crops':12,'excerpt_covers':8,'protected_original_resource_covers':4,'fullscreen_original_MP4_in_details':12,'archive_GIFs_verified':len(archive_names),'new_attachments':0},'crop_manifest':str(a.crop_manifest),'crop_manifest_sha256':sha(a.crop_manifest),'crop_archive':str(a.crop_archive),'current_manifest':str(a.current_manifest),'current_approval':str(a.current_manifest.parent/'leader验收_1948.json'),'page_sha256':page_sha,'existing_local_online_GUI_proof':str(ART/'已批增量4_线上交付_20261119.json'),'rows':rows,'web_or_media_modified':False,'earlier_long_crop_cover_not_reinstated':True}
a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','receipt':str(a.out),'counts':result['counts'],'web_or_media_modified':False},ensure_ascii=False))
