"""Record the corrected rank template, actual rank entry and real client re-login."""
import datetime
import json
from pathlib import Path
import time
from bf_runtime_driver import call, pinned_recording_tools

rec, rr = pinned_recording_tools()
root = Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日') / ('bf_rank_relogin_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
assert not root.exists()
root.mkdir(parents=True)
marker = None
result = {'status': 'RUNNING', 'sid': 3080, 'uid': 30978, 'activity': 7702295024593010688, 'qa_only': True}


def mark(title, note='', verdict='warn', issue=''):
    marker.mark(title, note, verdict, issue)
    (root / 'steps.json').write_text(json.dumps(marker.steps, ensure_ascii=False, indent=2), encoding='utf-8')


def state():
    return call('''if(Logic.G.PlayerID!=30978||!Logic.GameApp.I.CompletedPlayerCreated||!Network.NetManager.Instance.IsConnected)return "LOGIN_PENDING";
var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetActivityData(7702295024593010688L);if(a==null)return "NO_ACTIVITY";
var m=Logic.G.Player.GetMeta<Logic.MechaMeta>();
return "score="+a.progressScore+"|received500="+a.finishSubItems[603101].received+"|received1500="+a.finishSubItems[603102].received+
"|normalOwned="+m.IsUnlockSkin(40020204)+"|expire="+m.GetSkinExpireTime(40020204)+"|override=["+GameCommon.Cfg.CActvOnline.I(106031).UIOverride+"]";''', 'rank_relogin_state')[0]


EXPECTED = 'score=1500|received500=True|received1500=True|normalOwned=True|expire=-1|override=[]'
try:
    assert state() == EXPECTED
    assert 'rec started' in str(rec.start(str(root / 'raw'), fps=30, width=540))
    marker = rr.Marker()
    mark('使用套装排行榜模板', '参考106030星际争霸；当前海妖106031已走UIActvScoreTemplate。500／1500为QA档位。')
    call('UI.UIHelper.OpenActivityPanel(7702295024593010688L,false);return "real entry";', 'open_correct_rank_entry')
    time.sleep(3)
    mark('阶段列表与当前名次', '积分1500；两档真实领奖已完成；七天普通版＋永久普通版，当前排名1。', 'ok')
    time.sleep(3)
    mark('点击世界排名', '走当前页面ActvRank/BtnRank的实际点击回调，展示真实榜单。')
    clicked = call('''foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>()){
if(!t.name.StartsWith("UIActvScoreTemplate")||t.childCount==0)continue;
var b=t.Find("Root/Animation/Top/ActvRank/BtnRank");if(b==null)return "MISSING_BUTTON";
UnityEngine.EventSystems.ExecuteEvents.Execute(b.gameObject,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "CLICK_DISPATCHED";}return "NO_PAGE";''', 'rank_button_actual_click')[0]
    assert clicked == 'CLICK_DISPATCHED', clicked
    time.sleep(3)
    window = call('''var r=UnityEngine.GameObject.Find("UIRoot").transform;var s="";for(int i=0;i<r.childCount;i++){var n=r.GetChild(i).name;if(n.StartsWith("UIWorldTrendRank"))s+=n;}return s;''', 'rank_window_visible')[0]
    assert 'Shown_HasFocus' in window, window
    mark('真实榜单已显示', '榜入口可用；具体名次、奖励分段与前20特效版规则以同次服务端数据复核。', 'ok')
    time.sleep(5)
    call('UI.WndMgr.Hide("UIWorldTrendRank");return "rank closed";', 'close_rank_window')
    time.sleep(2)
    mark('真实断开并重新登录', '走客户端原有Disconnect与GameApp.StartupAsync，不改积分、领奖状态或皮肤缓存。')
    call('''Network.ReconnectedManager.Instance.NeedAutoReconnect=false;
Network.NetManager.Instance.Disconnect("BlackFridayQARelogin");Logic.GameApp.I.OnLoseServer();
var request=Logic.GameApp.I.StartupAsync();return "REAL_LOGIN_FLOW_STARTED";''', 'real_client_relogin_start')
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        time.sleep(1.5)
        value = state()
        print(value, flush=True)
        if value == EXPECTED:
            break
    else:
        raise AssertionError(('relogin timeout', value))
    mark('重登后状态保留', '新登录后积分1500、两received为真、普通永久皮肤拥有且expire=-1。', 'warn', '新LoginReq/Ack与持久化记录待同期日志复核')
    call('''UI.WndMgr.ClearPushes();var r=UnityEngine.GameObject.Find("UIRoot").transform;var names=new System.Collections.Generic.List<string>();
for(int i=0;i<r.childCount;i++){var n=r.GetChild(i).name;if(n.Contains("Shown")&&(n.StartsWith("UIPackCommonPop")||n.StartsWith("UIActvSevenLogin")||n.StartsWith("UIGameScore")))names.Add(n.Split(' ')[0]);}
foreach(var n in names)UI.WndMgr.Hide(n);return string.Join(",",names);''', 'close_known_login_presentations')
    time.sleep(2)
    call('UI.UIHelper.OpenActivityPanel(7702295024593010688L,false);return "reopen real entry";', 'reopen_after_real_login')
    time.sleep(4)
    result['status'] = 'CORRECT_RANK_UI_AND_RELOGIN_STATE_PASS_PENDING_LOG_AUDIT'
    result['final_state'] = state()
    mark('重登后再进排行榜活动', '保留阶段已领状态并可继续进入排行榜；榜结算邮件另验。', 'warn', '本条不覆盖榜结算邮件与七天到期')
    time.sleep(3)
except Exception as exc:
    result['status'] = 'FAILED'
    result['error'] = repr(exc)
    if marker:
        mark('未通过项', repr(exc), 'bug')
    raise
finally:
    print('STOP', rec.stop(), flush=True)
    (root / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print('CASE_ROOT', root, flush=True)
