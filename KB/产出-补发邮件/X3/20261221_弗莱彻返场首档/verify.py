from pathlib import Path
import csv,json,sys
def read(k):return json.loads(Path(k+'.json').read_text(encoding='utf8'))
buyers=read('recheck')
prev={i['user_id']:i for i in read('prior') if i['asset_id']=='Item_5303001' and i['change_type']=='1'}
used={i['user_id']:i for i in read('prior') if i['asset_id']=='Item_5303001' and i['change_type']=='2' and i['reason_id']=='use_item'}
servers={r['user_id']:r['sid'] for r in read('login')}
assert len(buyers)==len({x['uid'] for x in buyers})==25
assert not read('mail') and all(x['reason_id']=='web_charge' for x in read('back'))
rows=[]
with open('首档核对.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['服务器','玩家ID','首档购买时间','订单面额USD','支付渠道','首档发放','本次新解锁','同单重复补钻','此前皮肤使用时间','此前来源','建议补金砖','批次'])
 for x in buyers:
  uid=x['uid']
  assert x['delivered']==1 and x['pay_price']==49.99 and str(x['discount'])=='1'
  if x['matched']==1:
   assert x['dup_gems']==10000 and x['unlocked']==0 and used[uid]['first_date']<x['bought'] and servers[uid]==x['server_id']
   rows.append([servers[uid],uid,'[1700*4999]','','',''])
  else:assert x['unlocked']==1 and not x['dup_gems']
  w.writerow([x['server_id'],uid,x['bought'],x['pay_price'],x['pay_channel'],1,x['unlocked'],x['dup_gems'],used.get(uid,{}).get('first_date',''),prev.get(uid,{}).get('reason_id',''),4999 if x['matched'] else 0,('首封' if len(rows)==1 else '后续') if x['matched'] else '排除'])
assert len(rows)==5
for name,rs in [('first',rows[:1]),('rest',rows[1:])]:
 with open(name+'.csv','w',encoding='gbk',newline='') as f:
  csv.writer(f).writerows(rs)
print('verified',len(rows),4999*len(rows))

