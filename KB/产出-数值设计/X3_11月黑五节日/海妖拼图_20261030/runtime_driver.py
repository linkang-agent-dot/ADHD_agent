"""真实游戏入口/请求驱动验收；GM只造前置，领奖不直接改余额。

录屏过程帧默认写D盘。每次命令有唯一幂等标记，防桥重试重复发资源。
"""
from pathlib import Path
import argparse,json,sys,time,uuid
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as shot
import x3_game_rec as rec

CASE=Path(__file__).parent
OUT=Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030')
OUT.mkdir(parents=True,exist_ok=True)
LOG=CASE/'runtime_evidence.jsonl'
def call(label,code,mutation=False):
    if mutation:
        token='siren_puzzle_'+uuid.uuid4().hex
        code='var dom=System.AppDomain.CurrentDomain;var old=dom.GetData("'+token+'");if(old!=null)return old;string Run(){'+code+'}var result=Run();dom.SetData("'+token+'",result);return result;'
    result,raw=shot.call(code)
    if result is None:raise RuntimeError(raw)
    row={'time':time.strftime('%Y-%m-%d %H:%M:%S'),'action':label,'result':result}
    with LOG.open('a',encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
    print(json.dumps(row,ensure_ascii=False));return result

def gm(cmd):return call('GM '+cmd,'GMDebug.GMDebug.Instance.DispatchGM('+json.dumps(cmd)+');return "sent";',True)
def state():
    return call('state','var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var s=Logic.G.Player.GetMeta<Logic.StorageMeta>();var m=Logic.G.Player.GetMeta<Logic.MemorialCardMeta>();return "sid="+Logic.G.ServerID+";pid="+Logic.G.PlayerID+";host="+string.Join(",",a.GetActivityIdsByCfgID(108502))+";puzzle="+string.Join(",",a.GetActivityIdsByCfgID(101845))+";shovels="+s.GetItemNum(8501001)+";diamonds="+s.GetItemNum(1002)+";tokens="+s.GetItemNum(52003)+";cardItems="+s.GetItemNum(180111)+";card="+UI.SamiraMemorialCardRuntimeProbe.GetState(111);')
def own_id():
    r=call('puzzle_instance','return string.Join(",",Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetActivityIdsByCfgID(101845));')
    ids=[int(x) for x in r.split(',') if x];assert len(ids)==1,ids;return ids[0]
def click_path(path):
    return call('click '+path,'var t=UnityEngine.GameObject.Find('+json.dumps(path)+');if(t==null)return "NOT_FOUND";UnityEngine.EventSystems.ExecuteEvents.Execute(t,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "clicked";',True)
def screenshot(name):
    target=OUT/(time.strftime('%H%M%S')+'_'+name+'.png');shot.shot(str(target));print(target);return target
def claim_task(task):
    iid=own_id();return call('claim_task '+str(task),f'return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReceiveActivityReward({iid}L,{task}).ToString();',True)
def claim_stage(stage):
    iid=own_id();return call('claim_stage '+str(stage),f'return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReceiveActivityProgressReward({iid}L,{stage}).ToString();',True)

ap=argparse.ArgumentParser();ap.add_argument('action');ap.add_argument('args',nargs='*');a=ap.parse_args()
if a.action=='state':state()
elif a.action=='cs':call('custom_read',a.args[0])
elif a.action=='gm':gm(' '.join(a.args))
elif a.action=='open':
    iid=own_id();print(shot.open_actv(iid));time.sleep(2);screenshot('puzzle_open')
elif a.action=='shot':screenshot(a.args[0])
elif a.action=='click':click_path(a.args[0])
elif a.action=='claim':claim_task(int(a.args[0]));time.sleep(1);state()
elif a.action=='stage':claim_stage(int(a.args[0]));time.sleep(1);state()
elif a.action=='prefill':
    iid=own_id()
    for task in range(11600,11625):gm(f'GMAddSubActivityProgress {iid} {task} 99999 true');time.sleep(.3)
elif a.action=='fast':
    iid=own_id();state();call('fast_finish '+a.args[0],f'return Logic.G.Player.GetMeta<Logic.ActivityMeta>().FastFinishActivityPuzzleSquare({iid}L,{int(a.args[0])}).ToString();',True);time.sleep(1);state()
elif a.action=='card':
    call('open_card111','return UI.SamiraMemorialCardRuntimeProbe.Open(111);',True);time.sleep(1);screenshot('card111')
elif a.action=='upgrade':
    call('upgrade_card111','return UI.SamiraMemorialCardRuntimeProbe.UpgradeOnce(111);',True);time.sleep(1);state()
elif a.action=='card_action':
    allowed=['ClickSecondFace','ClickDynamic','ClickMemory1','ClickMemory2','ClickUnlockLater','ClickDialogueMask']
    assert a.args[0] in allowed
    call(a.args[0],f'return UI.SamiraMemorialCardRuntimeProbe.{a.args[0]}();',True);time.sleep(1)
elif a.action=='record_start':
    folder=OUT/('rec_'+time.strftime('%Y%m%d_%H%M%S'));assert not folder.exists()
    print(rec.start(str(folder),fps=30,width=720));(CASE/'active_recording.json').write_text(json.dumps({'folder':str(folder)}),encoding='utf-8')
elif a.action=='record_stop':
    print(rec.stop());d=json.loads((CASE/'active_recording.json').read_text(encoding='utf-8'));folder=Path(d['folder']);video=OUT/(folder.name+'.mp4');print(rec.build(str(folder),str(video)));print(video)
else:raise SystemExit('Unknown action')
