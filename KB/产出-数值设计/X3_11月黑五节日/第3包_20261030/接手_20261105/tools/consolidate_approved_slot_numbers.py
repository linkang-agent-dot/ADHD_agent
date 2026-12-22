"""Replay only approved BP/recharge additions, preserving current stage edits.

Dry-run by default. Never copies old A's main-chain reduction or compensation.
Existing logical records retain their original bytes outside changed cells.
"""
from pathlib import Path
import argparse, csv, io, json, hashlib, subprocess
from replay_slot_config_mr import Records

R=Path(__file__).resolve().parents[1]
D=R/'累计奖励_对齐福箱_去双倍券_20261106'/'定稿配置合一'
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
A=Path('D:/X3Worktrees/bf-slot-bp-cum-a-20261106')
BRANCH='feature/bf-slot-v1-df-20261105'
BASE='eec0f714928774489f89e3e657cf1ba97eda56e3'
SOURCE='a4563ffb595aa3bb61afdb51459c2abc766513eb'

def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def digest(b):return hashlib.sha256(b).hexdigest()
def parse(b):return list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--apply',action='store_true');args=ap.parse_args()
 assert git('branch','--show-current').decode().strip()==BRANCH
 assert git('rev-parse','HEAD').decode().strip()==BASE
 assert subprocess.check_output(['git','-C',str(A),'rev-parse','HEAD']).decode().strip()==SOURCE
 inventory=json.loads((D.parent/'BP累充_旧草案差异.json').read_text(encoding='utf-8'))
 refs={k:git('rev-parse',k).decode().strip() for k in ['origin/dev','origin/master','origin/dev_festival']}
 tables={};before={};audit=[];seqmax=0;groups=set()
 def table(f):
  if f not in tables:before[f]=(W/f).read_bytes();tables[f]=Records(before[f])
  return tables[f]
 def cell(f,k,field,new,expected=None):
  t=table(f);i=t.ids()[str(k)];j=t.rows[5].index(field);old=t.rows[i][j]
  if expected is not None:assert old==str(expected),(f,k,field,old,expected)
  if old==str(new):return
  raw=t.records[i];parts=raw.split('\t');assert parts[j]==old,(k,field,'embedded TSV quoting needs explicit handling')
  parts[j]=str(new);t.records[i]='\t'.join(parts);t.rows[i][j]=str(new);audit.append([f,str(k),field,old,str(new)])
 reward='gdconfig/tsv/Reward__Reward.tsv'
 for rows in [parse((W/reward).read_bytes())]+[parse(git('show',ref+':'+reward)) for ref in refs]:
  seqmax=max(seqmax,max(int(r[0]) for r in rows[6:] if r and r[0].isdigit()))
 newseq=seqmax+1
 for f,v in inventory.items():
  if not v['added']:continue
  source=Records((A/f).read_bytes());start=4 if '/i18n/' in f else 6;dest=table(f)
  if '/i18n/' in f:
   sm={k:i for i,r in enumerate(source.rows) if r for k in r[0].split('|') if k in v['added']}
   dm={k:i for i,r in enumerate(dest.rows) if r for k in r[0].split('|')}
  else:sm=source.ids(start);dm=dest.ids(start)
  for ref in refs:
   rr=parse(git('show',ref+':'+f));assert not(set(v['added'])&{r[0] for r in rr[start:] if r}),('ID collision',ref,f)
   if f==reward:
    rg=rr[5].index('RewardID');wanted={source.rows[sm[k]][rg] for k in v['added']}
    assert not(wanted&{r[rg] for r in rr[6:] if len(r)>rg}),('reward group collision',ref)
   if 'BattlePassScoreReward' in f:
    gi=rr[5].index('Group');assert not any(len(r)>gi and r[gi]=='3792' for r in rr[6:]),('BP group collision',ref)
  if '/i18n/' not in f:assert source.rows[5]==dest.rows[5],('header',f)
  for k in v['added']:
   assert k not in dm,('destination collision',f,k)
   row=source.rows[sm[k]].copy();raw=source.records[sm[k]]
   if f==reward:
    assert newseq<2147483647
    row[0]=str(newseq);parts=raw.split('\t');parts[0]=row[0];raw='\t'.join(parts);newseq+=1
    group=row[dest.rows[5].index('RewardID')];groups.add(group)
    if group=='3799106':
     j=dest.rows[5].index('MinNum');assert row[j]=='177';parts=raw.split('\t');assert parts[j]=='177';parts[j]='240';raw='\t'.join(parts);row[j]='240'
   if 'BattlePassScoreReward' in f and k=='379201':
    j=dest.rows[5].index('Count');assert row[j]=='25';parts=raw.split('\t');assert parts[j]=='25';parts[j]='1';raw='\t'.join(parts);row[j]='1'
   if 'BattlePassScore__BattlePassScore.tsv' in f:
    j=dest.rows[5].index('备注');parts=raw.split('\t');parts[j]='星璃老虎机BP；11-06用户定稿';raw='\t'.join(parts);row[j]=parts[j]
   if '/i18n/' in f:
    aliases={x for r in dest.rows if r for x in r[0].split('|')};assert k not in aliases
    assert len(row)>=19 and all(row[3:19]),('16 languages',k)
   if dest.records and not dest.records[-1].endswith('\n'):dest.records[-1]+='\n'
   dest.rows.append(row);dest.records.append(raw);dm[row[0]]=len(dest.rows)-1
   audit.append([f,row[0],'append from approved BP/recharge draft',k])
 ao='gdconfig/tsv/ActvOnline__ActvOnline.tsv';cell(ao,'103792','ItemRecycle','3791002,82062012','')
 t=table(ao);main=t.rows[t.ids()['103791']]
 for aid in ['103794','103795']:
  for field in ['ActvIcon','ActvImg']:cell(ao,aid,field,main[t.rows[5].index(field)])
 # Black-Friday cumulative variant that already accepts this slot's main chain.
 # Do not widen unrelated variants that do not whitelist slot main packs.
 t=table(ao);h=t.rows[5];wi=h.index('RechargePointPackWhitelist');whitelists={}
 for aid in ['100652','100653','100654','100655','100656']:
  old=t.rows[t.ids()[aid]][wi].split('|')
  if any(str(x) in old for x in range(3791101,3791107)):
   new='|'.join(dict.fromkeys(old+['3791201','3791202']));cell(ao,aid,'RechargePointPackWhitelist',new)
   whitelists[aid]='append BP packs to existing slot-main eligible variant'
  else:whitelists[aid]='unchanged: no slot main packs'
 item='gdconfig/tsv/Item__Item.tsv';cell(item,'3791001','ObtainID','965207|965209|965210','965207')
 t=table(reward);h=t.rows[5];gi=h.index('RewardID');ii=h.index('ItemID')
 for group,old,new in [('379811',25,30),('379812',100,120),('379813',500,600),('379814',500,600)]:
  rows=[r for r in t.rows[6:] if len(r)>ii and r[gi]==group and r[ii]=='3791001'];assert len(rows)==1,(group,len(rows))
  cell(reward,rows[0][0],'MinNum',new,old)
 D.mkdir(exist_ok=True)
 outputs={f:t.bytes() for f,t in tables.items() if t.bytes()!=before[f]}
 receipt={'applied':args.apply,'base':BASE,'source':SOURCE,'refs':refs,'new_reward_seq':[seqmax+1,newseq-1],'new_reward_groups':sorted(groups),'global_cumulative_whitelists':whitelists,'audit':audit,'paths':{f:{'before':digest(before[f]),'after':digest(b)} for f,b in outputs.items()}}
 (D/('重放回执.json' if args.apply else '重放预览.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
 if args.apply:
  for f,b in outputs.items():
   assert (W/f).read_bytes()==before[f],('concurrent modification',f)
   backup=D/'合一前'/f;backup.parent.mkdir(parents=True,exist_ok=True);assert not backup.exists();backup.write_bytes(before[f]);(W/f).write_bytes(b)
 print(json.dumps({'applied':args.apply,'files':len(outputs),'new_reward_seq':receipt['new_reward_seq'],'actions':len(audit),'global_cumulative_whitelists':whitelists},ensure_ascii=False))
if __name__=='__main__':main()
