"""Apply authorized 19:48 cover policy and two static approvals; never render/publish."""
import hashlib,json,zipfile
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';STAGE=ART/'交付暂存/A主城_20261119'
AUTH='LEADER_DISPATCH 2026-11-19 19:48：封面6秒原速节选，标“节选，完整周期见详情”，不倍速，ready_for_gallery=true；Last War雪地2静图通过'
LABEL='节选，完整周期见详情';PROTECTED={'last_asylum-skin-'+i for i in ['1002','1005','1013','1017']}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
target=STAGE/'manifest_LA封面6秒版.json';d=json.loads(target.read_text(encoding='utf-8'));la=[r for r in d['records'] if r['game']=='Last Asylum'];assert len(la)==12
old_media={r['key']:r['media_sha256'] for r in la}
contact=ART/'审查接触表/20261119/A主城_01a1f32a/LA封面6秒_12条_已放行.png'
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',20);small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',16)
sheet=Image.new('RGB',(1440,1200),(23,33,46));draw=ImageDraw.Draw(sheet)
for i,r in enumerate(la):
    p=Path(r['media']);assert sha(p)==r['media_sha256'] and p.stat().st_size<=3*2**20
    duration=0;x=i%3*480;y=i//3*300
    with Image.open(p) as im:
        count=im.n_frames
        for k in range(count):im.seek(k);duration+=im.info['duration']
        assert duration==6000 and im.size==(480,478)
        for j,frame in enumerate([0,count//2]):
            im.seek(frame);piece=im.convert('RGB');piece.thumbnail((234,234),Image.Resampling.LANCZOS);sheet.paste(piece,(x+j*240,y+55))
    draw.text((x+6,y+2),r['id']+' '+r['name'],font=font,fill='white');draw.text((x+6,y+27),f"6.00s / {p.stat().st_size/2**20:.2f}MiB / 原速节选已放行",font=small,fill=(190,209,220));draw.rectangle((x,y,x+479,y+299),outline=(73,91,110))
    assert r['cover_excerpt']['original_speed_preserved']
    r.update(ready_for_gallery=True,cover_acceptance='leader19:48通过：6秒原速节选，完整周期见详情',
        media_type='原客户端真机6秒封面节选',cover_badge=LABEL,cover_caption=LABEL,contact_sheet=str(contact))
    r['display_label']=('真机参考，资源 GIF 为主 · '+LABEL) if r['key'] in PROTECTED else LABEL
    r['cover_excerpt'].update(label=LABEL,policy_approved=True,policy_authority=AUTH,speed_multiplier=1.0)
    r['quality'].update(executor_approved=True,leader_approved=True,leader_verdict='通过（6秒原速节选展示）',leader_authority=AUTH,
        cover_excerpt_policy_pending=False,full_original_cycle_approved=False,gaps=[],
        criteria='按19:48口径：6秒原速节选、每款<=3MiB、明确标注节选并保留长版详情；不作完整原周期证明')
    r['quality']['short_cover_visual_review']['approval_contact_sheet']=str(contact)
    if r['key'] in PROTECTED:assert r['gallery_slot']=='detail_reference_only' and not r['replace_existing_cover'] and r['cover_update_policy']=='keep_existing_resource_gif'
    full=Path(r['original_lossless_crop_gif']['path']);assert sha(full)==r['original_lossless_crop_gif']['sha256'] and Path(r['original_source']['path']).is_file()
sheet.save(contact)
d.update(at=datetime.now().astimezone().isoformat(),authority=AUTH,ready_for_gallery=True,complete_original_cycle_policy_pending=False,
    status='leader19:48已放行：12条6秒原速节选，完整周期见详情；四既有资源GIF优先级不变',contact_sheet=str(contact),contact_sheet_sha256=sha(contact),
    cover_label=LABEL,review_note='按此新清单接库；50MB无损长版/整屏GIF/MP4保留详情。节选通过不等于完整原周期通过。')
d['counts'].update(cover_leader_approved=12,cover_approval_pending=0)
target.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
per=STAGE/'逐款JSON_LA封面6秒版'
for r in d['records']:(per/(r['key']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
snow_path=STAGE/'LastWar雪地主城_原静图/manifest.json';snow=json.loads(snow_path.read_text(encoding='utf-8'));assert len(snow['records'])==2
for r in snow['records']:
    assert sha(r['image'])==r['image_sha256']
    r.update(leader_approved=True,leader_authority=AUTH,leader_verdict='通过',ready_for_gallery=True,qualified=True,
        review_status='leader19:48验收通过',gap='',scope_limitations=['不冒称原客户端实拍或原Shader完整运行光照等价'])
    (snow_path.parent/(r['id']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
snow.update(ready_for_gallery=True,leader_approved=True,leader_authority=AUTH);snow_path.write_text(json.dumps(snow,ensure_ascii=False,indent=2),encoding='utf-8')
archive=STAGE/'LA封面6秒_已放行_12条11外观.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for r in la:z.write(r['media'],'GIF/'+Path(r['media']).name);z.write(per/(r['key']+'.json'),'JSON/'+r['key']+'.json')
    z.write(target,target.name);z.write(contact,'LA封面6秒_12条_已放行.png')
with zipfile.ZipFile(archive) as z:assert z.testzip() is None and sum(n.startswith('GIF/') for n in z.namelist())==12
assert all(sha(r['media'])==old_media[r['key']] for r in la)
result={'at':d['at'],'authority':AUTH,'manifest':str(target),'manifest_sha256':sha(target),'ready_for_gallery':True,
    'la_approved':12,'la_max_bytes':max(Path(r['media']).stat().st_size for r in la),'duration_ms_each':6000,'label':LABEL,
    'unchanged_media_sha_count':12,'speed_multiplier':1.0,'protected_resource_keys':sorted(PROTECTED),
    'snow_static_approved':2,'total_static_leader_approved_separate_manifests':63,'counts_unchanged':{'dynamic':434,'static':64,'unresolved':429},
    'archive':str(archive),'archive_bytes':archive.stat().st_size,'archive_sha256':sha(archive),'contact_sheet':str(contact),
    'LW_GIF_render_started':False,'shared_gallery_modified':False,'note':'只补验收元数据与新放行ZIP；第4轮判定总账及历史交付核验按当时状态保留，当前验收以本回执为准'}
(STAGE/'leader验收_1948.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
