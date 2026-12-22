"""Encode native PNG/JSONL captures with a single conservative crop and original timing."""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

def main():
    ap=argparse.ArgumentParser();ap.add_argument('run',type=Path);ap.add_argument('--name',default='黑鸦堡垒');ap.add_argument('--scope',choices=['timeline','walk_fx_interval'],default='timeline');args=ap.parse_args()
    root=args.run;rows=[json.loads(l) for l in (root/'frames.jsonl').read_text().splitlines() if l]
    metadata_path=root/'frame_metadata.json'
    if not metadata_path.exists():metadata_path=root.parent.parent/'final-completion.json'
    metadata=json.loads(metadata_path.read_text(encoding='utf-8'))
    paths=sorted((root/'frames').rglob('*.png'))
    assert len(paths)==len(rows)==metadata['expected_frames']
    assert all(p.name==r['file'] for p,r in zip(paths,rows))
    boxes=[]
    for p in paths:
        im=Image.open(p).convert('RGB');bg=Image.new('RGB',im.size,im.getpixel((0,0)))
        mask=ImageChops.difference(im,bg).point(lambda v:255 if v>2 else 0).convert('L')
        boxes.append(mask.getbbox())
    union=(min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes))
    crop=(max(0,union[0]-90),max(0,union[1]-90),min(2048,union[2]+90),min(2048,union[3]+90))
    frames=[];durations=[];elapsed=0;previous_cs=0
    for p,r in zip(paths,rows):
        im=Image.open(p).convert('RGB').crop(crop);im.thumbnail((640,640),Image.Resampling.LANCZOS);frames.append(im)
        elapsed+=r['duration_seconds'];next_cs=round(elapsed*100);durations.append((next_cs-previous_cs)*10);previous_cs=next_cs
    # One shared palette prevents artificial per-frame palette flicker.
    sheet=Image.new('RGB',(frames[0].width*8,frames[0].height*2))
    sample=[min(len(frames)-1,round(n*(len(frames)-1)/15)) for n in range(16)]
    for n,index in enumerate(sample):sheet.paste(frames[index],((n%8)*frames[0].width,(n//8)*frames[0].height))
    palette=sheet.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
    indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
    out=root/'derived';out.mkdir(exist_ok=True)
    gif=out/(args.name+('_原资源世界近景_完整周期.gif' if args.scope=='timeline' else '_原walk与特效_观察.gif'))
    indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=durations,loop=0,optimize=False,disposal=2)
    with Image.open(gif) as decoded:
        assert decoded.n_frames==len(paths)
        holds=[]
        for n in range(decoded.n_frames):decoded.seek(n);decoded.load();holds.append(decoded.info['duration'])
        assert holds==durations
        size=decoded.size
    contact=Image.new('RGB',(1200,980),'#eeeeee');draw=ImageDraw.Draw(contact)
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15)
    for n,index in enumerate(sample):
        im=frames[index].copy();im.thumbnail((290,210));x=n%4*300;y=n//4*245
        time=rows[index].get('timeline_time',rows[index].get('time_seconds'))
        contact.paste(im,(x+(300-im.width)//2,y));draw.text((x+5,y+213),f'{args.name} {time:.2f}s',font=font,fill='black')
    contact.save(out/'cycle-contact.jpg')
    proof={'gif':str(gif),'sha256':hashlib.sha256(gif.read_bytes()).hexdigest(),'frames':len(paths),'width':size[0],'height':size[1],
           'native_duration_seconds':elapsed,'gif_duration_seconds':sum(durations)/1000,'fixed_crop':crop,'nonbackground_union':union,
           'crop_method':'all native frames, RGB difference >2, union plus90px padding; fixed for entire cycle',
           'transform':'single fixed crop and proportional downsample only; no altered camera/pose/color/retiming',
           'review_required':'Inspect cycle-contact.jpg plus any unusually large-effect frames before publication',
           'capture_kind':'original_bundle_android_reconstruction','capture_scope':args.scope,'game_presentation_accepted':False,
           'limits':(['地形、世界UI和后处理未加载','不是原客户端实机录屏','循环边界由原Timeline决定，未添加过渡'] if args.scope=='timeline' else ['原walk与原粒子观察区间，不是游戏最终展示','观察镜头/固定原TRS与LOD；原业务类和Shader globals未完整恢复','不伪造移动路径或循环过渡'])}
    (out/'gif-proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(proof,ensure_ascii=False))

if __name__=='__main__':main()
