from pathlib import Path
from PIL import Image,ImageDraw
import json,cv2,hashlib,subprocess
R=Path(__file__).parent;P=R.parents[1];d=json.loads((R/'results.json').read_text(encoding='utf-8'));q=json.loads((R/'boundary-results.json').read_text(encoding='utf-8'));sha=hashlib.sha256((P/'index.html').read_bytes()).hexdigest();assert sha==d['html_sha256']==q['html_sha256'];video=d['video'];cap=cv2.VideoCapture(video)
def frame(t):
 cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read();assert ok,t;return Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB))
canvas=Image.new('RGB',(960,456*3),'#10202c');draw=ImageDraw.Draw(canvas);rows=[]
for j,f in enumerate(d['flows']):
 ev=f['harvest_events'];shown=next(e for e in ev if e['event']=='shown');close=next(e for e in ev if e['event']=='close');closed=next(e for e in ev if e['event']=='closed');lift=next(e for e in f['switches'] if e['key']=='lift');flight=next(e for e in f['basket_events'] if e['event']=='flight');land=next(e for e in f['basket_events'] if e['event']=='land');row={'cast':f['cast'],'quality':f['quality'],'first':shown['first'],'fish':shown['spotlight'],'lift':lift['video_seconds'],'fish_start':flight['video_seconds'],'land':land['video_seconds'],'reward_shown':shown['video_seconds'],'reward_stable':round(shown['video_seconds']+.31,3),'close':close['video_seconds'],'closed':closed['video_seconds'],'coins':shown['coins']};rows.append(row)
 for k,(label,t) in enumerate([('before reward',shown['video_seconds']-.12),('reward +0.35s',shown['video_seconds']+.35),('closing +0.16s',close['video_seconds']+.16),('back to idle',closed['video_seconds']+.25)]):
  canvas.paste(frame(t).resize((240,426)),(k*240,j*456+30));draw.text((k*240+6,j*456+5),f"cast{f['cast']} {label} {t:.3f}s",fill='white')
canvas.save(R/'final-flow-contact.jpg',quality=92);frame(rows[2]['reward_shown']+.35).save(R/'clean-preview.png');cap.release()
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,r_frame_rate:format=duration','-of','json',video]));summary={'checks':len(d['checks']),'boundary_checks':len(q['checks']),'html_sha256':sha,'html_bytes':(P/'index.html').stat().st_size,'video':video,'video_info':probe,'rows':rows,'minimum_fish_top':min(e['top'] for e in d['fish_bounds']),'errors':d['errors']+q['errors']}
(R/'delivery-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False,indent=2))
