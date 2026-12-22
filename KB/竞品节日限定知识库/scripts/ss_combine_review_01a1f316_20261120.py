"""Combine frozen self-reviewed sub-batches for exact-ID leader review; add zero count events."""
import argparse,hashlib,json
from datetime import datetime
from pathlib import Path
from PIL import Image
from ss_scope_guard_01a1f316_20261120 import validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--manifest',action='append',type=Path,required=True);ap.add_argument('--name',required=True);args=ap.parse_args();assert '/' not in args.name and '\\' not in args.name
parts=[read(p) for p in args.manifest];records=[r for m in parts for r in m['records']];ids=[r['id'] for r in records];validate_ids(ids);assert len(ids)==len(set(ids)) and all(r['qualified'] and r['leader_verdict']=='pending' and not r['ready_for_gallery'] for r in records)
D=A/args.name;assert not D.exists();D.mkdir();contacts={}
for key,dest in [('contact_sheet','封面实际解码接触表.png'),('native_contact_sheet','原区间接触表.png')]:
 images=[];row_height=270 if key=='contact_sheet' else 225
 for m in parts:
  runs=read(Path(m['records'][0]['source_native_input'])/'batch.json')['runs'];slots={r['id']:i for i,r in enumerate(runs)}
  with Image.open(m[key]) as raw:
   if raw.height==len(runs)*row_height:contact_slots=slots
   else:
    assert raw.height==len(m['records'])*row_height,'Contact rows match neither original batch nor exact filtered encode'
    contact_slots={r['id']:i for i,r in enumerate(m['records'])}
   for r in m['records']:images.append(raw.crop((0,contact_slots[r['id']]*row_height,raw.width,(contact_slots[r['id']]+1)*row_height)).convert('RGB'))
 assert len({im.width for im in images})==1;merged=Image.new('RGB',(images[0].width,sum(im.height for im in images)),'white');y=0
 for im in images:merged.paste(im,(0,y));y+=im.height
 merged.save(D/dest);contacts[key]=str(D/dest);contacts[key+'_sha256']=sha(D/dest)
manifest={'at':datetime.now().astimezone().isoformat(),'game':'SS','ids':ids,'records':records,'configuration_count':len(ids),'qualified_count':len(ids),'leader_pending_count':len(ids),'leader_accepted_count':0,'ready_for_gallery':False,'source_frozen_submissions':[{'manifest':str(p),'sha256':sha(p),'ids':m['ids']} for p,m in zip(args.manifest,parts)],'newly_qualified_in_source_batches_A_B_C':[len(ids),0,0],'additional_count_events_from_combining':0,'shared_gallery_modified':False,**contacts};(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
special=('29200365仅60秒观察，粒子330秒未取足。' if '29200365' in ids else '')+('29200273原70秒完整保留。' if '29200273' in ids else '')
(D/'README.md').write_text('# SS前段原生动态'+str(len(ids))+'款：待leader\n\n精确ID：'+','.join(ids)+'。\n\n已逐款看原区间五点和GIF四点接触表，封面原速高光节选≤6秒/≤3MiB，全部原速录制区间GIF/MP4/原PNG ZIP在逐款E盘路径。仅原高精预制件中性预览，保原激活状态，Night完整世界昼夜/低精/热替换未证；inactive回调不冒称执行。'+special+'所有源/时钟/材质及原帧边缘门禁通过，自有工具卸载归还，不改网页。\n\n各原冻结提交的SHA见manifest；本汇总只留候选ID行，不含失败/未合格行，不另增产出事件。等待leader按精确ID及组合媒体SHA批准，ready=false。\n',encoding='utf-8')
print(json.dumps({'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json'),'ids':ids,'max_cover_MiB':round(max(r['cover']['bytes'] for r in records)/2**20,3),'contacts':contacts,'additional_count_events':0},ensure_ascii=False))
