"""Freeze exact10 delegated IDs and submit only after actual decoded-cover review."""
import argparse,copy,hashlib,json,subprocess,sys
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont,ImageSequence
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--number',type=int,required=True);ap.add_argument('--ids',nargs='+');ap.add_argument('--seal-and-report',action='store_true');ap.add_argument('--final-remainder',action='store_true');args=ap.parse_args()
index_path=A/'报审索引.json';index=read(index_path) if index_path.is_file() else {'batches':[]}
folder=A/('报审_批'+str(args.number).zfill(2));stamp=datetime.now().astimezone().isoformat()
if args.seal_and_report:
 m=read(folder/'manifest.json');assert m.get('review_batch_frozen') and not m.get('submitted_at')
 for contact in m['actual_cover_contacts']:assert sha(Path(contact['path']))==contact['sha256']
 for row in m['records']:assert row['qualified'] and not row['ready_for_gallery'] and sha(Path(row['cover']['path']))==row['cover']['sha256']
 m.update(sealed_at=stamp,self_review='passed: original intervals and decoded four-timepoint covers inspected',actual_decoded_cover_visual_review='passed');write(folder/'manifest.json',m)
 snapshot=sha(folder/'manifest.json');write(folder/'报审封存.json',{'at':stamp,'ids':m['ids'],'manifest_sha256':snapshot,'contacts':m['actual_cover_contacts'],'ready_for_gallery':False})
 msg=f"LW前半让渡50第{args.number}批，本批精确ID=[{','.join(m['ids'])}]，{len(m['ids'])}配置/原world根；原源自验通过、实际GIF四时点及原区间已看。封面原速高光节选<=6s/<=3MiB，最大{max(r['cover']['bytes'] for r in m['records'])}B；完整GIF/原生MP4/PNG ZIP保留详情。冻结独立清单={folder/'manifest.json'}；同目录报审封存.json及实际GIF接触表，ID/媒体SHA/接触表固定，不随追加总账漂移。原V14交接件、既有R8新捕获或冻结V15混合件按逐款host_provenance分别留原APK/源代码/输入/时钟证据，不用当前源码冒充旧作业。ready=false待leader逐批验；仅自验新增，批准才接库，网页未动。当前本让渡自验{read(A/'manifest.json')['configuration_count']}/50；其余原组件/材质/全帧缺口逐款保留，不算原资源缺。"
 subprocess.run([sys.executable,'-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1f316-d2da-7420-be35-e7b1cfa90582','--status','已提交','--msg',msg],check=True,capture_output=True,encoding='utf-8')
 index['batches'].append({'number':args.number,'ids':m['ids'],'manifest':str(folder/'manifest.json'),'manifest_sha256':snapshot,'submitted_at':stamp});write(index_path,index)
 print(json.dumps({'result':'SUBMITTED','ids':m['ids'],'manifest':str(folder/'manifest.json')},ensure_ascii=False));raise SystemExit(0)
assert not folder.exists(),'Keep frozen review scope immutable'
master=read(A/'manifest.json');reported={sid for b in index['batches'] for sid in b['ids']};available=[r for r in master['records'] if r['id'] not in reported and not r.get('ready_for_gallery')]
if args.ids:
 assert len(set(args.ids))==len(args.ids);rows=[r for r in available if r['id'] in args.ids];assert {r['id'] for r in rows}==set(args.ids)
else:rows=available[:10]
assert 0<len(rows)<10 if args.final_remainder else len(rows)==10
assert all(r['qualified'] and r['self_visual_review'].startswith('passed') for r in rows)
folder.mkdir();(folder/'逐款JSON').mkdir();font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',15);contacts=[]
for offset in range(0,len(rows),5):
 group=rows[offset:offset+5];sheet=Image.new('RGB',(1024,240*len(group)),(85,97,111));draw=ImageDraw.Draw(sheet)
 for n,row in enumerate(group):
  assert sha(Path(row['cover']['path']))==row['cover']['sha256'];samples={};elapsed=0
  with Image.open(row['cover']['path']) as gif:
   for frame in ImageSequence.Iterator(gif):
    hold=frame.info.get('duration',0)
    for j,target in enumerate((0,2000,4000,5900)):
     if j not in samples and elapsed<=target<elapsed+hold:samples[j]=frame.convert('RGB').copy()
    elapsed+=hold
  assert 0<elapsed<=6000 and row['cover']['bytes']<=3*2**20
  for j,im in samples.items():
   im.thumbnail((230,210));x,y=j*256,n*240;sheet.paste(im,(x+(256-im.width)//2,y+(210-im.height)//2));draw.text((x+4,y+213),row['id']+' cover '+str((0,2,4,5.9)[j])+'s',font=font,fill='white')
  write(folder/'逐款JSON'/(row['id']+'.json'),row)
 path=folder/('实际GIF_四时点_'+str(offset//5+1)+'.png');sheet.save(path);contacts.append({'path':str(path),'sha256':sha(path),'ids':[r['id'] for r in group]})
write(folder/'manifest.json',{'at':stamp,'batch_number':args.number,'ids':[r['id'] for r in rows],'configuration_count':len(rows),'appearance_count':len(rows),'records':copy.deepcopy(rows),'actual_cover_contacts':contacts,'review_batch_frozen':True,'self_review':'per-item passed; combined contacts pending final inspection','ready_for_gallery':False,'leader_verdict':'pending','website_modified':False})
(folder/'README.md').write_text('本批精确ID：'+','.join(r['id'] for r in rows)+'。原资源高光6秒封面节选，完整GIF/原生MP4/PNG ZIP按manifest指针取；ready=false待leader。仅此冻结范围，不把追加总账当本批；实际GIF四时点接触表供审。网页仅夜班写。\n',encoding='utf-8')
print(json.dumps({'result':'FROZEN_PENDING_FINAL_CONTACT_REVIEW','ids':[r['id'] for r in rows],'contacts':contacts},ensure_ascii=False))
