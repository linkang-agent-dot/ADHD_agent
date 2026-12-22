"""Prepare an explicit small-batch review proposal; never grants a batch exception or approval."""
import argparse,json,hashlib,shutil
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--name',required=True);a=ap.parse_args()
assert '/' not in a.name and '\\' not in a.name
b=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
invpath=b/'待凑批_当前指针.json';inv=read(invpath);assert 1<=inv['configuration_count']<10
root=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');assert shutil.disk_usage('D:/').free>=5*2**30
dest=b/a.name;images=root/'交付证据'/a.name;assert not dest.exists() and not images.exists()
approved={r['id'] for r in read(b.parent/'SS_01a1f316/leader已批_汇总/manifest.json')['records']}
rows=[]
for src in inv['sources']:
 p=Path(src['manifest']);assert sha(p)==src['sha256'];data=read(p)
 for sid in src['ids']:
  r=next(r for r in data['records'] if r['id']==sid)
  assert r['qualified'] and not r['ready_for_gallery'] and sid not in approved
  rows.append(dict(r,frozen_self_review_manifest=str(p),frozen_self_review_manifest_sha256=sha(p)))
assert [r['id'] for r in rows]==inv['ids'] and len(rows)==len(set(inv['ids']))
dest.mkdir();(dest/'逐款JSON').mkdir();images.mkdir(parents=True)
sheet=Image.new('RGB',(1000,235*len(rows)),'#eeeeee');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
for n,r in enumerate(rows):
 cover=Path(r['cover']['path']);assert sha(cover)==r['cover']['sha256'] and cover.stat().st_size<=3*2**20 and r['cover']['duration_ms']<=6000
 draw.text((5,235*n+3),r['id']+' '+r['name']+' | 原速封面四时点',font=font,fill='black')
 with Image.open(cover) as gif:
  for col,frame in enumerate([0,gif.n_frames//3,2*gif.n_frames//3,gif.n_frames-1]):
   gif.seek(frame);im=gif.convert('RGB');im.thumbnail((235,205));sheet.paste(im,(250*col+(250-im.width)//2,235*n+27))
 (dest/'逐款JSON'/(r['id']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
contact=images/'封面实际解码接触表.png';sheet.save(contact)
scope=read(b/'范围与进度.json')
report=dict(at=datetime.now().astimezone().isoformat(),game='SS',category='A主城',ids=inv['ids'],records=rows,configuration_count=len(rows),qualified_count=len(rows),leader_accepted_count=0,leader_pending_count=len(rows),ready_for_gallery=False,leader_verdict='pending',submission_state='pending_leader_tail_batch_exception_and_media_review',batch_size_exception_granted=False,exception_reason='本窗库存'+str(len(rows))+'，自留未合格'+str(scope['remaining_unqualified_count'])+'；即使全部救回也不足原定10，不混已批/已报/他窗单报条目凑数。',inventory_assembly_only=True,new_A_B_C=[0,0,0],sources=inv['sources'],source_inventory=str(invpath),source_inventory_sha256=sha(invpath),contact_sheet=str(contact),contact_sheet_sha256=sha(contact),max_cover_MiB=max(r['cover']['bytes'] for r in rows)/2**20,shared_gallery_modified=False)
(dest/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
(dest/'README.md').write_text('# 主城尾批候选，待leader裁定\n\n已有自验产物，仅组包不重计新增；本提案不自行授予少于10款报审例外、不改ready、不改旧冻结媒体。完整来源及原警示见逐款JSON；每款原速封面≤6秒/≤3MiB，完整详情保留。\n',encoding='utf-8',newline='')
print(json.dumps(dict(manifest=str(dest/'manifest.json'),sha256=sha(dest/'manifest.json'),ids=inv['ids'],contact=str(contact),max_cover_MiB=report['max_cover_MiB'],new_production=0,ready_for_gallery=False),ensure_ascii=False))
