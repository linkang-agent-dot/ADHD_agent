"""Freeze a reviewable screening list and three samples; no gallery replacement or new-count increment."""
import hashlib,json,math,shutil
from pathlib import Path
from datetime import datetime
import sys
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();scope=read(E/'approved_scope.json');sample=read(E/'三款对照/manifest.json');sd={r['id']:r for r in sample['records']};font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18);fontbig=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
out=A/'LW角色发黑_01a1f6a7';out.mkdir(exist_ok=True);rows=[];candidates=[];role=0
for r in scope['records']:
    p=E/'attached_shader_audits_v2'/(r['id']+'.json');audit=read(p);assert audit['complete'];character=bool(audit['body_character_shaders']);role+=character;candidate=character and (r['dark_screen_candidate'] or r['id']=='16166')
    row={'id':r['id'],'name':r['name'],'approved_manifest':r['manifest'],'old_cover':r['approved_record']['cover'],'old_root':r['approved_record'].get('configured_root'),'attached_character_shaders':audit['body_character_shaders'],'attached_shader_audit':str(p),'attached_shader_audit_sha256':sha(p),'original_dark_metrics':r['metrics'],'machine_low_light_screen':r['dark_screen_candidate'],'known_black_wolf_override_for_effect_diluted_metric':r['id']=='16166','repair_candidate':candidate,'visual_screen':'3 decoded candidate sheets inspected; this is a risk screen, not proof every dark original palette is wrong' if r['dark_screen_candidate'] else 'not selected by global brightness screen','state':'sample_color_self_reviewed_leader_pending' if r['id'] in sd else 'candidate_not_rerendered' if candidate else 'outside_current_dark_candidate_set','ready_for_gallery':False,'new_A_B_C':[0,0,0]}
    if r['id'] in sd:
        row['sample_manifest']=str(E/'三款对照'/r['id']/'manifest.json');row['sample_visual_review']={'16166':'灰黑毛色和面部细节恢复，未见过曝；灰狼本身仍保原深灰。','16216':'普通态黑色熊身恢复棕色，火焰态、红眼及金属面罩保留；按圆耳熊形和火焰态作描述匹配，尚未声称用户确认精确ID。','16054':'近黑犬身恢复棕褐，水池蓝砖和黄色泳圈恢复；未见泛白或后期补色。'}[r['id']]
    rows.append(row)
    if candidate:candidates.append(r['id'])
assert len(rows)==314 and len(set(candidates))==len(candidates)
result={'at':datetime.now().astimezone().isoformat(),'goal':'Repair original character-body black rendering without recoloring source assets, preserving ID and approved history.','status':'phase1_screen_and_phase2_three_native_samples_submitted_for_color_review','approved_IDs_audited':314,'front_approved_IDs':122,'body_character_shader_IDs':role,'original_brightness_candidates':scope['machine_dark_count'],'non_character_low_light_excluded':['16157'],'repair_candidate_count':len(candidates),'repair_candidate_ids':candidates,'screen_limits':'97 IDs meet the central-foreground brightness/saturation screen AND use attached body character Shaders. Add explicitly reported black wolf16166 because stone base/effects dilute the metric. 98 candidates require per-root before/after review; do not call all98 proven wrong-color or batch-approved. Known-good10022 V28 kept as control, not new repair.','sample_ids':sample['ids'],'samples_manifest':str(E/'三款对照/manifest.json'),'samples_manifest_sha256':sha(E/'三款对照/manifest.json'),'bulk_started':False,'old_media_modified':False,'website_modified':False,'new_A_B_C':[0,0,0],'records':rows}
p=A/'LW角色发黑_修复清单_20261120.json'
history=out/'机器初筛_尚未合并附着材质.json'
if p.exists() and not history.exists():shutil.copyfile(p,history)
p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
sheet=Image.new('RGB',(1800,3*360+60),(32,35,41));draw=ImageDraw.Draw(sheet);draw.text((12,12),'旧／新封面实际 GIF 解码（原速；并非曝光或贴图补色）',font=fontbig,fill='white')
for n,r in enumerate(sample['records']):
    for j,seconds in enumerate([0,2,4]):
        for k,key in enumerate(['old_cover','new_cover']):
            with Image.open(r[key]['path']) as im:
                elapsed=0;chosen=None
                for i in range(im.n_frames):
                    im.seek(i);chosen=im.convert('RGB')
                    if elapsed>=seconds*1000:break
                    elapsed+=im.info.get('duration',0)
                chosen.thumbnail((290,300));x=(j*2+k)*300;y=60+n*360;sheet.paste(chosen,(x+(300-chosen.width)//2,y));draw.text((x+5,y+304),r['id']+(' 旧 ' if k==0 else ' 新 ')+str(seconds)+'s',font=font,fill='white')
contact=out/'三款旧新GIF解码接触表.png';sheet.save(contact)
for r in sample['records']:
    shutil.copyfile(r['comparison']['path'],out/(r['id']+'_旧新并排.png'))
sample_review={'at':datetime.now().astimezone().isoformat(),'ids':sample['ids'],'native_self_review':'passed for color restoration without visible overexposure; native/decoded-cover images inspected','leader_verdict':'pending','ready_for_gallery':False,'qualified_replacement_count':0,'new_A_B_C':[0,0,0],'source_frozen_sample_manifest':str(E/'三款对照/manifest.json'),'source_frozen_sample_manifest_sha256':sha(E/'三款对照/manifest.json'),'decoded_GIF_contact':str(contact),'decoded_GIF_contact_sha256':sha(contact),'comparisons':{r['id']:{'path':str(out/(r['id']+'_旧新并排.png')),'sha256':sha(out/(r['id']+'_旧新并排.png'))} for r in sample['records']},'records':sample['records'],'bulk_requires_explicit_color_verdict_per_user_dispatch':True,'old_media_retired_or_changed':False,'all_own_device_jobs_released':all(r['released'] for r in read(E/'jobs.json')['jobs'].values())}
(out/'报审_三款对照.json').write_text(json.dumps(sample_review,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'audited':314,'character_body':role,'repair_candidates':len(candidates),'sample_ids':sample['ids'],'review':str(out/'报审_三款对照.json'),'contact':str(contact)},ensure_ascii=False))
