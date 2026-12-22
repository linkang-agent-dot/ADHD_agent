"""Continuous real-request stage acceptance, QA instance only. Stops recorder in finally."""
from pathlib import Path
import datetime
import json
import sys
import time
from bf_runtime_driver import call, EVIDENCE, pinned_recording_tools
from x3_gm import send_cmds

STAGE = 7702295024593010688
DIG = 7702146599113195520
rec, rr = pinned_recording_tools()
stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
root = Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日') / ('bf_stage_valid_' + stamp)
raw = root / 'raw'
assert not root.exists()
root.mkdir(parents=True)
marker = None
result = {'status': 'RUNNING', 'instance': STAGE, 'dig': DIG, 'uid': 30978, 'sid': 3080, 'qa_only': True}


def mark(title, note='', verdict='warn', issue=''):
    marker.mark(title, note, verdict=verdict, issue=issue)
    (root / 'steps_progress.json').write_text(json.dumps(marker.steps, ensure_ascii=False, indent=2), encoding='utf-8')


def state():
    code = f'''var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var x=a.GetActivityData({STAGE}L);var s=Logic.G.Player.GetMeta<Logic.StorageMeta>();
return x.progressScore+"|"+s.GetItemNum(8501001)+"|"+s.GetItemNum(54008)+"|"+s.GetItemNum(54007)+"|"+
(x.finishSubItems.TryGetValue(603101,out var first)&&first.received)+"|"+
(x.finishSubItems.TryGetValue(603102,out var second)&&second.received)+"|"+
Logic.G.Player.GetMeta<Logic.MechaMeta>().IsUnlockSkin(40020204)+"|"+
Logic.G.Player.GetMeta<Logic.MechaMeta>().GetSkinExpireTime(40020204);'''
    value = call(code, 'stage_case_state')[0]
    print(value, flush=True)
    return value.split('|')


def until(predicate, limit=12):
    end = time.monotonic() + limit
    while time.monotonic() < end:
        value = state()
        if predicate(value):
            return value
        time.sleep(.6)
    raise AssertionError(('state timeout', value))


def open_activity(activity):
    call(f'UI.UIHelper.OpenActivityPanel({activity}L,false);return "entry requested";', 'stage_case_entry')
    time.sleep(1.5)


def clear_reward_popups():
    # Read the live window names, close only reward presentation, never HideAll/Clear.
    code = '''var r=UnityEngine.GameObject.Find("UIRoot").transform;var names=new System.Collections.Generic.List<string>();
for(int i=0;i<r.childCount;i++){var n=r.GetChild(i).name; if(n.Contains("Shown") && (n.StartsWith("UIReward")||n.StartsWith("UICommonReward")))names.Add(n.Split(' ')[0]);}
foreach(var n in names)UI.WndMgr.Hide(n);return string.Join(",",names);'''
    print('REWARD_WINDOWS', call(code, 'close_reward_presentations')[0], flush=True)


def real_dig(expected_score, expected_shovels):
    open_activity(DIG)
    # Preconditions are read, not guessed; level 2 contains an unblocked 2x2 center.
    assert call(f'''var d=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetActivityData({DIG}L).digKeysData;
foreach(var p in d.blocksPoints)if(p.row==1&&p.col==1)return "BLOCKED";
foreach(var p in d.dugPoints)if(p.row==1&&p.col==1)return "ALREADY_DUG";
return d.levelId==2?"LEGAL":"WRONG_LEVEL";''', 'read_legal_dig_target')[0] == 'LEGAL'
    call(f'return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReqDoDigKeysDig({DIG}L,1,1).ToString();', 'real_dig_1_1')
    value = until(lambda x: int(x[0]) == expected_score and int(x[1]) == expected_shovels)
    open_activity(STAGE)
    return value


def claim(sub_id, expected_index):
    call(f'return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReceiveActivityReward({STAGE}L,{sub_id}).ToString();', 'real_stage_claim')
    if expected_index == 3:
        value = until(lambda x: x[5] == 'True' and x[6] == 'True' and x[7] == '-1')
    else:
        value = until(lambda x: int(x[expected_index]) == 1 and x[4] == 'True')
    time.sleep(2)
    return value


try:
    assert state()[:4] == ['499', '3817', '0', '0'], 'This is an initial-state case; do not rerun on an already-claimed player.'
    assert 'rec started' in str(rec.start(str(raw), fps=30, width=720))
    marker = rr.Marker()
    mark('阶段阈值前', '积分499；铲3817；七天与永久普通皮肤道具均为0。QA门槛500／1500。')
    open_activity(STAGE)
    time.sleep(2)
    mark('真实挖掘一格', '挖孔2关合法中心格(1,1)，发真实业务请求，等待扣铲与积分回包。')
    value = real_dig(500, 3816)
    mark('500档刚达标', '已确认铲3817→3816、阶段积分499→500。', 'ok')
    time.sleep(2)
    mark('首次领取七天版', '发送真实阶段领奖请求603101；等道具54008到账。')
    value = claim(603101, 2)
    assert value[4] == 'True'
    mark('七天版到账', '54008数量0→1，阶段603101已领标记为真。', 'ok')
    clear_reward_popups()
    mark('重复领取请求', '绕过客户端已领前置校验，向服务端再发同一个领奖请求；核查不重复到账。')
    call(f'Logic.G.Player.SendGameMsg(new cspb.ReceiveActivityRewardReq{{activityId={STAGE}L,subId=603101}});return "duplicate request sent";', 'server_duplicate_claim_probe')
    time.sleep(2)
    assert state()[2] == '1'
    mark('重复后数量仍为1', '未重复到账；服务端具体拒绝码另由同期日志核对。', 'warn', '日志拒绝码待复核')
    mark('准备1500档前一分', 'GM只增加999分到1499、将挖孔准备回2关；领奖仍走真实请求。')
    gm = send_cmds([f'!gm @30978 GMAddActivityScore {STAGE} 999', '!gm @30978 GMDigKeysSetLevel 2'], wait=4, port=26080)
    (root / 'gm_preconditions.txt').write_text(gm, encoding='utf-8')
    assert 'errCode=0' in gm
    until(lambda x: int(x[0]) == 1499)
    open_activity(STAGE)
    time.sleep(2)
    mark('真实跨过1500', '再挖合法中心格一铲；预期1499→1500、铲3816→3815。')
    value = real_dig(1500, 3815)
    mark('1500档刚达标', '实际积分1500、铲3815；到达1500上榜门槛。', 'ok')
    mark('首次领取永久普通版', '真实领取阶段603102；54007自动使用，预期皮肤40020204拥有且expire=-1。')
    value = claim(603102, 3)
    assert value[5] == 'True'
    mark('两档奖励均已领取', '七天54008×1、永久普通皮肤40020204 expire=-1，两个received标记均真。', 'ok')
    clear_reward_popups()
    open_activity(STAGE)
    time.sleep(3)
    result['status'] = 'CLAIM_FLOW_PASS_PENDING_SERVER_LOG_AND_UI_FIX'
    result['final_state'] = value
    mark('已领状态与独立榜入口', '功能到账通过；阶段页签与说明截断仍需修复后复验。', 'warn', '未完成重登、榜结算邮件与UI布局验收')
    time.sleep(3)
except Exception as exc:
    result['status'] = 'FAILED'
    result['error'] = repr(exc)
    if marker:
        mark('本轮验证中止', repr(exc), 'bug')
    raise
finally:
    print('RECORDER_STOP', rec.stop(), flush=True)
    (root / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    if marker:
        (root / 'steps.json').write_text(json.dumps(marker.steps, ensure_ascii=False, indent=2), encoding='utf-8')
    print('CASE_ROOT', root, flush=True)
