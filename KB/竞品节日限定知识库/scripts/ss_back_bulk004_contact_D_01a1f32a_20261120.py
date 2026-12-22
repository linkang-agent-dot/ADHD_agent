"""Inspect current nine GIFs and explicitly show1052 withheld, never call10 qualified."""
import json,hashlib,copy,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
S=Path(__file__).resolve().parent;A=S.parent/'美术资产/交付暂存/A主城_20261119';L=A/'SS_01a1f316';D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');out=D/'bulk004接回_2003';out.mkdir(exist_ok=True);rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert shutil.disk_usage('D:/').free>=5*2**30
h=rd(L/'bulk004交回主城_0906补达/manifest.json');records={r['id']:copy.deepcopy(r) for r in h['records']};closed=rd(L/'已批闭集_最新.json');approved=rd(Path(closed['approved_manifest']));approved_ids=set(h['ids'])&set(closed['completed_ids'])
for r in approved['records']:
 if r['id'] in approved_ids:records[r['id']]=copy.deepcopy(r)
near=rd(L/'回补报审_1178近景封面_1335/manifest.json')['records'][0];records['29201178']=copy.deepcopy(near)
sheet=Image.new('RGB',(1000,len(h['ids'])*230),'#eeeeee');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15);checks=[]
for i,sid in enumerate(h['ids']):
 r=records[sid];label='已批原版本·只引用' if sid in approved_ids else ('旧版退回·待改善' if sid in ['29201189','29201190'] else '待本窗覆核')
 if sid=='29201052':label='未交·主体极小·无合格封面'
 draw.text((5,i*230+3),sid+' '+r.get('name','危情德古拉')+' | '+label,font=font,fill='black')
 if 'cover' not in r:continue
 p=Path(r['cover']['path']);assert p.is_file() and sha(p)==r['cover']['sha256'];checks.append(dict(id=sid,cover_sha256=sha(p),raw_zip_exists=Path(r['original_frames']['path']).is_file(),raw_zip_path=r['original_frames']['path']))
 with Image.open(p) as gif:
  for col,n in enumerate([0,gif.n_frames//3,2*gif.n_frames//3,gif.n_frames-1]):
   gif.seek(n);im=gif.convert('RGB');im.thumbnail((235,200));sheet.paste(im,(col*250+(250-im.width)//2,i*230+27))
p=out/'十责任ID_实际GIF与状态.png';assert not p.exists();sheet.save(p);(out/'当前媒体只读索引.json').write_text(json.dumps(dict(ids=h['ids'],records=list(records.values()),approved_reference_ids=sorted(approved_ids),new_qualified_count=0,source_manifest=str(L/'bulk004交回主城_0906补达/manifest.json'),source_manifest_sha256=sha(L/'bulk004交回主城_0906补达/manifest.json'),checks=checks,scope='Read-only source media index for review. Transfer and existing GIF availability do not approve rejected/small candidates.'),ensure_ascii=False,indent=2),encoding='utf-8');print(p)
