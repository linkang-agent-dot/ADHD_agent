from pathlib import Path
import csv,io,json,subprocess,hashlib,datetime,sys
W=Path(r'D:/X3Worktrees/bf-flashsale-p2-20261103');O=Path(__file__).parent;P=O.parent
branch='feature/bf-flashsale-p2-stage-df11-20261103'
base=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD']).decode().strip()
assert base=='99014dc51eb009ff05f29b39e5f79d713c969add'
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()==branch
spec={
 'ActvFlashSale__ActvFlashSale.tsv':{
  '8210':{'StageThresholds':('3|6|10','2|5|10'),'备注':('26黑五限时抢购；万圣8208原值克隆，UTC 2/10/18各2小时，每场每档限1，阶段3/6/10；总窗由iGame控制','26黑五限时抢购；UTC2/10/18各2小时，每场每档限1；阶段2/5/10；蓝紫箱各1、传奇信物1；总窗运营控制')},
  '8212':{'StageThresholds':('3|6|10','2|5|10'),'备注':('26黑五抢购第2期；UTC2/10/18各2小时，每场每档限1；独立实例；与首期共用黑五鉴赏箱3/6/10阶段；总窗运营控制','26黑五抢购第2期；UTC2/10/18各2小时，每场每档限1；独立实例；与首期共用2/5/10阶段：蓝紫箱各1、传奇信物1；总窗运营控制')}},
 'Reward__Reward.tsv':{
  '16134025':{'列2':('黑五抢购两期专属3份阶段奖；最低在售钻石价40≥原20','黑五抢购两期专属2份阶段奖；蓝箱1；最低条件售价40钻')},
  '16134026':{'列2':('黑五抢购两期专属6份阶段奖；最低在售钻石价200≥原100','黑五抢购两期专属5份阶段奖；紫箱1；最低条件售价200钻')},
  '16134027':{'ItemID':('230016','52003'),'列1':('感恩鉴赏宝箱·橙','万能传奇信物'),'列2':('黑五抢购两期专属10份阶段奖；最低在售钻石价1000≥原500','黑五抢购两期专属10份阶段奖；门槛保持10；传奇信物1，按成交锚1000钻/个等值原橙箱最低1000钻')}}}
changes={};pending={}
for name,targets in spec.items():
 f=W/'gdconfig/tsv'/name;raw=f.read_bytes();assert raw==subprocess.check_output(['git','-C',str(W),'show','HEAD:gdconfig/tsv/'+name])
 lines=raw.decode('utf-8-sig').splitlines(keepends=True);r=csv.reader(lines,delimiter='\t');rows=[];spans=[];last=0
 for row in r:rows.append(row);spans.append((last,r.line_num));last=r.line_num
 hdr=rows[5];parts=[];found=[];record=[]
 for i,(row,(a,b)) in enumerate(zip(rows,spans)):
  if i>=6 and row and row[0] in targets:
   new=list(row);before={};after={}
   for key,(old,val) in targets[row[0]].items():
    col=hdr.index(key);assert row[col]==old,(name,row[0],key,row[col],old)
    new[col]=val;before[key]=old;after[key]=val
   stream=io.StringIO(newline='');csv.writer(stream,delimiter='\t',lineterminator='\n').writerow(new);parts.append(stream.getvalue())
   record.append({'id':row[0],'before':before,'after':after});found.append(row[0])
  else:parts.append(''.join(lines[a:b]))
 assert set(found)==set(targets)
 updated=''.join(parts).encode('utf-8');pending[name]=(f,raw,updated)
 changes[name]=record
for name,(f,old,new) in pending.items():
 assert f.read_bytes()==old
 if '--apply' in sys.argv:f.write_bytes(new)
oldplan=json.loads((P/'apply_plan.json').read_text(encoding='utf-8'))
tables={n:{'sha256_after':hashlib.sha256(pending[n][2] if n in pending else (W/'gdconfig/tsv'/n).read_bytes()).hexdigest()} for n in oldplan['tables']}
plan={'at':datetime.datetime.now().astimezone().isoformat(),'base':base,'branch':branch,'worktree':str(W),'tables':tables,'changes':changes,'applied':'--apply' in sys.argv,'thresholds':[2,5,10],'third_stage_item':52003,'third_stage_count':1,'third_threshold_kept':10,'compass_low_kept':12,'unchanged_business_tables':sorted(set(tables)-set(changes))}
(O/('apply_plan.json' if '--apply' in sys.argv else 'dry_run_plan.json')).write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(plan,ensure_ascii=False,indent=2))
