# 只读 AICS：11-16 起创建/更新的 X3 工单，消息命中折扣券/省省卡/半价券关键词（不回复、不改单）
import concurrent.futures,datetime,json,re,sys,time,urllib.request
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_勋章回收多发_20261026')
import aics_reply as A
OUT=Path(__file__).parent
H=dict(A.H,gameid='1090',regionid='201');GET={k:v for k,v in H.items() if k!='content-type'}
since=datetime.datetime(2026,11,16,tzinfo=datetime.timezone(datetime.timedelta(hours=8)));ms=int(since.timestamp()*1000)
kw=re.compile(r'折扣券|省省|半价|优惠券|coupon|voucher|discount|half.?price|скидк|купон|полцены|desconto|cupom|rabatt|gutschein|réduction|bon de|sconto|buono|割引|クーポン|할인|쿠폰',re.I)
def ark(path,body=None):
 req=urllib.request.Request(A.ARK+path,data=json.dumps(body).encode() if body is not None else None,headers=H if body is not None else GET,method='POST' if body is not None else 'GET')
 with urllib.request.urlopen(req,timeout=45,context=A.ctx) as r:return json.load(r)['data']
tickets=[];pages=0
for page in range(1,121):
 rows=ark('/ticket/all/page',{'pageIndex':page,'pageSize':100,'waitTimeAsc':False});pages=page
 if not rows:break
 tickets.extend(t for t in rows if max(t.get('updatedAt') or 0,t['createdAt'])>=ms)
 if max(t.get('updatedAt') or t['createdAt'] for t in rows)<ms:break
print('tickets',len(tickets),'pages',pages,flush=True)
def one(t):
 for a in range(3):
  try:
   msgs=ark('/ticket-chat/ticket-message-all?ticketId='+t['id'])
   pl=[m for m in msgs if m.get('messageType') in ('CHAT_MESSAGE','PLAYER_ISSUE') and m.get('createdAt',0)>=ms and (m.get('senderType') in (None,'PLAYER','USER') or True)]
   text=' '.join(re.sub('<[^>]+>',' ',m.get('content') or '') for m in pl)
   hit=kw.findall(text)
   return {'id':t['id'],'uid':t.get('userId') or t.get('roleId'),'server':t.get('serverId'),'created':t['createdAt'],'kw':sorted(set(h.lower() for h in hit)),'snippet':text[:700]} if hit else None
  except Exception as e:
   if a==2:return {'failed':t['id'],'err':type(e).__name__}
   time.sleep(1)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:hits=[r for r in p.map(one,tickets) if r]
(OUT/'c01_aics_hits.json').write_text(json.dumps({'since':str(since),'scanned':len(tickets),'pages':pages,'hits':hits},ensure_ascii=False,indent=1),encoding='utf-8')
print('hits',sum('kw' in h for h in hits),'failed',sum('failed' in h for h in hits))
