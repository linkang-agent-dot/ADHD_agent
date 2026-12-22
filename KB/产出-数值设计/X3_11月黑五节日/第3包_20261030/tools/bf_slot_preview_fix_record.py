"""Fresh compiled-code regression for preview lifecycle; never rebuild UI by reflection."""
import datetime
import json
from pathlib import Path
import time
from bf_runtime_driver import call,pinned_recording_tools

rec,review=pinned_recording_tools()
root=Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日')/('bf_slot_preview_fix_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
root.mkdir()
marker=None
result={'status':'RUNNING','sid':3080,'uid':30978,'aid':7702295041772879872,'qa_only':True,
        'source_sha256':'57a3a062fc4696a328aebb8daf8958904e3c48bb82ffdfb901c5b9f84e55f467','views':{}}


def snapshot():
    raw=call('''if(Logic.G.PlayerID!=30978||!Logic.GameApp.I.CompletedPlayerCreated||!Network.NetManager.Instance.IsConnected)return "LOGIN_PENDING";
var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var a=m.GetActivityData(7702295041772879872L);var d=a.slotMachineData;
var flags=new System.Collections.Generic.List<bool>();for(int id=90379101;id<=90379109;id++)flags.Add(m.CheckSubActivityReceived(a.activityId,id));
var count=-1;foreach(var t in UnityEngine.GameObject.Find("UIRoot").GetComponentsInChildren<UnityEngine.Transform>(true)){
if(!t.name.StartsWith("UISlotMachine [")||t.childCount==0)continue;var p=t.Find("Root/SlotPanel/Preview/Content");count=0;foreach(UnityEngine.Transform c in p)if(c.gameObject.activeInHierarchy)count++;}
return Newtonsoft.Json.JsonConvert.SerializeObject(new{previewCount=count,spins=d.totalSpinCount,cost=d.totalCost,claimed=d.claimedDailyTasks.Count,stages=flags});''','preview_fix_runtime_snapshot')[0]
    return raw if raw=='LOGIN_PENDING' else json.loads(raw)


def mark(title,note,verdict='warn'):
    marker.mark(title,note,verdict)
    (root/'steps.json').write_text(json.dumps(marker.steps,ensure_ascii=False,indent=2),encoding='utf-8')


def capture(view,title):
    state=snapshot()
    assert state['previewCount']==5,state
    assert state['spins']==47 and state['cost']==442 and state['claimed']==6 and all(state['stages']),state
    mark(title,'五项奖品图标和名称均保留；仅验证预览生命周期，正式星璃奖项映射与整体包装仍待完成。','ok')
    result['views'][view]={'t':marker.steps[-1]['t']+.8,'state':state}
    time.sleep(2)


def click(window,path):
    value=call('''foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>()){
if(!t.name.StartsWith("'''+window+''' [")||t.childCount==0)continue;var b=t.Find("'''+path+'''");if(b==null)return "missing";
UnityEngine.EventSystems.ExecuteEvents.Execute(b.gameObject,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "clicked";}return "no window";''','preview_fix_real_ui_click')[0]
    assert value=='clicked',value
    time.sleep(.8)


def close_presentations():
    call('UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UIActvSevenLogin");UI.WndMgr.Hide("UIGameScore");return "known login presentations closed";','preview_fix_close_presentations')


def open_activity():
    call('UI.UIHelper.OpenActivityPanel(7702295041772879872L,false);return "actual activity entry";','preview_fix_actual_entry')
    time.sleep(2)


try:
    close_presentations()
    assert 'rec started' in rec.start(str(root/'raw'),fps=30,width=540)
    marker=review.Marker()
    mark('新编译版本与冷重启后回归','本地Game/Map新进程；实际登录30978/3080，47次/442消耗及15项已领从数据库恢复。')
    open_activity();capture('initial','初次进入：五项预览完整')
    click('UISlotMachine','Root/SlotPanel/Daily');time.sleep(1)
    click('UISlotMachineDaily','Root/DailyPanel/Close');capture('daily_return','每日任务返回：五项预览保留')
    click('UISlotMachine','Root/SlotPanel/Stages');time.sleep(1)
    click('UISlotMachineStages','Root/SlotClose');capture('stages_return','阶段奖励返回：五项预览保留')
    mark('关闭活动中心再从真实入口重开','原缺陷稳定复现路径：缓存子页不重建；此处不手动刷新预览。')
    call('UI.WndMgr.Hide("UIActvMainPanel");return "normal host hide";','preview_fix_host_hide');time.sleep(1)
    open_activity();capture('host_reopen','宿主重开：五项预览保留')
    mark('真实断开并重新登录','沿客户端登录生命周期重新建玩家，不改预览缓存、不改业务数据。')
    try:
        call('Network.ReconnectedManager.Instance.NeedAutoReconnect=false;Network.NetManager.Instance.Disconnect("BFPreviewLifecycleRegression");Logic.GameApp.I.OnLoseServer();var r=Logic.GameApp.I.StartupAsync();return "login requested";','preview_fix_real_relogin')
    except OSError:pass
    deadline=time.monotonic()+90
    while time.monotonic()<deadline:
        time.sleep(1.5)
        try:state=snapshot()
        except OSError:continue
        if state!='LOGIN_PENDING':break
    assert isinstance(state,dict),state
    close_presentations();open_activity();capture('relogin','重登后：五项预览完整且领奖状态保留')
    result['status']='FIVE_PREVIEW_LIFECYCLE_STATES_PASS_PENDING_VISUAL_REVIEW'
except Exception as exc:
    result.update(status='FAILED',error=repr(exc))
    if marker:mark('未通过项',repr(exc),'bug')
    raise
finally:
    print(rec.stop(),flush=True)
    (root/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('CASE_ROOT',root,flush=True)
