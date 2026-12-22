"""Freeze the visually reviewed D city FX batches; leader approval is always separate."""
import hashlib,json,shutil,math
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
starts={'40001':1,'40002':1,'40003':0,'40010':1,'40011':.5,'40012':.5,'40013':.5}
for sid,start in starts.items():
    p=A/(sid+'_R9-40001_交付候选.json');d=read(p);assert not d['ready_for_gallery']
    d.update(visual_reviewed=True,qualified=True,leader_verdict='PENDING',self_reviewed_at=datetime.now().astimezone().isoformat(),self_review_note='已实际查看全段原帧接触表和新生成GIF四时点解码，城体及原特效完整，无缺材质粉色或裁边。',cover_window_seconds=[start,start+d['cover']['source_duration_seconds']])
    d['source_cycle_kind']=read(Path(d['native_probe'])).get('sourceCycleKind');d['cover_labels']=['原资源组合预览']+(['节选'] if d['cover_excerpt'] else [])
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
ids=['40001','40002','40003','40004','40006','40007','40009','40010','40011','40012','40013'];records=[]
for sid in ids:
    paths=list(A.glob(sid+'_*_交付候选.json'));assert len(paths)==1;d=read(paths[0]);assert d['qualified'] and d['visual_reviewed'] and d['native_edge_pixels']==0 and not d['ready_for_gallery']
    for f in d['files'].values():assert Path(f['path']).stat().st_size==f['bytes'] and sha(Path(f['path']))==f['sha256']
    assert d['cover']['duration_ms']<=6000 and d['cover']['bytes']<=3*2**20
    d.setdefault('cover_window_seconds',[0,d['cover']['source_duration_seconds']]);d.setdefault('source_cycle_kind',read(Path(d['native_probe'])).get('sourceCycleKind'));d.setdefault('cover_labels',['原资源组合预览']+(['节选'] if d['cover_excerpt'] else []))
    records.append(d)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
for number,items in [(1,records[:10]),(2,records[10:])]:
    dst=A/('报审批'+str(number).zfill(2));assert not dst.exists();dst.mkdir()
    sheet=Image.new('RGB',(384*5,440*math.ceil(len(items)/5)),(238,241,243));draw=ImageDraw.Draw(sheet)
    for n,d in enumerate(items):
        im=Image.open(d['files']['cover.png']['path']).convert('RGB');im.thumbnail((368,368));x=n%5*384;y=n//5*440;sheet.paste(im,(x+(384-im.width)//2,y+(368-im.height)//2));draw.text((x+8,y+374),d['id']+' '+d['name'],font=font,fill=(20,35,45));draw.text((x+8,y+401),f"{d['cover']['duration_ms']/1000:g}s / {d['cover']['bytes']/2**20:.2f}MiB · 自验",font=font,fill=(20,35,45))
    sheet.save(dst/'封面接触表.png')
    manifest=dict(batch=number,created_at=datetime.now().astimezone().isoformat(),session='01a1f788-4657-7450-8dc6-717cf2bd67d4',game='Last War',kind='D主城特效',configuration_count=len(items),appearance_count=len(items),ids=[d['id'] for d in items],self_qualified=True,leader_verdict='PENDING',ready_for_gallery=False,records=items,limitations=['原资源组合预览，非原客户端装备/购买实拍。','40001/40002为有限发射段加生命周期上界的完整源观察窗，持续随机发射器保持原状，不声称整系统严格回相。','全部完整源区间留在详情MP4与原PNG压缩包；大于6秒者封面为原速节选。'])
    (dst/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');(dst/'manifest.sha256').write_text(sha(dst/'manifest.json'),encoding='ascii')
    (dst/'README.md').write_text('# D主城特效报审批'+str(number)+'\n\n精确ID：'+', '.join(manifest['ids'])+'。自验通过，leader待审，尚未接库。\n\n请看封面接触表及manifest中的GIF、详情MP4；封面≤6秒、≤3MiB，全段原帧边缘0，媒体SHA已复核。此冻结manifest不得改成ready=true，正式批准需另出绑定本批SHA的回执。\n',encoding='utf-8')
    print(json.dumps(dict(batch=number,path=str(dst),ids=manifest['ids'],manifest_sha256=sha(dst/'manifest.json')),ensure_ascii=False))
