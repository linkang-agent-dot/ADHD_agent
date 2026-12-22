"""Inspect existing rejected versions and later captures before any re-record or recount."""
import json
from pathlib import Path
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));root={r['id']:r for r in read(A/'manifest.json')['records']};D=E/'审图分段/leader0932退回四根';D.mkdir(exist_ok=True)
rows=[];sheet=Image.new('RGB',(4*320,4*350),(85,97,111));draw=ImageDraw.Draw(sheet)
for y,sid in enumerate(['29201178','29201189','29201190','29201052']):
 rec=root.get(sid)
 if rec is None:
  base=E/'导出作业/20261120-033405-9eb80d/out';rec=read(base/sid/'record.json')
  for key in ['cover','detail','mp4','original_frames']:rec[key]['path']=str(base/rec[key]['path'])
 cover=Path(rec['cover']['path']);im=Image.open(cover);count=im.n_frames
 for x,index in enumerate([0,count//3,count*2//3,count-1]):
  im.seek(index);pic=im.convert('RGB');pic.thumbnail((320,320));sheet.paste(pic,(x*320,y*350+28));draw.text((x*320+5,y*350+5),sid+' '+str(index)+'/'+str(count),fill='white')
 native=rec.get('source_native_input');nativepath=Path(native) if native else None
 if nativepath and not nativepath.is_absolute():nativepath=E/'原生输入'/native
 batch=read(nativepath/'batch.json') if nativepath and (nativepath/'batch.json').is_file() else None
 cfg=read(nativepath/'requests'/(sid+'-cycle.json')) if nativepath and (nativepath/'requests'/(sid+'-cycle.json')).is_file() else None
 rows.append({'id':sid,'cover':str(cover),'cover_size':rec['cover'].get('size'),'cover_start_native_frame':rec.get('cover_start_native_frame'),'native_interval_seconds':rec.get('native_interval_seconds'),'capture_request_sha256':rec.get('capture_request_sha256'),'source_native_input':str(nativepath) if nativepath else None,'source_native_job':rec.get('source_native_job'),'preview_camera_fit_mode':rec.get('preview_camera_fit_mode'),'qualified':rec.get('qualified'),'leader_verdict':rec.get('leader_verdict'),'warnings':rec.get('warnings'),'request':cfg,'body_status_not_inferred_from_canvas_size':True})
sheet.save(D/'当前四根GIF四点.png');(D/'现行版本.json').write_text(json.dumps({'records':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'contact':str(D/'当前四根GIF四点.png'),'records':[{k:v for k,v in r.items() if k!='request'} for r in rows]},ensure_ascii=False))
