"""Publish a new unified staged manifest after visual review, preserving the rejected v6 record."""
import json,math,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
OLD=STAGE/'LastWar原DLC_首批10配置6外观';NEW=STAGE/'LastWar10010_原粒子边界重录'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
base=read(OLD/'manifest.json');retake=read(NEW/'manifest.json')
appearance=retake['appearances'][0];assert appearance['id']=='10010' and appearance['max_foreground_edge_pixels']==0 and appearance['max_exact_magenta_pixels']==0
assert appearance['cover']['duration_ms']==6000 and appearance['cover']['bytes']<=3*1024**2 and appearance['detail']['duration_ms']==10000
appearance.update(qualified=True,self_visual_review='通过',review_note='已看原尺寸中帧、首中末；主体与原生气泡/骷髅/蝙蝠完整，120原帧全边缘0；原45/0/0 FOV10，先原周期测边界后原生高分辨率固定机位录下一完整区间')
for record in retake['records']:
    record.update(qualified=True,self_visual_review='通过',gap='原URP全场景/后处理未重建；此件为原Shader/原生PS的中性预览宿主，待leader批次审查')
    (NEW/'逐款JSON'/(record['id']+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
retake.update(self_review='通过：1外观/1配置；120原帧全边缘0',self_qualified_appearances=1,self_qualified_configurations=1,blocked_appearances=0,ready_for_gallery=False)
(NEW/'manifest.json').write_text(json.dumps(retake,ensure_ascii=False,indent=2),encoding='utf-8')
base['records']=[retake['records'][0] if r['id']=='10010' else r for r in base['records']]
base['appearances']=[appearance if r['id']=='10010' else r for r in base['appearances']]
assert all(r['qualified'] for r in base['records']) and len(base['records'])==10 and len(base['appearances'])==6
base.update(source_jobs=['20261119-132618-aa92b8','20261119-134643-8a378d'],source_job='per appearance: v6 five roots, v7b pumpkin',self_review='6外观/10配置自检通过，待leader逐款审查',self_qualified_appearances=6,self_qualified_configurations=10,blocked_appearances=0,ready_for_gallery=False,
            superseded_manifest=str(OLD/'manifest.json'),revision_note='10010替换为原生粒子完整边界高分重录；v6失败件留历史、不接库；其他五外观媒体字节未变')
CONTACT=ROOT/'美术资产/审查接触表/20261119/A主城_01a1f32a'
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',17);small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',14)
grid=Image.new('RGB',(1600,760),'#f5f5f5');draw=ImageDraw.Draw(grid)
for i,r in enumerate(base['records']):
    folder=Path(r['cover']['path']).parent.parent;image=Image.open(folder/'原证据'/r['appearance_id']/'中帧.png').convert('RGB');image.thumbnail((300,300));x=(i%5)*320;y=(i//5)*380+60;grid.paste(image,(x+(320-image.width)//2,y))
    draw.text((x+8,(i//5)*380+6),r['id']+' '+r['name'],font=small,fill='#111111');draw.text((x+8,(i//5)*380+29),'原根 '+r['appearance_id']+('（同外观）' if r['same_appearance_as'] else ''),font=small,fill='#333333')
contact=CONTACT/'LW原DLC_首批10配置6外观_修订.png';assert not contact.exists();grid.save(contact)
temporal=Image.new('RGB',(1536,900),'#f5f5f5');draw=ImageDraw.Draw(temporal)
for n,a in enumerate(base['appearances']):
    root=Path(r'D:\gamelab_cache\_awm\20261119')/('lwcity_v7b_outputs' if a['id']=='10010' else 'lwcity_v6_outputs')/'out'/a['id']/'cycle/frames'
    files=sorted(root.glob('*.png'));assert files
    for j,index in enumerate([0,len(files)//2,len(files)-1]):
        image=Image.open(files[index]).convert('RGB').crop(a['crop_union_all_frames']);image.thumbnail((256,256));x=(n%2)*768+j*256;y=(n//2)*300+40;temporal.paste(image,(x+(256-image.width)//2,y))
    draw.text(((n%2)*768+8,(n//2)*300+6),a['id']+' '+a['name']+f" | {a['detail']['duration_ms']/1000:g}s | 首/中/末",font=font,fill='#111111')
tcontact=CONTACT/'LW原DLC_6外观_首中末_修订.png';assert not tcontact.exists();temporal.save(tcontact)
base.update(contact_sheet=str(contact),temporal_contact_sheet=str(tcontact))
path=STAGE/'manifest_LW原DLC首批10条_修订.json';assert not path.exists();path.write_text(json.dumps(base,ensure_ascii=False,indent=2),encoding='utf-8')
source=ROOT/'scripts/lw_city_original_preview';archive=NEW/'原证据/v7源码';archive.mkdir()
for name in ['LwCityPlayer.cs','LwCityBuild.cs','LwNativePipelineAsset.cs']:shutil.copyfile(source/name,archive/name)
print(json.dumps({'manifest':str(path),'appearances':6,'configurations':10,'max_cover_bytes':max(a['cover']['bytes'] for a in base['appearances']),'contact':str(contact),'temporal':str(tcontact),'ready_for_gallery':False},ensure_ascii=False))
