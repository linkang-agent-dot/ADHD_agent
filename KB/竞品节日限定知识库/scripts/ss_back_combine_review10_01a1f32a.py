"""Assemble ten already self-reviewed, unapproved SS records without recounting production."""
import argparse, hashlib, json
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser()
ap.add_argument('--new-manifest',required=True,type=Path)
ap.add_argument('--name',required=True)
ap.add_argument('--inventory',type=Path)
a=ap.parse_args()
base=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
assert '/' not in a.name and '\\' not in a.name
dest=base/a.name
assert not dest.exists()
inventory_path=a.inventory or (base/'待凑批_当前指针.json' if (base/'待凑批_当前指针.json').exists() else base/'待凑批_当前7指针.json')
inventory=read(inventory_path)
assert 1<=inventory['configuration_count']<=9
sources=inventory['sources']+[{'manifest':str(a.new_manifest),'sha256':sha(a.new_manifest)}]
approved={r['id'] for r in read(base.parent/'SS_01a1f316/leader已批_汇总/manifest.json')['records']}
rows=[]
for source in sources:
 p=Path(source['manifest']);assert sha(p)==source['sha256']
 manifest=read(p);wanted=source.get('ids',[r['id'] for r in manifest['records']])
 for sid in wanted:
  record=next(r for r in manifest['records'] if r['id']==sid)
  assert record['qualified'] and not record['ready_for_gallery'] and sid not in approved
  rows.append((record,source))
assert len(rows)>=10 and len({r['id'] for r,_ in rows})==len(rows)
selected,remaining=rows[:10],rows[10:]
dest.mkdir();(dest/'逐款JSON').mkdir()
contact=Image.new('RGB',(1000,2350),'#eeeeee');draw=ImageDraw.Draw(contact)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
records=[]
for index,(record,source) in enumerate(selected):
 cover=Path(record['cover']['path'])
 assert cover.is_absolute() and sha(cover)==record['cover']['sha256']
 assert cover.stat().st_size<=3*2**20 and record['cover']['duration_ms']<=6000
 draw.text((5,index*235+3),record['id']+' '+record['name']+' | 原速封面实际四时点',font=font,fill='black')
 with Image.open(cover) as gif:
  for col,n in enumerate([0,gif.n_frames//3,2*gif.n_frames//3,gif.n_frames-1]):
   gif.seek(n);image=gif.convert('RGB');image.thumbnail((235,205))
   contact.paste(image,(col*250+(250-image.width)//2,index*235+27))
 item=dict(record,frozen_self_review_manifest=source['manifest'],frozen_self_review_manifest_sha256=source['sha256'])
 records.append(item)
 (dest/'逐款JSON'/(item['id']+'.json')).write_text(json.dumps(item,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
contact_path=dest/'封面实际解码接触表.png';contact.save(contact_path)
report={'at':datetime.now().astimezone().isoformat(),'game':'SS','category':'A主城','ids':[r['id'] for r in records],'records':records,'configuration_count':10,'appearance_count':10,'qualified_count':10,'leader_accepted_count':0,'leader_pending_count':10,'ready_for_gallery':False,'new_A_B_C':[0,0,0],'inventory_assembly_only':True,'production_count_note':'既有自验产物合批报审，不重复计新增；新生产事件见各冻结来源manifest。','sources':sources,'contact_sheet':str(contact_path),'contact_sheet_sha256':sha(contact_path),'shared_gallery_modified':False,'remaining_ids':[r['id'] for r,_ in remaining]}
(dest/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
(dest/'剩余待凑批指针.json').write_text(json.dumps({'inventory_only':True,'configuration_count':len(remaining),'new_A_B_C':[0,0,0],'ids':[r['id'] for r,_ in remaining],'sources':[{**s,'ids':[r['id']]} for r,s in remaining],'ready_for_gallery':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
print(json.dumps({'manifest':str(dest/'manifest.json'),'sha256':sha(dest/'manifest.json'),'ids':report['ids'],'remaining_ids':report['remaining_ids'],'new_production':0},ensure_ascii=False))
