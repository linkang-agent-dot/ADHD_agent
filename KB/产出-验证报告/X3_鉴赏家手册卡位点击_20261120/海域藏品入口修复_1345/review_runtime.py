import hashlib,json,re,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).parent))
from session_runtime import ROOT,REPO,FILES,save
result=json.loads((ROOT/'flow-results.json').read_text(encoding='utf-8'));assert result['passed']
shots=json.loads((ROOT/'screens.json').read_text(encoding='utf-8'));assert len(shots)==15
fontpath=Path('C:/Windows/Fonts/msyh.ttc');assert fontpath.is_file()
font=ImageFont.truetype(str(fontpath),18)
sheet=Image.new('RGB',(1080,5*700),(235,237,240));draw=ImageDraw.Draw(sheet);dims=[]
for i,s in enumerate(shots):
    with Image.open(s['path']) as image:
        image.load();dims.append(image.size);assert image.size==(1080,1920)
        thumb=image.convert('RGB');thumb.thumbnail((350,622));x=(i%3)*360+5;y=(i//3)*700
        sheet.paste(thumb,(x,y));draw.text((x,y+625),f'{i+1:02} | {s["t"]:.1f}s',fill='black',font=font)
        label=s['label'];draw.text((x,y+649),label[:17],fill='black',font=font)
        if len(label)>17:draw.text((x,y+673),label[17:],fill='black',font=font)
sheet.save(ROOT/'接触表_15步.png')
video=ROOT/'海域藏品原界面与手册点击_连续实机.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]).decode('utf-8'))
decode=subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],capture_output=True)
assert decode.returncode==0,decode.stderr.decode('utf-8',errors='replace')
save('video-probe.json',probe)
(ROOT/'video-decode.log').write_bytes(decode.stderr)
frames=sorted((ROOT/'frames-final').glob('f_*.jpg'));ts=[int(p.stem[2:]) for p in frames];span=(ts[-1]-ts[0])/1000
source=[]
for rel in FILES[:2]:
    live=REPO/rel;candidate=Path('D:/X3Worktrees/cardbook-sea-entry-master-20261120')/rel
    source.append({'path':rel,'live_sha256':hashlib.sha256(live.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'text_equal':live.read_text(encoding='utf-8-sig')==candidate.read_text(encoding='utf-8-sig')})
assert all(x['text_equal'] for x in source),source
prefab=Path('D:/X3Worktrees/cardbook-handbook-prefab-master-20261120')/FILES[3]
prefab_equal=(REPO/FILES[3]).read_text(encoding='utf-8-sig')==prefab.read_text(encoding='utf-8-sig')
assert prefab_equal
baseline=json.loads((ROOT/'baseline.json').read_text(encoding='utf-8'))
with Path(baseline['log_path']).open('rb') as f:f.seek(baseline['log_offset']);log=f.read()
(ROOT/'unity-new-session.log').write_bytes(log)
errors=[l for l in log.decode('utf-8',errors='replace').splitlines() if re.search(r'\berror CS\d+',l)]
assert not errors,errors
save('runtime-review.json',{'flow_passed':True,'screens':len(shots),'native_dimensions':dims,'video':str(video),'video_decode_exit':0,'source_frames':len(frames),'source_span':span,'source_fps':len(frames)/span,'output_codec':probe['streams'][0]['codec_name'],'output_pix_fmt':probe['streams'][0]['pix_fmt'],'output_duration':probe['format']['duration'],'continuous_capture':True,'source_equivalence':source,'handbook_prefab_text_equal_to_mr5944':prefab_equal,'new_compile_errors':errors,'visual_review_pending':True})
print(json.dumps({'flow':True,'screens':15,'frames':len(frames),'span':span,'fps':len(frames)/span,'codec':probe['streams'][0]['codec_name'],'decode_exit':0,'source_equal':True,'contact_sheet':str(ROOT/'接触表_15步.png')},ensure_ascii=False))
