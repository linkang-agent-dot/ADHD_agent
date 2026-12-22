from pathlib import Path
from PIL import Image,ImageDraw
import cv2,json,subprocess,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent;P=R.parents[1];d=json.loads((R/'results.json').read_text(encoding='utf-8'));src=d['source']['path'];video=d['video']
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',src]))
pts=[float(x['best_effort_timestamp_time']) for x in probe['frames']]
assert len(pts)==35 and abs(pts[0])<1e-8 and all(abs(pts[i]-i/24)<1e-5 for i in range(35))
(R/'source-pts.json').write_text(json.dumps({'count':len(pts),'pts':pts,'first_pts':0,'frame26_pts':pts[26],'frame_step':1/24,'pass':True},indent=2),encoding='utf-8')
cap=cv2.VideoCapture(video)
def frame(t):
 cap.set(cv2.CAP_PROP_POS_MSEC,max(0,t)*1000);ok,a=cap.read();assert ok,t;return Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2RGB))
labels=[-.083,0,.083,.25,.5,.708];canvas=Image.new('RGB',(180*len(labels),350*3),'#172433');draw=ImageDraw.Draw(canvas);rows=[]
for row,f in enumerate(d['flows']):
 flight=next(x for x in f['basket_events'] if x['event']=='flight');land=next(x for x in f['basket_events'] if x['event']=='land');start=next(x for x in f['switches'] if x['key']=='lift');end=next(x for x in f['lift_events'] if x['event']=='ended');result=next(x for x in f['phases'] if x.get('phase')=='result')
 rows.append({'cast':f['cast'],'quality':f['quality'],'lift':start['video_seconds'],'fish_start':flight['video_seconds'],'land':land['video_seconds'],'lift_end':end['video_seconds'],'reward':result['video_seconds']})
 for col,delta in enumerate(labels):
  t=flight['video_seconds']+delta;canvas.paste(frame(t).resize((180,320)),(col*180,row*350+30));draw.text((col*180+5,row*350+6),f"cast{f['cast']} {t:.3f}s ({delta:+.3f})",fill='white')
canvas.save(R/'final-handoff-contact.jpg',quality=92)
f=d['flows'][2];t=next(x for x in f['switches'] if x['key']=='lift')['video_seconds']+.50;frame(t).save(R/'clean-preview.png');cap.release()
old=json.loads((R/'static-proposal-before.json').read_text(encoding='utf-8'));preserved={p:hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in old.items()};assert all(preserved.values());(R/'static-proposal-preserved.json').write_text(json.dumps({'all_unchanged':True,'files':preserved},ensure_ascii=False,indent=2),encoding='utf-8')
info={'checks':len(d['checks']),'minimum_fish_top':min(x['top'] for x in d['fish_bounds']),'frames_sampled':len(d['fish_bounds']),'html_sha256':d['html_sha256'],'html_bytes':(P/'index.html').stat().st_size,'video':video,'rows':rows,'source_pts_pass':True,'static_proposal_unchanged':True}
(R/'delivery-summary.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(info,ensure_ascii=False,indent=2))
