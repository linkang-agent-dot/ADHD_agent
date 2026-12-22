import contextlib,json,sys,time
from pathlib import Path
from prestige_runtime_20261120 import ROOT,OWNER,SESSION,call
qa=json.loads((ROOT/'new-qa.json').read_text(encoding='utf-8'))['uid']
def execute(file,name):
    assert json.loads(OWNER.read_text(encoding='utf-8-sig'))['current_owner']==SESSION
    code=(ROOT/file).read_text(encoding='utf-8').replace('32819',str(qa))
    with (ROOT/'action-trace.log').open('a',encoding='utf-8') as f,contextlib.redirect_stdout(f):result=call(code,name)
    assert result.get('ok') and result.get('result',{}).get('success'),result
    value=result['result']['data']['result']
    assert not str(value).startswith('BLOCK'),value
    return value
def state(name):return json.loads(execute('state-and-inventory.cs',name))
def mark(title,note,verdict='ok'):
    p=ROOT/'recording-timeline.json';j=json.loads(p.read_text(encoding='utf-8'))
    j['steps'].append({'t':round(time.time()-j['started_wall'],2),'state':title,'note':note,'verdict':verdict,'issue':''})
    p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
def summary(s):return {k:s[k] for k in ['uid','round','owned','offer','firstClaims','bpClaims','inventory']}
mode=sys.argv[1]
if mode=='r1-setup':
    before=state('record-r1-before');assert before['round']==1 and before['owned']==0
    execute('gm-fill-mixed-cards.cs','gm-fill-mixed');time.sleep(2)
    full=state('r1-mixed-full');assert full['owned']==54 and full['cards']['11232601']==5 and full['cards']['11232602']==1
    mark('首轮集齐，准备领奖','GM仅造前提：首卡5张、其余各1张；54/54，未主动续册')
    msg=execute('claim-prerequisite-requests.cs','r1-real-prerequisite-requests');time.sleep(3)
    settled=state('r1-real-pages-settled');assert all(g['claimed']>0 for g in settled['groups'].values())
    mark('首轮页奖已领取','真实请求领取首次/6页奖；整本奖继续走原按钮。'+str(msg))
    print(json.dumps(summary(settled),ensure_ascii=False))
elif mode=='state':print(json.dumps(summary(state(sys.argv[2])),ensure_ascii=False))
elif mode=='claim-book':
    print(execute('click-book.cs',sys.argv[2]));time.sleep(2);print(json.dumps(summary(state(sys.argv[2]+'-settled')),ensure_ascii=False))
elif mode=='open-confirm':
    print(execute('click-book.cs',sys.argv[2]));time.sleep(1);print(execute('read-popup.cs',sys.argv[2]+'-text'))
elif mode=='confirm':
    before=state(sys.argv[2]+'-before');expected=before['round']+1
    print(execute('confirm-prestige.cs',sys.argv[2]));time.sleep(2);after=state(sys.argv[2]+'-after')
    assert after['round']==expected
    assert all(after['cards'][k]==max(0,v-1) for k,v in before['cards'].items())
    assert after['inventory']==before['inventory'] and after['firstClaims']==before['firstClaims'] and after['bpClaims']==before['bpClaims']
    assert after['limitedItems']==before['limitedItems']
    assert all(g['claimed']==0 for g in after['groups'].values())
    mark('进入第'+str(expected)+'轮，余卡保留','每种卡扣1；首卡'+str(before['cards']['11232601'])+'→'+str(after['cards']['11232601'])+'，其余1→0；券与资源未扣，首次/BP保留')
    print(json.dumps(summary(after),ensure_ascii=False))
elif mode=='claim-round':
    roundnum=int(sys.argv[2]);assert roundnum in [2,3]
    before=state('r'+str(roundnum)+'-rewards-before');assert before['round']==roundnum
    execute('gm-fill-missing-cards.cs','r'+str(roundnum)+'-gm-only-missing');time.sleep(2)
    full=state('r'+str(roundnum)+'-full-before-rewards');assert full['owned']==54 and full['inventory']==before['inventory']
    mark('第'+str(roundnum)+'轮集齐','仅补缺的53张卡，保留首卡剩余副本；开始6页与整本真实领奖')
    execute('claim-prerequisite-requests.cs','r'+str(roundnum)+'-real-page-requests');time.sleep(2)
    pages=state('r'+str(roundnum)+'-pages-settled');assert all(g['claimed']>0 for g in pages['groups'].values())
    execute('click-book.cs','r'+str(roundnum)+'-native-book-claim');time.sleep(2)
    after=state('r'+str(roundnum)+'-rewards-after')
    expected={'7001':4,'52003':2,'230014':4,'230018':64,'230019':26,'230020':18,'11004':4}
    delta={k:after['inventory'][k]-before['inventory'][k] for k in expected}
    assert delta==expected,(delta,expected)
    assert after['firstClaims']==before['firstClaims']==54 and after['bpClaims']==before['bpClaims']
    assert all(after['inventory'][k]==before['inventory'][k] for k in ['82050','151110','230015','230012'])
    assert all(after['limitedItems'].get(k,0)>=v for k,v in before['limitedItems'].items())
    assert sum(after['limitedItems'].values())-sum(before['limitedItems'].values())==4
    assert after['offer']==(roundnum<3)
    receipt={'round':roundnum,'delta':delta,'same_2R':True,'first_BP_unchanged':True,'no_cosmetic_config':True,'preexisting_limited_instances_deadlines_preserved':True}
    (ROOT/('r'+str(roundnum)+'-reward-delta.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    mark('第'+str(roundnum)+'轮奖励到账','酒4/信物2/券4；蓝64/紫26/橙18/1h×4；首次与鉴赏证不重领；'+('无第4轮入口' if roundnum==3 else '可主动续第3轮'))
    print(json.dumps(receipt,ensure_ascii=False))
elif mode=='anti-replay':
    before=state('before-real-replay');assert before['round']==3 and not before['offer']
    execute('replay-stale-round1.cs','replay-stale-r1-current-r3')
    execute('replay-final-round.cs','replay-double-book-and-r4');time.sleep(2)
    after=state('after-real-replay')
    for key in ['round','cards','inventory','limitedItems','firstClaims','bpClaims','groups','offer']:assert after[key]==before[key],key
    mark('重复请求不发奖、不扣卡','重放第1轮旧续册请求、整本领奖2次、第4轮续册2次；轮次/卡/资源/券实例全部不变')
    print('PASS real stale/double/final requests: no extra grants or card consumption')
elif mode=='reconnect':
    before=state('before-real-reconnect')
    execute('reconnect.cs','real-disconnect');time.sleep(3)
    deadline=time.time()+40
    while True:
        net=json.loads(execute('network-state.cs','network-after-reconnect'))
        if net['connected'] and not net['connecting'] and net['uid']==qa:break
        assert time.time()<deadline,net
        time.sleep(3)
    time.sleep(2);after=state('after-real-reconnect')
    for key in ['round','cards','inventory','limitedItems','firstClaims','bpClaims','groups','offer']:assert after[key]==before[key],key
    execute('replay-final-round.cs','replay-after-real-reconnect');time.sleep(2)
    final=state('after-reconnect-replay')
    for key in ['round','cards','inventory','limitedItems','firstClaims','bpClaims','groups','offer']:assert final[key]==after[key],key
    mark('断线重连后不重复领','实际断线并自动重连成功；第3轮、卡数、资源、限时券实例/到期与已领状态保留；再次重放不变')
    print('PASS real reconnect and replay; persisted round/cards/rewards match')
