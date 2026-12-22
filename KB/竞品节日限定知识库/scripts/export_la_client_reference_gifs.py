"""Transcode reviewed original-client LA observations, preserving the whole screen.
This is reference footage, not an isolated asset render or a certified full native loop.
"""
import hashlib,json,subprocess
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
ART=ROOT/'美术资产'
REF=ART/'LA_真机展示/原客户端续取证'
OUT=ART/'主城皮肤_批次_20261119/LA'
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'原客户端参考GIF').mkdir(exist_ok=True)
records=json.loads((ART/'八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
records=[r for r in records if r['game']=='Last Asylum' and r['kind']=='主城外观']
dynamic=json.loads((ART/'LA_主城动态组件证据_20261119.json').read_text(encoding='utf-8'))['rows']
evidence={r['key']:a for a in dynamic for r in a['records']}
rows=[]
for record in records:
    ident=record['skin_id'];a=evidence.get(record['key'])
    if not a or not a['dynamic_evidence']:continue
    capture=REF/f'原客户端实拍_{ident}.json'
    c=json.loads(capture.read_text(encoding='utf-8'))
    assert c['reviewed'] is True and c['accepted'] is True
    video=Path(c['video_path']);assert hashlib.sha256(video.read_bytes()).hexdigest()==c['video_sha256']
    gif=OUT/'原客户端参考GIF'/f'{ident}_{record["name"]}.gif'
    if not gif.exists():
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(video),'-filter_complex_threads','1',
            '-vf','fps=8,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=192:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3',
            '-threads','2','-loop','0',str(gif)],check=True,timeout=120)
    with Image.open(gif) as im:
        frame_count=im.n_frames;duration=0;hashes=set()
        for i in range(im.n_frames):
            im.seek(i);duration+=im.info.get('duration',0)
            if i in [0,frame_count//2,frame_count-1]:hashes.add(hashlib.sha256(im.convert('RGB').tobytes()).hexdigest())
        assert frame_count>100 and len(hashes)>1
        dimensions=im.size
    row={'key':record['key'],'id':ident,'name':record['name'],'has_dynamic':'是',
         'gif':str(gif),'gif_sha256':hashlib.sha256(gif.read_bytes()).hexdigest(),
         'bytes':gif.stat().st_size,'frames':frame_count,'duration_seconds':duration/1000,'dimensions':dimensions,
         'source_receipt':str(capture),'source_video':str(video),'source_video_sha256':c['video_sha256'],
         'source_kind':'原客户端真机观察录像转GIF；保留完整屏幕/UI/地形，未裁切、未补帧、未生成动作。',
         'capture_serial':c['serial'],'capture_version':c['app_version'],'dynamic_components':a['dynamic_evidence'],
         'native_resource_key':Path(a['asset_path']).stem,
         'review_status':'输入录像已有目视通过，本GIF首中尾画面变化与完整解码已核，待本批接触表复核',
         'limits':'约20秒观察段，不能证明动画起于零相位或完整原周期；不能用作干净背景的原资源GIF封面。'}
    rows.append(row);print(json.dumps({'id':ident,'gif':str(gif),'frames':frame_count,'bytes':gif.stat().st_size},ensure_ascii=False),flush=True)
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',19)
sheets=[]
for page in range((len(rows)+3)//4):
    subset=rows[page*4:(page+1)*4];sheet=Image.new('RGB',(1200,1410),(23,33,46));draw=ImageDraw.Draw(sheet)
    for j,r in enumerate(subset):
        with Image.open(r['gif']) as im:
            for k,frame in enumerate([0,im.n_frames//2]):
                im.seek(frame);piece=im.convert('RGB');piece.thumbnail((285,630))
                x=(j%2)*600+k*300;y=(j//2)*700;sheet.paste(piece,(x,y+40))
            draw.text(((j%2)*600+10,(j//2)*700+8),r['id']+' '+r['name']+'（首/中帧）',font=font,fill='white')
    path=OUT/f'真机GIF_接触表_{page+1:02}.png';sheet.save(path);sheets.append(str(path))
data={'at':datetime.now().astimezone().isoformat(),'status':'原客户端参考GIF已产出，非原资源完整周期验收',
      'configurations':len(rows),'unique_appearances':len({r['native_resource_key'] for r in rows}),
      'records':rows,'contact_sheets':sheets,'new_device_capture_count':0,'shared_gallery_modified':False}
(OUT/'batch.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'configurations':len(rows),'unique_appearances':data['unique_appearances'],'contact_sheets':sheets},ensure_ascii=False))
