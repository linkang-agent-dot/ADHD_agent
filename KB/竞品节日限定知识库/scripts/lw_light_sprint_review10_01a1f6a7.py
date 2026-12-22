"""Freeze exact10 media replacement review candidates; explicit visual review marker only after viewing sheets."""
import argparse,hashlib,json,math,shutil,sys,os
from datetime import datetime
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;C=R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7';E=Path(os.environ.get('LW_LIGHT_BATCH_ROOT','E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第一10'));LABEL=os.environ.get('LW_LIGHT_BATCH_LABEL','第一10');D=C/('报审_修复'+LABEL);CONTACT=R/'美术资产/审查接触表/20261120';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();ap=argparse.ArgumentParser();ap.add_argument('--reviewed',action='store_true');a=ap.parse_args();now=datetime.now().astimezone().isoformat()
D=Path(os.environ.get('LW_LIGHT_REVIEW_ROOT',str(D)));CONTACT=Path(os.environ.get('LW_LIGHT_CONTACT_ROOT',str(CONTACT)));CONTACT.mkdir(parents=True,exist_ok=True)
if a.reviewed:
 m=read(D/'manifest.json');assert 1<=len(m['records'])==len(m['ids'])<=10
 review={'at':now,'ids':m['ids'],'source_manifest_sha256':sha(D/'manifest.json'),'self_visual_review':'passed','review_scope':'Viewed original same-frame old/new and actual decoded GIF four-timepoint sheets for every batch ID; body complete, no visible overexposure/tint or error magenta. Source small subjects retained. Not leader batch approval.','leader_verdict':'pending'};(D/'逐款视觉复核.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')
 s=read(C/'冲刺_1356/状态.json');events=s['LW_bulk_review_events'];seen={x['id'] for x in events}
 for sid in m['ids']:
  if sid not in seen:events.append({'id':sid,'at':now,'manifest':str(D/'manifest.json')})
 s.update(checkpoint_at=now,current_phase='LW V28 '+LABEL+' rendered+encoded+self visually reviewed, batch leader verdict pending; no official replacements');(C/'冲刺_1356/状态.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'reviewed':m['ids'],'formal_replacements':0}));raise SystemExit()
assert not D.exists();D.mkdir();stage=read(E/'sample_stage.json');reg=read(E/'encode_jobs.json');native=read(E/'jobs.json')['jobs'];records=[]
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
for sid in stage['ids']:
 j=reg[sid];assert j['verified'] and native[sid]['released'] and native[sid]['native_captured'] and native[sid]['matches'];m=read(Path(j['result'])/'local_manifest.json');assert m['cover']['duration_ms']==6000 and m['cover']['bytes']<=3*2**20 and not m['source_shader_material_texture_changes']
 assert m['max_foreground_edge_pixels']==m['max_error_magenta_pixels']==0 and m['same_frame_timing_pairs']==m['frames'];m.update(encode_job=j['job'],native_input=native[sid]['input'],native_receipt=native[sid]['receipt'],preserve_existing_labels_and_configuration=True,leader_verdict='pending',ready_for_gallery=False)
 if sid=='16019':m['warnings']=['主体偏小，原机位未改；原速完整主体保留，按冲刺标签交审']
 records.append(m)
parts=range(1,math.ceil(len(records)/5)+1)
for part in range(len(parts)):
 subset=records[part*5:part*5+5];sheet=Image.new('RGB',(1536,max(1,len(subset))*810),'#25282e');d=ImageDraw.Draw(sheet);gifs=Image.new('RGB',(1280,max(1,len(subset))*340),'#25282e')
 for j,m in enumerate(subset):
  source=Image.open(m['comparison']['path']).convert('RGB');layout=m.get('comparison_layout',{'width_per_side':768,'height_per_side':768,'top':50,'row_stride':808});w=layout['width_per_side'];h=layout['height_per_side'];y=layout['top']+layout['row_stride'];pair=source.crop((0,y,2*w,y+h));pair.thumbnail((1536,768));sheet.paste(pair,((1536-pair.width)//2,j*810+40+(768-pair.height)//2));d.text((12,j*810+8),m['id']+' '+m['name']+' 旧 / V28 同机位同帧',font=font,fill='white');gifs.paste(Image.open(m['cover_decoded']['path']).convert('RGB'),(0,j*340))
 # These are review thumbnails only. Every native-size three-timepoint pair stays in the per-ID comparison path.
 sheet.thumbnail((1200,3200));p=CONTACT/('LW角色发黑_'+LABEL+'_旧新对照_'+str(part+1)+'_01a1f6a7.png');sheet.save(p);shutil.copyfile(p,D/('旧新对照_'+str(part+1)+'.png'));q=CONTACT/('LW角色发黑_'+LABEL+'_封面解码_'+str(part+1)+'_01a1f6a7.png');gifs.save(q);shutil.copyfile(q,D/('封面解码_'+str(part+1)+'.png'))
manifest={'at':now,'ids':stage['ids'],'records':records,'count':len(records),'native_frame_pairs':sum(r['frames'] for r in records),'method_approval':'Latest received14:04 leader approved V28 three-sample lighting fix','batch_leader_verdict':'pending','self_visual_review':'see separate 逐款视觉复核.json after actual viewing','ready_for_gallery':False,'official_replacement_count':0,'new_A_B_C':[0,0,0],'website_modified':False,'old_media_modified':False,'source_shader_material_texture_changes':False,'contacts':[str(D/('旧新对照_'+str(i)+'.png')) for i in parts],'decoded_cover_contacts':[str(D/('封面解码_'+str(i)+'.png')) for i in parts],'preserve_original_IDs_and_labels':True};(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
mapping={'source_manifest':str(D/'manifest.json'),'source_manifest_sha256':sha(D/'manifest.json'),'leader_batch_approval_required':True,'only_replace_media_after_approval':True,'no_new_IDs':True,'keep_all_existing_metadata_and_labels':True,'retain_old_media_as_history_without_deleting':True,'records':[{k:r[k] for k in ['id','key','name','cover','detail','mp4','old_cover','old_original_frames']} for r in records]}
for target,r in zip(mapping['records'],records):
 if r['original_frames'].get('local') is False:target['PNG_ZIP_pending_local']=True;target['do_not_publish_AWM_path']=True
 else:target['original_frames']=r['original_frames']
(D/'夜班媒体替换候选.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
remote_ids=[r['id'] for r in records if r['original_frames'].get('local') is False]
(D/'README.md').write_text('# LW V28'+LABEL+'：待leader批量批准后仅替换媒体\n\n精确ID：'+', '.join(stage['ids'])+'。\n\n原资源/原Shader/材质/贴图不改；保旧机位、原周期与全部'+str(manifest['native_frame_pairs'])+'帧同帧时序。源APK沿已批V28三款。6秒封面全部≤3MiB，全GIF/MP4已落E，原版保留；原小主体/其他标签保留，不冒称新取景。\n\nPNG ZIP本地待补：'+(', '.join(remote_ids) if remote_ids else '无，全部本地')+'。AWM路径不可发布网页。\n\n旧新接触表分[前5](旧新对照_1.png)与[后5](旧新对照_2.png)，实际GIF四时点解码见同目录。逐ID原分辨率三时点并排、光照/时钟/源证据和媒体SHA均取manifest.json。\n\n此为新版本待审，不凭ID继承旧媒体批准。leader批后夜班按夜班媒体替换候选.json替换GIF/MP4及已本地归档的PNG，保ID/原其他标签/配置，不向网页写AWM路径。旧媒体转历史但不删，本窗未写网页。\n',encoding='utf-8')
doc=(D/'README.md').read_text(encoding='utf-8')
if len(records)<=5:doc=doc.replace('旧新接触表分[前5](旧新对照_1.png)与[后5](旧新对照_2.png)','本批'+str(len(records))+'款见[旧新接触表](旧新对照_1.png)')
if any(r['source_apk_sha256']!='97ef21d289cdeabc39241d9a0ae892f0cfb5f3bebadb4ec8c1f85102ce4c7b3e' for r in records):doc=doc.replace('源APK沿已批V28三款。','本款用新全原组件宿主，光照管线与已批V28同源；新APK SHA在manifest，逐款新媒体仍待leader批准。')
(D/'README.md').write_text(doc,encoding='utf-8')
print(json.dumps({'ids':stage['ids'],'pairs':manifest['native_frame_pairs'],'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json'),'max_cover_bytes':max(r['cover']['bytes'] for r in records)},ensure_ascii=False))
