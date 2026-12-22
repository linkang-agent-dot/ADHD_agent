"""Contact sheet of approved sources only; never changes original media."""
import hashlib,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';STAGE=ART/'交付暂存'
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
names={r['key']:r['name'] for r in load(ART/'八款游戏皮肤索引.json')['records']}
la=[r for r in load(STAGE/'A主城_20261119/manifest_LA封面6秒版.json')['records'] if r['game']=='Last Asylum']
lz=load(STAGE/'LastZ_20261119/网页接库映射_1843.json')['records']
lw=load(STAGE/'A主城_20261119/LastWar雪地主城_原静图/manifest.json')['records']
items=[{'key':r['key'],'name':r['name'],'path':r['media'],'sha256':r['media_sha256'],'scope':'LA 6秒原速节选；完整周期未据此通过'} for r in la]
items += [{'key':'lastz-skin-'+r['id'],'name':names['lastz-skin-'+r['id']],'path':r['detail_gif'],'sha256':r['gif_sha256'],'scope':'LZ 详情：基准直线地痕近似，非原宿主等价'} for r in lz]
items += [{'key':r['key'],'name':r['name'],'path':r['image'],'sha256':r['image_sha256'],'scope':'LW 原world静态贴图，已批静图'} for r in lw]
assert len(items)==25
w,h=520,320;sheet=Image.new('RGB',(w*3,h*math.ceil(len(items)/3)),(23,33,46));draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18);small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',13)
for i,r in enumerate(items):
    p=Path(r['path']);assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
    x=i%3*w;y=i//3*h
    with Image.open(p) as im:
        frames=getattr(im,'n_frames',1);r['frames']=frames
        for j,k in enumerate([0,frames//2]):
            im.seek(k);frame=im.convert('RGBA');frame.thumbnail((250,248),Image.Resampling.LANCZOS)
            bg=Image.new('RGBA',frame.size,(35,48,63,255));bg.alpha_composite(frame)
            sheet.paste(bg.convert('RGB'),(x+j*260+(250-frame.width)//2,y+70+(248-frame.height)//2))
    draw.text((x+7,y+4),r['name'][:25],font=font,fill='white');draw.text((x+7,y+28),r['key'],font=small,fill=(190,209,220));draw.text((x+7,y+48),r['scope'],font=small,fill=(190,209,220));draw.rectangle((x,y,x+w-1,y+h-1),outline=(70,90,110))
out=ART/'审查接触表/20261119/已批增量4_LA节选12_LZ详情11_LW静图2.png';out.parent.mkdir(parents=True,exist_ok=True);sheet.save(out)
manifest={'schema':'approved_delta4_contact_sheet_v1','contact_sheet':str(out),'contact_sheet_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'records':items,'counts':{'LA_excerpts':12,'LZ_detail_approximation':11,'LW_static':2},'source_media_modified':False}
out.with_suffix('.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'contact_sheet':str(out),'records':len(items),'bytes':out.stat().st_size},ensure_ascii=False))
