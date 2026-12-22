import json,sys,time,tempfile,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from session_runtime import ROOT,OWNER,call,save
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
import x3_game_rec as rec
import x3_review_rec as rr
ROOT.joinpath('tmp').mkdir(exist_ok=True);tempfile.tempdir=str(ROOT/'tmp')
FLAGS='System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic'
CLICK='if(target==null||!target.activeInHierarchy)return "ERROR inactive target";var pe=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);UnityEngine.EventSystems.ExecuteEvents.Execute(target,pe,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(target,pe,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(target,pe,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "clicked "+target.name;'
def w(name):return f'var w=UI.WndMgr.Get<UI.{name}>();if(w==null)return "ERROR missing {name}";var go=(UnityEngine.GameObject)w.GetType().GetProperty("GameObject",{FLAGS}).GetValue(w);if(!go.activeInHierarchy)return "ERROR hidden {name}";'
def run(code,name):return call(code,'flow-'+name)
def click(name,path,tag):return run(w(name)+'var target=go.transform.Find("'+path+'").gameObject;'+CLICK,tag)
def active(name):return run('var w=UI.WndMgr.Get<UI.'+name+'>();if(w==null)return false;var go=(UnityEngine.GameObject)w.GetType().GetProperty("GameObject",'+FLAGS+').GetValue(w);return go.activeInHierarchy;','active-'+name)
shots=[];results=[]
def shot(label):
    p=ROOT/'screens'/f'{len(shots)+1:02}_{label}.png';p.parent.mkdir(exist_ok=True)
    run('UnityEngine.ScreenCapture.CaptureScreenshot(@"'+str(p)+'");return "capture queued";','shot-'+label)
    for _ in range(35):
        if p.exists() and p.stat().st_size>10000:break
        time.sleep(.15)
    assert p.exists(),p
    shots.append({'label':label,'path':str(p),'t':round(time.time()-marker.t0,2)});save('screens.json',shots)
def mark(label,note):marker.mark(label,note);shot(label)
def check_entrance(label):
    result=run(w('UICardBookEntrance')+'return (int)w.GetType().GetField("m_CurBookId",'+FLAGS+').GetValue(w);','book-'+label)
    assert result==1081001,result
    assert not active('UICardBookFestival')
    if active('UICardBookSwitch'):
        click('UICardBookSwitch','CardRoot/CommonBottom/Return','dismiss-new-book-choice');time.sleep(.6)
    return result
def detail_card(name,index,label):
    if name=='UICardBookHandbook':
        code=w(name)+'var grid=go.transform.Find("Content/Page/GridViewport/Grid");int n=0;UnityEngine.GameObject target=null;foreach(UnityEngine.Transform slot in grid){if(slot.gameObject.activeInHierarchy){var c=slot.Find("Card");if(c!=null&&n++=='+str(index)+'){target=c.gameObject;break;}}}'+CLICK
    else:
        code=w(name)+'var cards=go.transform.Find("Content/Bg/MiniGame_Bg_book2/ScrollRect").GetComponentsInChildren<UI.MiniGameCardItem>(false);if(cards.Length<='+str(index)+')return "ERROR no original card";var target=cards['+str(index)+'].gameObject;'+CLICK
    run(code,'click-'+label);time.sleep(1)
    result=run(w('UIFirstGetCard')+'return "id="+w.Data.Data.CfgID+" num="+w.Data.Data.Num;','detail-'+label)
    assert isinstance(result,str) and result.startswith('id='),result
    results.append({'label':label,'result':result});mark(label,result+'；由原生卡位点击打开')
    click('UIFirstGetCard','Content/TFWImage','close-'+label);time.sleep(.4)
    return result
def group_click(name,label):
    run(w(name)+'var root=go.transform.Find("Content/Bg/MiniGame_Bg_book2/ScrollRectEntrance/ViewPort/Content");UnityEngine.GameObject target=null;foreach(UnityEngine.Transform t in root){if(t.gameObject.activeInHierarchy){target=t.gameObject;break;}}'+CLICK,'group-'+label);time.sleep(1.2)
def recorder_call(code):
    v=run(code,'recorder');return v,json.dumps(v)
rec.s.call=recorder_call

if __name__=='__main__':
    assert active('UIPlayerInfo'),'Prepare player info before recording'
    raw=ROOT/'frames-final';assert not raw.exists(),'Preserve prior takes; choose a fresh dir'
    marker=None;failure=None
    owner=json.loads(OWNER.read_text(encoding='utf-8'));owner['recording']=True;OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
    try:
        assert 'rec started' in str(rec.start(str(raw),fps=20,width=720));marker=rr.Marker()
        mark('玩家信息_海域藏品入口','从玩家信息的实际海域藏品按钮开始')
        click('UIPlayerInfo','Root/BgDown/BtnGroup/Btn_CardBook','sea-entry-first');time.sleep(1.4)
        check_entrance('first');mark('海域藏品_原大收藏家主书架','册1081001；底部藏品宝箱、互赠、回收')
        group_click('UICardBookEntrance','ordinary');assert active('UICardBook')
        mark('原卡册_章节详情','旧UICardBook；由原主书架点章节进入')
        detail_card('UICardBook',0,'原卡册_首卡详情')
        click('UICardBook','Content/Bg/return','ordinary-return');time.sleep(.6)
        check_entrance('after-detail');mark('原卡册_返回主书架','详情返回路径仍留原普通册')
        click('UICardBookEntrance','Content/ContTop/BtnSwitchRoot','switch-open');time.sleep(.9)
        assert active('UICardBookSwitch');mark('主动切册_选择节日册','通过实际切册列表，主动选1081002')
        code=w('UICardBookSwitch')+'var dict=(System.Collections.IDictionary)w.GetType().GetField("m_CardBookSwitchItemDic",'+FLAGS+').GetValue(w);UnityEngine.GameObject target=null;foreach(System.Collections.DictionaryEntry pair in dict){var item=(UI.UICardBookSwitchItem)pair.Value;if(item.m_CardBookId==1081002){target=item.m_Go;break;}}'+CLICK
        run(code,'choose-festival');time.sleep(1.4);assert active('UICardBookFestival')
        mark('节日册_原有独立界面','主动切册分流到UICardBookFestival，未塞进旧普通UI')
        group_click('UICardBookFestival','festival');assert active('UICardBookHandbook')
        mark('鉴赏家手册_普通页','节日册实际点章进入手册')
        normal0=detail_card('UICardBookHandbook',0,'普通页_第1张卡详情')
        normal1=detail_card('UICardBookHandbook',1,'普通页_第2张卡详情');assert normal0!=normal1
        click('UICardBookHandbook','Content/Page/BookTabs/TabBlack','black-tab');time.sleep(.6)
        mark('鉴赏家手册_黑金页','通过原黑金页签切换，不触发购买')
        black0=detail_card('UICardBookHandbook',0,'黑金页_第1张卡详情')
        black1=detail_card('UICardBookHandbook',1,'黑金页_第2张卡详情');assert black0!=black1
        # Close only the specific tested panels, then resume from the real player-info button.
        run('UI.WndMgr.Hide(typeof(UI.UICardBookHandbook));UI.WndMgr.Hide(typeof(UI.UICardBookFestival));return "closed tested festival panels";','close-festival-panels')
        time.sleep(.5)
        if not active('UIPlayerInfo'):
            run('UI.WndMgr.Show<UI.UIPlayerInfo>(new UI.UIPlayerInfoData{PlayerID=Logic.G.PlayerID});return "player info reopened";','reopen-player-info');time.sleep(1)
        mark('再次打开_玩家信息','之前主动选择过节日册，验证普通入口仍可用')
        click('UIPlayerInfo','Root/BgDown/BtnGroup/Btn_CardBook','sea-entry-second');time.sleep(1)
        check_entrance('second');mark('再次海域藏品_仍是原主书架','再次进入仍1081001，不会被上次选择的节日册带走')
        results.append({'label':'second_sea_entry','book':1081001});time.sleep(1)
    except BaseException:
        failure=traceback.format_exc();print(failure,flush=True)
        if marker:marker.mark('验证中断',failure.splitlines()[-1],verdict='bug',issue='保留原片，不将失败标通过')
    finally:
        try:rec.stop()
        finally:
            owner=json.loads(OWNER.read_text(encoding='utf-8'));owner['recording']=False;OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
            if marker:save('steps-raw.json',marker.steps)
            save('flow-results.json',{'passed':failure is None,'results':results,'failure':failure})
    print(rec.build(str(raw),str(ROOT/'raw.mp4')),flush=True)
    print(rr.compose(str(ROOT/'raw.mp4'),marker.steps,str(ROOT/'海域藏品原界面与手册点击_连续实机.mp4'),title='海域藏品原界面与手册点击实机验证',rules=['真实玩家信息按钮、切册列表和章节点击','原册首卡；普通/黑金首卡及另一张卡','不购买、不领奖、不提交许愿']),flush=True)
    assert failure is None,failure
