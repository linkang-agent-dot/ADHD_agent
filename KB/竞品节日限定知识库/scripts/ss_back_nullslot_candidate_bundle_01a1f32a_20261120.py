"""Reviewable source-exception bundle, qualified0; no inheritance of LW approvals."""
import json,hashlib,subprocess
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageSequence,ImageDraw,ImageFont
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();O=E/'导出作业/20261120-051512-148782/out';data=read(O/'manifest.json');dest=D/'候选_原网格空槽2_1325';assert not dest.exists();dest.mkdir();scope={r['id']:r for r in read(D/'范围与进度.json')['records']};sourceproof=read(D/'SS两根原网格空材质槽_只读证据.json');records=[];sheet=Image.new('RGB',(1000,2*250),'#eeeeee');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
for i,r in enumerate(data['records']):
 assert r['source_exception_leader_pending'];sid=r['id'];source=scope[sid]
 for key in ['cover','detail','mp4','original_frames']:
  p=O/r[key]['path'];assert sha(p)==r[key]['sha256'];r[key]['path']=str(p)
 r.update(qualified=False,self_visual_review='source_exception_pending',ready_for_gallery=False,leader_verdict='pending_exact_SS_source_slot_exception',has_dynamic=source['has_dynamic'],source_path=source['original_source_path'],source_sha256=source['original_source_sha256'],dynamic_evidence=source['dynamic_evidence'],source_empty_slots=next(x for x in sourceproof['records'] if x['id']==sid),source_native_job='20261120-050753-ba6804',source_encode_job='20261120-051512-148782',qualification_gaps=['原网格空材质槽尚无本根SS明确批准；LW指定两根批准不继承'],new_qualification_count=0)
 if r.get('max_exact_magenta_pixels'):r['qualification_gaps'].append('原彩色表面孤立纯洋红像素最多7/帧，原帧与逐帧坐标留证，未涂改；候选待审')
 (dest/(sid+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');records.append(r);draw.text((5,i*250+4),sid+' '+r['name']+' | 原空槽待专项批准，qualified=false',font=font,fill='black')
 with Image.open(r['cover']['path']) as gif:frames=[f.convert('RGB') for f in ImageSequence.Iterator(gif)]
 for col,n in enumerate([0,len(frames)//3,2*len(frames)//3,len(frames)-1]):
  im=frames[n].copy();im.thumbnail((235,210));sheet.paste(im,(250*col+(250-im.width)//2,i*250+30))
sheet.save(dest/'候选实际GIF接触表.png');manifest={'at':datetime.now().astimezone().isoformat(),'records':records,'configuration_count':2,'qualified_count':0,'ready_for_gallery':False,'new_A_B_C':[0,0,0],'classification':'Source-empty-slot exception candidates only; not qualified SS media','contact_sheet':str(dest/'候选实际GIF接触表.png'),'source_slots_proof':str(D/'SS两根原网格空材质槽_只读证据.json'),'sparse_original_color_proof':str(D/'SS1292稀疏洋红原帧诊断_候选不放行.json')};(dest/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'manifest':str(dest/'manifest.json'),'sha256':sha(dest/'manifest.json'),'new_qualification_count':0},ensure_ascii=False))
