"""Assert source rows, isolate Reward groups, and preserve unrelated TSV bytes."""
from pathlib import Path
import csv,io,json,subprocess,sys
P=Path(__file__).parent
W=Path(r'D:\X3Worktrees\visit105609-df-20261119')
def git(*args):
 return subprocess.check_output(['git','-C',str(W),*args]).decode('utf-8-sig')
def parse(b):
 rows=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
 h=next(r for r in rows if r and r[0].lower()=='id')
 return h,[r for r in rows if r and r[0].isdigit()]
def source(name):return (W/'gdconfig/tsv'/f'{name}.tsv').read_bytes()
def select(name,ids):
 h,rs=parse(source(name));return h,[r for r in rs if r[0] in ids]
if __name__=='__main__':
 assert git('branch','--show-current').strip()=='feature/visit105609-slotcoin-df-20261119'
 for name,ids in [('ActvOnline__ActvOnline',{'150301','105609'}),('ActvUnionRechargeBargain__ActvUnionRechargeBargain',{'1'}),('Reward__Reward',{'2097','2098','16151087','16151088'})]:
  h,rs=select(name,ids)
  print(name,json.dumps([{k:v for k,v in zip(h,r) if v and k and not k.startswith('列')} for r in rs],ensure_ascii=False))
 if '--apply' not in sys.argv:sys.exit()
 assert not git('status','--porcelain').strip(),'WT must start clean'
 manifest={'base':git('rev-parse','HEAD').strip(),'source_to_new_reward':{'2097':'10560901','2098':'10560902'},'changes':[]}
 # Keep each existing line's complete byte representation except named fields.
 def update(name,ids,col,old,new):
  path=W/'gdconfig/tsv'/f'{name}.tsv'; b=path.read_bytes();h,rs=parse(b); ci=h.index(col)
  matches=[r for r in rs if r[0] in ids];assert len(matches)==len(ids)
  assert all(r[ci]==old for r in matches)
  lines=b.splitlines(keepends=True);count=0
  for i,line in enumerate(lines):
   cells=line.rstrip(b'\r\n').split(b'\t')
   if cells[0].decode('utf-8-sig') not in ids:continue
   assert cells[ci]==old.encode();cells[ci]=new.encode()
   end=line[len(line.rstrip(b'\r\n')):];lines[i]=b'\t'.join(cells)+end;count+=1
  assert count==len(ids);path.write_bytes(b''.join(lines))
  manifest['changes'].append({'file':str(path.relative_to(W)),'ids':sorted(ids),'column':col,'old':old,'new':new})
 h,rs=select('ActvVisitPack__ActvVisitPack',{'5610'});row=rs[0]
 assert row[h.index('StageReward')]=='10' and row[h.index('InvationNmu')]=='5'
 h,rs=parse(source('ActvVisitPack__ActvVisitPack'))
 assert [r[0] for r in rs if r[h.index('StageReward')]=='10']==['5610']
 # Verify AO upstream and currency downstream before writes.
 h,rs=select('ActvOnline__ActvOnline',{'105609'});assert rs[0][h.index('ContentID')]=='5610'
 h,rs=select('Item__Item',{'3791001'});assert rs and rs[0][h.index('Name')]=='星璃老虎机币'
 path=W/'gdconfig/tsv/Reward__Reward.tsv';b=path.read_bytes();h,rs=parse(b)
 ri=h.index('RewardID');assert not any(r[0] in {'10560901','10560902'} or r[ri] in {'10560901','10560902'} for r in rs)
 add=[]
 for old,nid,num in [('2097','10560901','8'),('2098','10560902','1')]:
  matches=[r for r in rs if r[ri]==old];assert len(matches)==1
  row=matches[0].copy();assert row[h.index('ItemID')]=='1242'
  row[0]=nid;row[ri]=nid;row[h.index('ItemID')]='3791001';row[4]='星璃老虎机币';row[h.index('MinNum')]=num;row[h.index('DisplayOrder')]='1'
  assert all('\n' not in c and '\r' not in c and '\t' not in c for c in row)
  add.append('\t'.join(row).encode('utf-8'))
 assert b.endswith(b'\n');path.write_bytes(b+b'\n'.join(add)+b'\n')
 manifest['changes'].append({'file':str(path.relative_to(W)),'added_seq_and_reward_id':['10560901','10560902'],'item':'3791001','counts':[8,1]})
 update('ActvVisitPack__ActvVisitPack',{'5610'},'InvationReward','2098','10560902')
 update('ActvVisitPack__ActvVisitPackReward',{'157','158','159','160'},'Reward','2097','10560901')
 (P/'config_change_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 print('APPLIED',json.dumps(manifest,ensure_ascii=False))
