# 只读：Loki 全服扫钓鱼 BP 付费失败 / 退款回调 / GM 解锁，按人汇总
import json,subprocess,re,sys,datetime
sys.stdout.reconfigure(encoding='utf-8')
B=r'C:\Users\linkang\bin\logcli\logcli.exe'
def z(d): return d.strftime('%Y-%m-%dT%H:%M:%SZ')
def pt(s): return datetime.datetime.fromisoformat(s.rstrip('Z').split('.')[0]).replace(tzinfo=datetime.timezone.utc)
RED=lambda x: re.sub(r'"(token|purchase_token|purchaseToken|receipt|sign\w*)":"[^"]*"','"\1":"[REDACTED]"',x)
def q(sel,s,e,lim=5000):
    p=subprocess.run([B,'--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--timezone=UTC','--output=jsonl','--quiet','query','--from='+z(s),'--to='+z(e),'--limit=%d'%lim,'--forward',sel],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=170)
    rows=[json.loads(l) for l in p.stdout.decode('utf-8','replace').splitlines() if l.strip()]
    assert p.returncode==0, p.stderr[-300:]
    assert len(rows)<lim, 'hit limit'
    return rows
start=datetime.datetime(2026,11,25,0,0,tzinfo=datetime.timezone.utc)
end=datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
fails=q('{env="prod",module="PlayService"} |= "Fishing paid reward failed"',start,end)
events=[]
for f in fails:
    t=pt(f['timestamp']); sid=f['labels'].get('serverid')
    ctx=q('{env="prod",module="PlayService",serverid="%s"} |~ "BuyGiftReq|UseRes 1700|HandleGiftReward|OnNotifyDeliveryReq|NotifyDelivery: giftId"'%sid,t-datetime.timedelta(seconds=3),t+datetime.timedelta(seconds=1),500)
    keep=[RED(c['line'].strip())[:900] for c in ctx if re.search(r'BuyGiftReq:.*"giftCfgID":49031|UseRes 1700|HandleGiftReward: \d+ 49031|Real OnNotifyDeliveryReq|NotifyDelivery: giftId \d+, giftCfgId 49031',c['line'])]
    # 取离失败最近的一组：先找 HandleGiftReward 49031x 的 uid
    hg=[k for k in keep if re.search(r'HandleGiftReward: \d+ 49031',k)]
    last=hg[-1] if hg else ''
    uid=(re.search(r'UID\[(\d+)\]',last) or [None,None])[1]
    pack=(re.search(r'HandleGiftReward: \d+ (49031\d+)',last) or [None,None])[1]
    gift=(re.search(r'HandleGiftReward: (\d+) ',last) or [None,None])[1]
    oid=None
    for k in keep:
        m=re.search(r'Real OnNotifyDeliveryReq: OrderId: (\S+), PlayerId: (\d+)',k)
        if m and m.group(2)==uid: oid=m.group(1)
    chan=None; amt=None
    for k in keep:
        m=re.search(r'"order_id":"%s".*?"amount":"([\d.]+)"'%re.escape(oid),k) if oid else None
        if m: amt=float(m.group(1))
        m2=re.search(r'"channel":"(\w+)"',k) if oid and oid in k else None
        if m2: chan=m2.group(1)
    path='cash' if oid else ('goldbrick' if any('UseRes 1700' in k and uid and uid in k for k in keep) else 'unknown')
    events.append(dict(ts_utc=f['timestamp'],ts_bj=(t+datetime.timedelta(hours=8)).strftime('%m-%d %H:%M:%S'),server=sid,uid=uid,pack=pack,giftId=gift,path=path,order_id=oid,channel=chan,amount=amt or {'4903131':19.99,'4903130':9.99}.get(pack),fail_line=f['line'][:300],context=keep))
refunds=q('{env="prod",module="PlayService"} |= "OnNotifyRefundReq:" |~ "490313[01]"',start,end)
ref=[dict(ts_utc=r['timestamp'],server=r['labels'].get('serverid'),order_id=(re.search(r'OrderId: (\S+),',r['line']) or [None,None])[1],uid=(re.search(r'PlayerId: (\d+)',r['line']) or [None,None])[1],line=RED(r['line'])[:700]) for r in refunds]
gm=q('{env="prod",module="PlayService"} |~ "pass unlocked, purchased|GMUnlockBattlePassScore|unlockbpadvance|unlockbpsuper|(?i)gm.*battlepassscore"',start,end)
gml=[dict(ts_utc=r['timestamp'],server=r['labels'].get('serverid'),line=RED(r['line'])[:600]) for r in gm]
json.dump(dict(scan_from_utc=z(start),scan_to_utc=z(end),fail_count=len(events),events=events,refunds=ref,gm_unlock_lines=gml),open('a01_scan.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('to',z(end),'fails',len(events),'refunds',len(ref),'gm',len(gml))
for e in events: print(e['ts_bj'],e['server'],e['uid'],e['path'],e['pack'],e['order_id'],e['channel'],e['amount'])
print('--refunds'); [print(r['ts_utc'][:19],r['server'],r['uid'],r['order_id']) for r in ref]
print('--gm'); [print(g['ts_utc'][:19],g['server'],g['line'][:250]) for g in gml]
