from pathlib import Path
import json,shutil
R=Path(__file__).parent;p=R/'normalize_batch.py';t=p.read_text(encoding='utf-8')
t=t.replace("'-i','-','-an','-c:v'","'-i','-','-vf','fps=30','-an','-c:v'")
t=t.replace("FONT=ImageFont.truetype(r'C:\\Windows\\Fonts\\arial.ttf',18)","FONT=ImageFont.truetype(r'C:\\Windows\\Fonts\\arial.ttf',16)")
needle=' cap.release();wr.stdin.close();assert wr.wait()==0\n'
assert t.count(needle)==1
t=t.replace(needle,needle+''' input_frames=frames;frames=0;stats=[];cap=cv2.VideoCapture(str(out))
 while True:
  ok,bgr=cap.read()
  if not ok:break
  rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);b=clean_bounds(rgb[:,810:,0]);stats.append({'frame':frames,'t':round(frames/30,4),'bounds':b,'height':b[3]-b[1]+1,'foot_y':b[3]});frames+=1
 cap.release()
''')
t=t.replace("contact=Image.new('RGB',(810,396),'#e9e3d6');d=ImageDraw.Draw(contact)","contact=Image.new('RGB',(990,486),'#e9e3d6');d=ImageDraw.Draw(contact);d.text((5,4),f'{sid} {act} / first-middle-last',font=FONT,fill='#222')")
t=t.replace("resize((270,360),Image.Resampling.LANCZOS);contact.paste(thumb,(n*270,32));d.text((n*270+5,5),f'{sid} {act} {k/24:.2f}s'","resize((330,440),Image.Resampling.LANCZOS);contact.paste(thumb,(n*330,46));d.text((n*330+5,25),f'{k/30:.2f}s'")
t=t.replace("'spec':'1620x1080 h264 yuv420p 24fps no audio'","'spec':'1620x1080 h264 yuv420p 30fps no audio','packing_fps':30,'source_input_frames':input_frames")
p.write_text(t,encoding='utf-8')
p=R/'build_production_previews.py';t=p.read_text(encoding='utf-8');t=t.replace('if preview.exists():continue',"stamp=out/'preview_source_sha.json'\n if preview.exists() and stamp.exists() and json.loads(stamp.read_text(encoding='utf-8')).get('sha256')==x['sha256']:continue")
t=t.replace('s=810x1080:r=24','s=810x1080:r=30').replace('range(0,n,12)','range(0,n,15)').replace('k/24:.2f','k/30:.2f');t=t.replace(" print(sid,act,'preview/contact ready')"," stamp.write_text(json.dumps({'sha256':x['sha256'],'fps':30}),encoding='utf-8')\n print(sid,act,'preview/contact ready')");p.write_text(t,encoding='utf-8')
mp=R/'production_manifest.json';old=json.loads(mp.read_text(encoding='utf-8'));history=R/'history_24fps_payload';history.mkdir(exist_ok=True)
if old and any(x.get('packing_fps')!=30 for x in old):
 for x in old:
  src=Path(x['path']);dest=history/src.name
  if not dest.exists():shutil.copy2(src,dest)
  x['archive_video']=str(dest)
 (R/'production_manifest_24fps_history.json').write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8');mp.write_text('[]',encoding='utf-8')
print('30fps production gate applied; old24 media retained',len(old))
