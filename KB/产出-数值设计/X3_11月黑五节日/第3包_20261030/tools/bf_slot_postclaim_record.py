"""Verify claimed state survives real login; replay invalid claims, never set progress."""
import datetime
import json
from pathlib import Path
import time
from bf_runtime_driver import call, pinned_recording_tools

AID = 7702295041772879872
rec, review = pinned_recording_tools()
root = Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日') / ('bf_slot_postclaim_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
root.mkdir()
result = {'aid': AID, 'sid': 3080, 'uid': 30978, 'qa_only': True, 'status': 'RUNNING'}
marker = None


def state():
    value = call(f'''if(Logic.G.PlayerID!=30978||!Logic.GameApp.I.CompletedPlayerCreated||!Network.NetManager.Instance.IsConnected)return "LOGIN_PENDING";
var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var a=m.GetActivityData({AID}L);var d=a.slotMachineData;
var flags=new System.Collections.Generic.Dictionary<int,bool>();for(int id=90379101;id<=90379109;id++)flags[id]=m.CheckSubActivityReceived({AID}L,id);
var ack=m.LastSlotMachineClaimDailyAck;return Newtonsoft.Json.JsonConvert.SerializeObject(new{{spins=d.totalSpinCount,cost=d.totalCost,score=d.rankScore,
request=d.lastRequestId,date=d.dailyDate,claimed=d.claimedDailyTasks,progress=d.dailyTaskProgress,stages=flags,finished=a.actvFinish,
balance=Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(19001),shovels=Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(8501001),
ackDate=ack?.dailyDate,ackErr=ack?.errCode,ackRewards=ack?.rewards.Count}});''', 'slot_postclaim_state')[0]
    return value if value == 'LOGIN_PENDING' else json.loads(value)


def mark(title, note, verdict='warn'):
    marker.mark(title, note, verdict)
    (root/'steps.json').write_text(json.dumps(marker.steps, ensure_ascii=False, indent=2), encoding='utf-8')


try:
    before = state()
    assert len(before['claimed']) == 6 and all(before['stages'].values())
    result['before'] = before
    assert 'rec started' in rec.start(str(root/'raw'), fps=30, width=540)
    marker = review.Marker()
    mark('满档后的真实状态', '九档阶段和六项每日已经真实领取，下一步检验重登与重复请求。')
    call(f'UI.UIHelper.OpenActivityPanel({AID}L,false);return "open actual activity";', 'slot_postclaim_entry')
    time.sleep(2)
    mark('发送前一天的每日领奖请求', '请求dailyDate=20261029；期望拒绝且奖励资产不变。')
    call(f'Logic.G.Player.SendGameMsg(new cspb.SlotMachineClaimDailyReq{{activityId={AID}L,taskId=211597265,dailyDate=20261029}});return "request sent";', 'slot_prior_day_request')
    deadline=time.monotonic()+15
    while time.monotonic()<deadline:
        after=state()
        if after['ackDate']==20261029: break
        time.sleep(.25)
    assert after['ackDate']==20261029 and after['ackErr']!=0 and after['ackRewards']==0
    assert after['balance']==before['balance'] and after['claimed']==before['claimed']
    result['prior_day_ack']=after
    mark('旧日期请求已拒绝', f'服务端错误码{after["ackErr"]}，奖励为空，已领状态和奖励余额不变。', 'ok')
    time.sleep(2)
    mark('发送已领阶段的重复请求', '绕过客户端前置检查，真实请求90379101；服务端回包另对日志。')
    call(f'Logic.G.Player.SendGameMsg(new cspb.ReceiveActivityRewardReq{{activityId={AID}L,subId=90379101}});return "duplicate sent";', 'slot_stage_duplicate_request')
    time.sleep(2)
    assert state()['balance']==before['balance']
    mark('真实断开并重新登录', '走Disconnect、OnLoseServer和StartupAsync；不修改玩家活动数据。')
    try:
        call('Network.ReconnectedManager.Instance.NeedAutoReconnect=false;Network.NetManager.Instance.Disconnect("BFSlotClaimsRelogin");Logic.GameApp.I.OnLoseServer();var r=Logic.GameApp.I.StartupAsync();return "login requested";', 'slot_claims_real_login')
    except OSError:
        pass  # The request may complete while its old transport closes. Do not resend.
    deadline=time.monotonic()+90
    while time.monotonic()<deadline:
        time.sleep(1.5)
        try: after=state()
        except OSError: continue
        if after!='LOGIN_PENDING': break
    assert isinstance(after,dict)
    for key in ['spins','cost','score','request','date','claimed','progress','stages','balance','shovels']:
        assert after[key]==before[key], (key, before[key], after[key])
    result['after_relogin']=after
    mark('新登录后九阶段与六每日保留', '47次抽奖、累计442、九阶段已领、六每日已领与全部余额保持。', 'ok')
    call('UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UIActvSevenLogin");UI.WndMgr.Hide("UIGameScore");return "presentations closed";', 'slot_postclaim_close_login_pushes')
    call(f'UI.UIHelper.OpenActivityPanel({AID}L,false);return "reopen actual activity";', 'slot_postclaim_reopen')
    time.sleep(3)
    result['status']='POSTCLAIM_RELOGIN_AND_OLD_DAY_REJECT_PASS_PENDING_LOG_DB'
except Exception as exc:
    result['status']='FAILED'
    result['error']=repr(exc)
    if marker: mark('未通过项',repr(exc),'bug')
    raise
finally:
    print(rec.stop(),flush=True)
    (root/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('CASE_ROOT',root,flush=True)
