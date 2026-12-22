"""Show all claimed daily/stage rows after actual login, including list scrolling."""
import datetime
import json
from pathlib import Path
import time
from bf_runtime_driver import call, pinned_recording_tools

rec, review = pinned_recording_tools()
root=Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日')/('bf_slot_claimed_ui_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
root.mkdir()
marker=None
result={'sid':3080,'uid':30978,'aid':7702295041772879872,'status':'RUNNING','qa_only':True}


def mark(title,note,verdict='warn'):
    marker.mark(title,note,verdict)
    (root/'steps.json').write_text(json.dumps(marker.steps,ensure_ascii=False,indent=2),encoding='utf-8')


def click(window,path):
    value=call('''foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>()){
if(!t.name.StartsWith("'''+window+''' [")||t.childCount==0)continue;var b=t.Find("'''+path+'''");if(b==null)return "missing";
UnityEngine.EventSystems.ExecuteEvents.Execute(b.gameObject,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "clicked";}return "no window";''','slot_claimed_ui_click')[0]
    assert value=='clicked',value
    time.sleep(1)


try:
    call('UI.WndMgr.Hide("UISlotMachineStages");UI.WndMgr.Hide("UISlotMachineDaily");return "close prior test pages";', 'slot_claimed_ui_prepare')
    assert 'rec started' in rec.start(str(root/'raw'),fps=30,width=540)
    marker=review.Marker()
    mark('重登后的已领状态复核','数据库已确认九阶段、六每日已领；本条补足列表的实际画面。')
    call('UI.UIHelper.OpenActivityPanel(7702295041772879872L,false);return "actual entry";','slot_claimed_ui_open')
    time.sleep(2)
    click('UISlotMachine','Root/SlotPanel/Daily')
    mark('六每日均已领取','同次新登录取得的服务端状态，检查六行按钮与进度。')
    time.sleep(4)
    click('UISlotMachineDaily','Root/DailyPanel/Close')
    click('UISlotMachine','Root/SlotPanel/Stages')
    mark('阶段列表上半段','检查已领奖按钮；然后滚动到最后430档。')
    time.sleep(3)
    response=call('''foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>()){
if(!t.name.StartsWith("UISlotMachineStages [")||t.childCount==0)continue;
foreach(var scroll in t.GetComponentsInChildren<UnityEngine.UI.LoopVerticalScrollRect>(true))if(scroll.totalCount==9){scroll.ScrollToCellWithinTime(8,0.5f);return "scrolled to last row";}return "no nine-row loop";}return "no window";''','slot_claimed_ui_scroll')[0]
    assert response=='scrolled to last row',response
    mark('阶段列表下半段','确认220／280／350／430档也显示已领取；无领奖弹窗遮挡。')
    time.sleep(4)
    click('UISlotMachineStages','Root/SlotClose')
    mark('返回老虎机主界面','完整业务已验；当前蓝色按钮、旧酒馆包装与QA奖品仍待正式制作。')
    time.sleep(2)
    result['status']='CAPTURED_PENDING_VISUAL_REVIEW'
except Exception as exc:
    result.update(status='FAILED',error=repr(exc))
    if marker:mark('未通过项',repr(exc),'bug')
    raise
finally:
    print(rec.stop(),flush=True)
    (root/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('CASE_ROOT',root,flush=True)
