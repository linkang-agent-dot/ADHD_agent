import hashlib,json,math,re,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import runtime_session2 as rs
R=rs.ROOT
assert json.loads((R/'flow-results.json').read_text(encoding='utf-8'))['passed']
shots=json.loads((R/'screens.json').read_text(encoding='utf-8'))
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
sheet=Image.new('RGB',(1080,math.ceil(len(shots)/3)*700),(235,237,240));draw=ImageDraw.Draw(sheet)
for i,s in enumerate(shots):
    with Image.open(s['path']) as im:
        im.load();assert im.size==(1080,1920),im.size
        thumb=im.convert('RGB');thumb.thumbnail((350,622));x=i%3*360+5;y=i//3*700
        sheet.paste(thumb,(x,y));draw.text((x,y+625),f'{i+1:02} | {s["t"]:.1f}s',fill='black',font=font)
        draw.text((x,y+649),s['label'][:17],fill='black',font=font)
        draw.text((x,y+673),s['label'][17:],fill='black',font=font)
sheet.save(R/'接触表_原界面完整链.png')
video=R/'海域藏品选黑五_原界面完整链_实机.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]).decode('utf-8'))
decode=subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],capture_output=True)
assert decode.returncode==0,decode.stderr.decode('utf-8',errors='replace')
(R/'video-decode.log').write_bytes(decode.stderr);rs.save('video-probe.json',probe)
sources=[]
for rel in rs.FILES:
    live=rs.sr.REPO/rel;candidate=Path('D:/X3Worktrees/cardbook-sea-entry-master-20261120')/rel
    entry={'path':rel,'live_sha256':hashlib.sha256(live.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'text_equal':live.read_text(encoding='utf-8-sig')==candidate.read_text(encoding='utf-8-sig')}
    assert entry['text_equal'],entry;sources.append(entry)
b=json.loads((R/'baseline.json').read_text(encoding='utf-8'))
with Path(b['log_path']).open('rb') as f:f.seek(b['log_offset']);log=f.read()
(R/'unity-new-session.log').write_bytes(log)
errors=[line for line in log.decode('utf-8',errors='replace').splitlines() if re.search(r'\berror CS\d+',line)]
assert not errors,errors
frames=sorted((R/'frames-final').glob('f_*.jpg'));ts=[int(p.stem[2:]) for p in frames];span=(ts[-1]-ts[0])/1000
out={'passed':True,'screens':len(shots),'video':str(video),'video_decode_exit':0,'source_frames':len(frames),'source_span':span,'source_fps':len(frames)/span,'duration':probe['format']['duration'],'continuous_capture':True,'source_equivalence':sources,'new_compile_errors':errors,'visual_review_pending':True}
rs.save('runtime-review.json',out);print(json.dumps(out,ensure_ascii=False))
