"""Freeze the visually reviewed final music FX without rewriting the first two submissions."""
import hashlib,json
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=A/'40005_R10-40005_交付候选.json';d=read(p);assert d['qualified'] and d['visual_reviewed'] and d['native_edge_pixels']==0 and not d['ready_for_gallery']
d['source_cycle_kind']=read(Path(d['native_probe']))['sourceCycleKind'];d['cover_labels']=['原资源组合预览','节选'];p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
for f in d['files'].values():assert Path(f['path']).stat().st_size==f['bytes'] and sha(Path(f['path']))==f['sha256']
dst=A/'报审批03';assert not dst.exists();dst.mkdir();sheet=Image.new('RGB',(384,440),(238,241,243));im=Image.open(d['files']['cover.png']['path']).convert('RGB');im.thumbnail((368,368));sheet.paste(im,((384-im.width)//2,(368-im.height)//2));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18);draw.text((8,374),'40005 炫光舞台',font=font,fill=(20,35,45));draw.text((8,401),f"6s / {d['cover']['bytes']/2**20:.2f}MiB · 自验",font=font,fill=(20,35,45));sheet.save(dst/'封面接触表.png')
m=dict(batch=3,created_at=datetime.now().astimezone().isoformat(),session='01a1f788-4657-7450-8dc6-717cf2bd67d4',game='Last War',kind='D主城特效',configuration_count=1,appearance_count=1,ids=['40005'],self_qualified=True,leader_verdict='PENDING',ready_for_gallery=False,records=[d],limitations=['原资源组合预览，非原客户端装备/购买实拍。','10秒为有限发射段加生命周期上界的完整源观察窗，持续发射器保持原状，不称整系统严格回相。','6秒封面是原速1~7秒节选；详情MP4/120原PNG保留完整10秒。'],R3_native_regression_id='40003',R3_native_job=d['job'],original_zero_capacity_source_audit=str(A/'40005_原材质与Mesh审计.json'))
(dst/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');(dst/'manifest.sha256').write_text(sha(dst/'manifest.json'),encoding='ascii');(dst/'README.md').write_text('# D主城特效报审批03\n\n40005炫光舞台。R3零容量原容器兼容已原生通过，原maxParticles0/材质空/trails禁用均保持，未补材质。40003原Animator同版回归通过，不增计数。\n\n封面6秒2.55MiB，完整10秒留详情，原帧全段edge0。自验通过，leader待审，ready=false；不改批01/02冻结清单。\n',encoding='utf-8');print(json.dumps(dict(path=str(dst),sha256=sha(dst/'manifest.json')),ensure_ascii=False))
