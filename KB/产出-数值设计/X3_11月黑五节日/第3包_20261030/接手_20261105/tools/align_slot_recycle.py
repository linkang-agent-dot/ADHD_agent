"""Check the approved slot recovery policy and fix preorder late-claim/mail references."""
from pathlib import Path
import csv,io,json,subprocess,hashlib,datetime
R=Path(__file__).resolve().parents[1];D=R/'数值确认与回收核对_20261106';D.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
branch=subprocess.check_output(['git','-C',str(W),'branch','--show-current'],text=True).strip();assert branch=='feature/bf-slot-v1-df-20261105'
def table(name):
 p=next((W/'gdconfig/tsv').rglob('*__'+name+'.tsv'));raw=p.read_bytes();a=list(csv.reader(io.StringIO(raw.decode('utf-8')),delimiter='\t'))
 return p,raw,a[5],{r[0]:dict(zip(a[5],r)) for r in a[6:] if r and r[0]}
p,before,h,ao=table('ActvOnline');_,_,_,reward=table('Reward');_,_,_,item=table('Item')
groups={g:[r for r in reward.values() if r['RewardID']==g] for g in ['2100','82062012','2022']}
assert len(groups['2100'])==1 and groups['2100'][0]['ItemID']=='1002' and groups['2100'][0]['MinNum']=='1'
assert len(groups['82062012'])==1 and groups['82062012'][0]['ItemID']=='11001' and groups['82062012'][0]['MinNum']=='1'
assert groups['2022'][0]['ItemID']=='1002' and groups['2022'][0]['MinNum']=='100'
assert ao['103791']['ItemRecycle']=='3791001,2100|3791002,82062012|3791003,2100'
assert all('3791005' not in r.get('ItemRecycle','') for r in ao.values())
changes={'ItemRecycle':('230015,82062012','230015,82062012|3791001,2100'),'ExpiredItemReplace':('1242,4,15921908','1242,4,15921908|3791001,1,2100')}
for k,(old,new) in changes.items():assert ao['106911'][k]==old,(k,ao['106911'][k])
_,_,_,pack=table('Pack');_,_,_,chain=table('ChainPack')
assert ao['106911']['ChainPackID']=='876' and '19406' in chain['876']['PackList'].split('|') and pack['19406']['Content']=='379803'
source=[r for r in reward.values() if r['RewardID']=='379803' and r['ItemID']=='3791001'];assert len(source)==1 and source[0]['MinNum']=='75'
backup=D/'ActvOnline_修改前.tsv';assert not backup.exists();backup.write_bytes(before)
lines=before.decode('utf-8').splitlines(keepends=True);count=0
for n,line in enumerate(lines):
 if line.startswith('106911\t'):
  ending='\r\n' if line.endswith('\r\n') else '\n' if line.endswith('\n') else ''
  cells=line.rstrip('\r\n').split('\t')
  for k,(old,new) in changes.items():assert cells[h.index(k)]==old;cells[h.index(k)]=new
  lines[n]='\t'.join(cells)+ending;count+=1
assert count==1;after=''.join(lines).encode('utf-8');p.write_bytes(after)
snapshot={i:{k:ao[i].get(k,'') for k in ['ID','ActvType','ContentID','ItemRecycle','ExpiredItemReplace','MailID','CloseType','TimeController']} for i in ['103791','103792','103793','106911','101051']}
for k,(_,v) in changes.items():snapshot['106911'][k]=v
record={'at':datetime.datetime.now().astimezone().isoformat(),'user_confirmation':'不用补每抽固定1；数值先这样，用户认为没问题；回收对齐并复核踩坑记录。','branch':branch,'configuration_changes':{'AO106911':{k:{'old':v[0],'new':v[1]} for k,v in changes.items()}},'preorder_reference_chain':'106911 -> Chain876 -> Pack19406 -> Reward379803 -> Item3791001 x75','recovery_groups':groups,'current_AOs':snapshot,'policy':{'3791001':'抽奖入场币：1币->1钻；Reward2100','3791002':'兑换勋章：1枚->1分钟通用加速11001；Reward82062012','3791003':'未开兑换币箱：沿已讨论版本1箱->1钻；单列保守兜底，不按箱内均值赔7钻，不误称入场券','3791005':'养成资源箱：无回收，活动后仍可开','3791004':'美酒双倍券：不新增钻/加速补偿，随对应购买资格结束失效待实测'},'pitfalls_read':['must-check.md ItemRecycle回收补偿别按钥匙价配：9月周年及10月万圣复发；11-04新分类规则','历史X3NEW-3673：勋章按R2022=100钻误赔','历史X3NEW-3729：结束补发钥匙没有转换'],'shared_reward_groups_modified':False,'before_sha256':hashlib.sha256(before).hexdigest(),'after_sha256':hashlib.sha256(after).hexdigest(),'end_time_requirement':'106911/103791须同服且同一结束秒；不允许预购/BP/累充提前关闭触发清背包。老虎机业务窗口11-30~12-06；实际SID/秒/iGame由leader统一核。','fresh_inventory_examples':{'entry_coin_10000':'10000钻','exchange_medal_10000':'10000分钟加速，非100万钻','unclaimed_preorder75':'75钻，不能在活动结束后再发75枚过期币'},'runtime_accepted':False,'committed':False,'pushed':False,'deployed':False}
(D/'回收核对与差量.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'changed_row':'106911','changed_cells':list(changes),'exchange_medal_recovery':'3791002 -> 82062012 -> 11001 x1','unclaimed_preorder75':'75 diamonds','export':'pending'},ensure_ascii=False))
