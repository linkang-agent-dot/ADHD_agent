"""Real local slot spin/multiplier/replay/re-login acceptance; QA assets only."""
import datetime
import json
from pathlib import Path
import time
from bf_runtime_driver import call, pinned_recording_tools

AID = 7702295041772879872
root = Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日') / ('bf_slot_spin_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
assert not root.exists()
root.mkdir(parents=True)
rec, rr = pinned_recording_tools()
marker = None
result = {'status': 'RUNNING', 'aid': AID, 'uid': 30978, 'sid': 3080, 'qa_only': True}


def mark(title, note='', verdict='warn', issue=''):
    marker.mark(title, note, verdict, issue)
    (root / 'steps.json').write_text(json.dumps(marker.steps, ensure_ascii=False, indent=2), encoding='utf-8')


def state():
    code = f'''if(Logic.G.PlayerID!=30978||!Logic.GameApp.I.CompletedPlayerCreated||!Network.NetManager.Instance.IsConnected)return "LOGIN_PENDING";
var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var d=m.GetSlotMachineData({AID}L);if(d==null)return "NO_SLOT_DATA";
var storage=Logic.G.Player.GetMeta<Logic.StorageMeta>();var balances=new System.Collections.Generic.Dictionary<int,long>();
var groups=new System.Collections.Generic.HashSet<int>();
foreach(var row in GameCommon.Cfg.CActvSlotMachineReward.Instance.Configs.Values)if(row.Group==903791)groups.Add(row.RewardID);
foreach(var group in groups)foreach(var item in GameCommon.Endow.EndowHelper.GetPreviewEndowItems(group,true))balances[(int)item.itemID]=storage.GetItemNum((int)item.itemID);
return Newtonsoft.Json.JsonConvert.SerializeObject(new{{shovels=storage.GetItemNum(8501001),spins=d.totalSpinCount,cost=d.totalCost,score=d.rankScore,lastRequest=d.lastRequestId,
multiplier=d.lastMultiplier,symbols=d.lastSymbols,progress=d.dailyTaskProgress,claimed=d.claimedDailyTasks,date=d.dailyDate,ack=m.LastSlotMachineSpinAck?.errCode,balances}});'''
    value = call(code, 'slot_spin_state')[0]
    return value if value in ('LOGIN_PENDING', 'NO_SLOT_DATA') else json.loads(value)


def click(relative):
    code = '''foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>()){
if(!t.name.StartsWith("UISlotMachine [")||t.childCount==0)continue;
var b=t.Find("''' + relative + '''");if(b==null)return "MISSING_BUTTON";
UnityEngine.EventSystems.ExecuteEvents.Execute(b.gameObject,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "CLICK_DISPATCHED";}return "NO_SLOT_UI";'''
    assert call(code, 'slot_button_click')[0] == 'CLICK_DISPATCHED'


def wait_state(predicate, timeout=15):
    deadline = time.monotonic() + timeout
    value = 'NO_READ_YET'
    while time.monotonic() < deadline:
        try:
            value = state()
        except OSError:
            # Only this read is retried. A previous mutation is never resent.
            time.sleep(.8)
            continue
        if isinstance(value, dict) and predicate(value):
            return value
        time.sleep(.4)
    raise AssertionError(('state timeout', value))


def spin(bet):
    before = state()
    click('Root/SlotPanel/Spin')
    after = wait_state(lambda x: x['lastRequest'] > before['lastRequest'])
    assert after['ack'] == 0, after
    assert after['spins'] == before['spins'] + 1
    assert after['cost'] == before['cost'] + bet
    assert after['shovels'] == before['shovels'] - bet
    assert after['multiplier'] == bet
    print('REAL_SPIN', bet, after, flush=True)
    time.sleep(1.3)
    return after


try:
    original = state()
    assert isinstance(original, dict) and original['spins'] >= 0 and original['cost'] >= 0, original
    result['before'] = original
    assert 'rec started' in str(rec.start(str(root / 'raw'), fps=30, width=540))
    marker = rr.Marker()
    mark('老虎机QA功能原型', '活动903791；本条只验功能。界面包装与正式星璃奖项映射仍待完成。')
    call(f'UI.UIHelper.OpenActivityPanel({AID}L,false);return "real slot entry";', 'slot_real_entry')
    time.sleep(2)
    mark('真实点击1倍抽奖', '发真实Spin请求，等服务端结果、扣费、发奖和停轴。')
    first = spin(1)
    mark('1倍结果已确认', '只记1次抽奖、扣1铲；实际奖品与服务端结果同步显示。', 'ok')
    mark('同一请求ID重发', '向服务端再发刚才同一requestId与倍率；预期不再扣费、不再发奖。')
    call(f'Logic.G.Player.SendGameMsg(new cspb.SlotMachineSpinReq{{activityId={AID}L,requestId={first["lastRequest"]}L,multiplier=1}});return "exact retry sent";', 'exact_spin_request_replay')
    time.sleep(1)
    replay = state()
    for field in ['shovels', 'spins', 'cost', 'lastRequest', 'score', 'balances', 'progress']:
        assert replay[field] == first[field], (field, first, replay)
    assert replay['ack'] == 0
    mark('重复请求未重复扣发', '扣费、抽奖次数、积分及全部奖池资产余额均未再变化。', 'ok')
    mark('5倍与10倍', '点击真实倍率按钮；各为一次随机，消耗分别5／10。')
    click('Root/SlotPanel/Bet')
    five = spin(5)
    click('Root/SlotPanel/Bet')
    ten = spin(10)
    assert ten['cost'] == original['cost'] + 16 and ten['spins'] == original['spins'] + 3
    result['confirmed_before_relogin'] = ten
    mark('三档倍率通过', '本轮新增3次抽奖、扣16铲；1／5／10倍率各只随机一次。', 'ok')
    mark('真实断开重登', '经Disconnect和StartupAsync重新登录，核查requestId、次数、消耗、积分及每日计数。')
    try:
        call('Network.ReconnectedManager.Instance.NeedAutoReconnect=false;Network.NetManager.Instance.Disconnect("BlackFridaySlotQARelogin");Logic.GameApp.I.OnLoseServer();var r=Logic.GameApp.I.StartupAsync();return "real re-login started";', 'slot_real_relogin')
    except OSError as exc:
        # The mutation may have run before the bridge socket closed. Never resend it.
        result['relogin_transport_ack'] = repr(exc)
        mark('重登指令回执中断', '不重复发送；继续以只读状态和新LoginReq/Ack确认是否已执行。')
    restored = wait_state(lambda x: True, timeout=90)
    for field in ['shovels', 'spins', 'cost', 'lastRequest', 'score', 'balances', 'progress', 'claimed', 'date', 'symbols']:
        assert restored[field] == ten[field], ('re-login changed', field, ten, restored)
    mark('重登状态保留', f'累计抽奖{restored["spins"]}次／消耗{restored["cost"]}；上次请求ID、结果、积分、每日进度与资产均保留。', 'warn', '同期LoginReq/Ack与Mongo落盘待复核')
    call('UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UIActvSevenLogin");UI.WndMgr.Hide("UIGameScore");return "known login popups closed";', 'close_known_slot_login_popups')
    time.sleep(1)
    call(f'UI.UIHelper.OpenActivityPanel({AID}L,false);return "slot reopened";', 'slot_reopen_after_login')
    time.sleep(3)
    result['status'] = 'SPIN_MULTIPLIER_REPLAY_RELOGIN_PASS_PENDING_LOG_DB'
    result['before'], result['after'] = original, restored
    mark('本条功能链完成', '抽奖、倍率、防重复、重登已核；9阶段与6每日领奖单独继续验证。', 'ok')
    time.sleep(2)
except Exception as exc:
    result['status'], result['error'] = 'FAILED', repr(exc)
    if marker:
        mark('验证未通过', repr(exc), 'bug')
    raise
finally:
    print('STOP', rec.stop(), flush=True)
    (root / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print('CASE_ROOT', root, flush=True)
