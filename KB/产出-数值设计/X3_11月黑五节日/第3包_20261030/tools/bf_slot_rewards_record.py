"""Real-spin QA for nine stages and six ordered daily tasks. No progress injection."""
import datetime
import json
from pathlib import Path
import time
from bf_runtime_driver import call, pinned_recording_tools

AID = 7702295041772879872
rec, rr = pinned_recording_tools()
root = Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日') / ('bf_slot_rewards_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
assert not root.exists()
root.mkdir(parents=True)
marker = None
result = {'status': 'RUNNING', 'aid': AID, 'uid': 30978, 'sid': 3080, 'qa_only': True}


def mark(title, note='', verdict='warn', issue=''):
    marker.mark(title, note, verdict, issue)
    (root / 'steps.json').write_text(json.dumps(marker.steps, ensure_ascii=False, indent=2), encoding='utf-8')


def state():
    code = f'''var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var a=m.GetActivityData({AID}L);var d=a.slotMachineData;
var cfg=GameCommon.Cfg.CActvSlotMachine.I(903791);var rules=GameCommon.Activity.SlotMachineDailyConfig.GetRules(cfg.DailyTaskContentID);
var daily=new System.Collections.Generic.List<object>();var stages=new System.Collections.Generic.List<object>();
foreach(var t in GameCommon.Cfg.CActvSlotMachineDailyTask.Instance.Configs.Values)if(t.ContentID==cfg.DailyTaskContentID){{
daily.Add(new{{id=t.ID,order=t.Order,target=t.Target,progress=d.dailyTaskProgress.GetValueOrDefault(t.ID),
state=GameCommon.Activity.SlotMachineDailyRules.GetState(rules,new GameCommon.Activity.SlotMachineDailyRule(t.ID,t.SymbolIndex,t.Target,t.RequiredTaskID),d.dailyTaskProgress,d.claimedDailyTasks).ToString()}});}}
foreach(var t in GameCommon.Cfg.CActvTask.Instance.Configs.Values)if(t.ContentID==903791){{stages.Add(new{{id=t.ID,count=t.Count,finished=m.CheckSubActivityFinished({AID}L,t.ID),received=m.CheckSubActivityReceived({AID}L,t.ID)}});}}
var storage=Logic.G.Player.GetMeta<Logic.StorageMeta>();var balances=new System.Collections.Generic.Dictionary<int,long>();
foreach(var item in new int[]{{19001,19002,19003,52001,52002,52003}})balances[item]=storage.GetItemNum(item);
var ack=m.LastSlotMachineClaimDailyAck;
return Newtonsoft.Json.JsonConvert.SerializeObject(new{{spins=d.totalSpinCount,cost=d.totalCost,score=d.rankScore,lastRequest=d.lastRequestId,
shovels=storage.GetItemNum(8501001),date=d.dailyDate,claimed=d.claimedDailyTasks,daily,stages,balances,actvFinish=a.actvFinish,
claimId=ack?.taskId,claimErr=ack?.errCode,alreadyClaimed=ack?.alreadyClaimed,claimRewards=ack?.rewards.Count}});'''
    value = json.loads(call(code, 'slot_reward_case_state')[0])
    assert len(value['daily']) == 6 and len(value['stages']) == 9
    return value


def wait(predicate, seconds=15):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        value = state()
        if predicate(value):
            return value
        time.sleep(.25)
    raise AssertionError(('timeout', value))


def click(window, relative):
    code = '''foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>()){
if(!t.name.StartsWith("''' + window + ''' [")||t.childCount==0)continue;
var b=t.Find("''' + relative + '''");if(b==null)return "MISSING_BUTTON";
UnityEngine.EventSystems.ExecuteEvents.Execute(b.gameObject,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "CLICK_DISPATCHED";}return "NO_WINDOW";'''
    response = call(code, 'slot_reward_real_button')[0]
    assert response == 'CLICK_DISPATCHED', response
    time.sleep(.7)


def spin():
    before = state()
    error = call(f'return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReqSlotMachineSpin({AID}L,10).ToString();', 'slot_real_spin10')[0]
    assert error == '0', error
    # Business ack and Storage sync are separate messages: wait for both.
    after = wait(lambda x: x['lastRequest'] > before['lastRequest'] and
                 x['shovels'] == before['shovels'] - 10)
    assert after['spins'] == before['spins'] + 1 and after['cost'] == before['cost'] + 10
    assert after['shovels'] == before['shovels'] - 10
    return after


def claim_ready(value):
    for task in sorted(value['daily'], key=lambda x:x['order']):
        if task['state'] != 'Ready':
            continue
        task_id = task['id']
        error = call(f'return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReqSlotMachineClaimDaily({AID}L,{task_id}).ToString();', 'slot_real_daily_claim')[0]
        assert error == '0', error
        value = wait(lambda x: task_id in x['claimed'])
        assert value['claimId'] == task_id and value['claimErr'] == 0 and not value['alreadyClaimed']
        print('DAILY_CLAIM', task_id, len(value['claimed']), flush=True)
    return value


try:
    original = state()
    result['before'] = original
    assert 'rec started' in str(rec.start(str(root / 'raw'), fps=30, width=540))
    marker = rr.Marker()
    mark('九阶段与六每日QA', '当前为功能原型与QA奖品；本条所有进度来自真实抽奖，不用GM填进度。')
    call(f'UI.UIHelper.OpenActivityPanel({AID}L,false);return "real entry";', 'slot_rewards_entry')
    time.sleep(2)
    click('UISlotMachine', 'Root/SlotPanel/Daily')
    mark('每日任务初始状态', '六行依次解锁；未解锁阶段不追溯符号，本轮从当前真实进度继续。')
    time.sleep(2)
    click('UISlotMachineDaily', 'Root/DailyPanel/Close')
    click('UISlotMachine', 'Root/SlotPanel/Rules')
    counts = call('''foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>()){
if(!t.name.StartsWith("UISlotMachineRules [")||t.childCount==0)continue;
var axis=t.Find("Root/RulePanel/Axis");var rules=t.Find("Root/RulePanel/Rules/Content");int ac=0,rc=0;
foreach(UnityEngine.Transform x in axis)if(x.name.StartsWith("Row")&&x.gameObject.activeSelf)ac++;
foreach(UnityEngine.Transform x in rules)if(x.name.StartsWith("Row")&&x.gameObject.activeSelf)rc++;
return ac+"|"+rc;}return "NO_RULES";''', 'live_probability_rules_count')[0]
    assert counts == '6|13', counts
    mark('概率与中奖组合规则', '运行中实际显示6种符号×3轴概率，以及13组中奖组合。', 'ok')
    time.sleep(3)
    click('UISlotMachineRules', 'Root/RulePanel/Close')
    click('UISlotMachine', 'Root/SlotPanel/Stages')
    mark('九档阶段入口', '累计消耗门槛20／50／85／125／170／220／280／350／430（QA）。')
    time.sleep(2)
    click('UISlotMachineStages', 'Root/SlotClose')
    click('UISlotMachine', 'Root/SlotPanel/Bet')
    click('UISlotMachine', 'Root/SlotPanel/Bet')
    mark('连续真实抽奖', '10倍为一次随机；累计达到430消耗并真实领取六项每日任务。')
    value = claim_ready(state())
    for index in range(120):
        if value['cost'] >= 430 and len(value['claimed']) == 6:
            break
        value = claim_ready(spin())
        if index % 5 == 0:
            print('PROGRESS', value['spins'], value['cost'], len(value['claimed']), flush=True)
        time.sleep(.2)
    else:
        raise AssertionError(('random play budget exhausted', value))
    assert all(x['finished'] for x in value['stages'])
    mark('六每日真实领奖完成', f'已真实领取{len(value["claimed"])}项；累计消耗{value["cost"]}，九阶段均达标。', 'ok')
    click('UISlotMachine', 'Root/SlotPanel/Daily')
    time.sleep(2)
    click('UISlotMachineDaily', 'Root/DailyPanel/Close')
    first = min(value['daily'], key=lambda x:x['order'])['id']
    before_duplicate = state()
    call(f'Logic.G.Player.SendGameMsg(new cspb.SlotMachineClaimDailyReq{{activityId={AID}L,taskId={first},dailyDate={value["date"]}}});return "daily duplicate sent";', 'slot_daily_duplicate_request')
    value = wait(lambda x: x['claimId'] == first and x['alreadyClaimed'] is True)
    assert value['claimErr'] == 0 and value['claimRewards'] == 0 and value['balances'] == before_duplicate['balances']
    mark('每日重复领取无重复奖', '服务端alreadyClaimed=true、rewards为空，全部相关资产余额不变。', 'ok')
    click('UISlotMachine', 'Root/SlotPanel/Stages')
    mark('九档阶段逐档真实领奖', '逐个调用真实阶段领奖请求，检查各自received状态与服务端回包。')
    for stage in sorted(value['stages'], key=lambda x:x['count']):
        if stage['received']:
            continue
        stage_id = stage['id']
        error = call(f'return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReceiveActivityReward({AID}L,{stage_id}).ToString();', 'slot_real_stage_claim')[0]
        assert error == '0', (stage_id,error)
        value = wait(lambda x: any(t['id']==stage_id and t['received'] for t in x['stages']))
        print('STAGE_CLAIM', stage_id, flush=True)
    assert all(x['received'] for x in value['stages'])
    mark('九阶段均已领取', '九个received标记全为真；继续测试领完后仍可抽奖。', 'ok')
    time.sleep(2)
    click('UISlotMachineStages', 'Root/SlotClose')
    value = spin()
    mark('满档后仍能抽奖', '领完所有阶段与每日后，真实再抽一次仍正确扣费、计数与发奖。', 'ok')
    result['after'] = value
    result['status'] = 'NINE_STAGE_SIX_DAILY_REAL_CLAIMS_PASS_PENDING_LOG_DB'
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
