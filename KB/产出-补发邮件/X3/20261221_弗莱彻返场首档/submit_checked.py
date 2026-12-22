import sys,json,pathlib,time
sys.path.insert(0,'C:/Users/linkang/.agents/skills/igame-skill/scripts')
import igame_mail_send as m
from pathlib import Path
batch=sys.argv[1]
assert batch in ('first','rest')
remark='弗莱彻典藏首档重复购买补偿_20261221_'+batch
payload=m.build_from_csv(batch+'.csv','content.json',remark,1920)
expect={'first':[('1910','1687265')],'rest':[('1930','1719194'),('2510','2404216'),('2730','2669473'),('2880','2818738')]}
assert payload['to']==[dict(serverId=s,playerId=u,assets=[dict(assetType='PROP',id='1700',amount=4999)],extension='') for s,u in expect[batch]]
assert len(payload['content'])==20 and payload['content'][0]['body']=="您在购买本期弗莱彻典藏礼包第一档前，已永久拥有『糖杖小红帽』皮肤。现补发等值的 4,999 金砖，原礼包奖励保留。感谢您的支持，祝您游戏愉快！"
def lookup():
 box=m._call('POST','/ark/mails',{'pageIndex':1,'pageSize':100})
 assert box.get('success')
 return [x for x in box['data'] if x.get('remark')==remark]
mine=lookup()
guard=Path(batch+'.submitted')
if not mine and not guard.exists() and '--submit' in sys.argv:
 guard.write_text(remark,encoding='utf8')
 res=m._call('POST','/ark/mails/send/players',payload)
 print('gateway',res.get('success'),res.get('code'),flush=True)
 if not res.get('success'):sys.exit(2)
 for i in range(4):
  time.sleep(2)
  mine=lookup()
  if mine:break
assert len(mine)==1
mid=mine[0]['id']
print('id',mid,'status',mine[0].get('status'),'recipients',mine[0].get('receiverCount'),flush=True)
d=m._call('GET',f'/ark/mails/{mid}')['data']
print('detail',d.get('status'),d.get('sentAt'),type(d.get('to')).__name__)
ts=d.get('to')
if isinstance(ts,str):ts=json.loads(ts)
if isinstance(ts,list):
 for t in ts:print(t.get('serverId'),t.get('playerId'),str(t.get('assets'))[:125],bool(t.get('failReason')))
Path(batch+'.receipt.json').write_text(json.dumps({k:d.get(k) for k in ('id','status','sentAt','remark','to','receiverCount')},ensure_ascii=False),encoding='utf8')
