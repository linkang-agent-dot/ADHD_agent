import json,sys,time,traceback
from pathlib import Path
import runtime_session2 as rs
sys.path.insert(0,str(rs.PREV))
import record_flow as f
ROOT=rs.ROOT
def run(code,name):return f.run(code,name)
def book(expected,label):
    value=run(f.w('UICardBookEntrance')+'return "book="+w.GetType().GetField("m_CurBookId",'+f.FLAGS+').GetValue(w)+" keep="+w.Data.KeepOriginalUI+" selected="+CardBook.CardMgr.Instance.GetSelectCardBookID();','assert-book-'+label)
    assert value==f'book={expected} keep=True selected={expected}',value
    assert not f.active('UICardBookFestival') and not f.active('UICardBookHandbook')
    if f.active('UICardBookSwitch'):f.click('UICardBookSwitch','CardRoot/CommonBottom/Return','dismiss-choice');time.sleep(.3)
    return value
def select(book_id):
    f.click('UICardBookEntrance','Content/ContTop/BtnSwitchRoot','open-switch');time.sleep(.6)
    code=f.w('UICardBookSwitch')+'var dict=(System.Collections.IDictionary)w.GetType().GetField("m_CardBookSwitchItemDic",'+f.FLAGS+').GetValue(w);UnityEngine.GameObject target=null;foreach(System.Collections.DictionaryEntry pair in dict){var item=(UI.UICardBookSwitchItem)pair.Value;if(item.m_CardBookId=='+str(book_id)+'){target=item.m_Go;break;}}'+f.CLICK
    run(code,'choose-'+str(book_id));time.sleep(.9)
def group_state(label):
    return run(f.w('UICardBook')+'return "group="+w.GetType().GetField("m_GroupCfgID",'+f.FLAGS+').GetValue(w)+" keep="+w.Data.KeepOriginalUI;','group-state-'+label)
if __name__=='__main__':
    assert f.active('UIPlayerInfo')
    frames=ROOT/'frames-final';assert not frames.exists()
    failure=None;results=[];f.shots=[]
    owner=json.loads(rs.sr.OWNER.read_text(encoding='utf-8'));owner['recording']=True;rs.sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
    try:
        assert 'rec started' in str(f.rec.start(str(frames),fps=20,width=720));f.marker=f.rr.Marker()
        f.mark('玩家信息_海域藏品','本次验证：原页里选黑五也保持原界面')
        f.click('UIPlayerInfo','Root/BgDown/BtnGroup/Btn_CardBook','entry');time.sleep(1)
        results.append({'ordinary':book(1081001,'ordinary')});f.mark('普通册_原主书架','1081001；仍是藏品宝箱/互赠/回收三按钮')
        f.group_click('UICardBookEntrance','ordinary');results.append({'ordinary_card':f.detail_card('UICardBook',0,'普通册_原详情首卡')})
        f.click('UICardBook','Content/Bg/return','ordinary-back');time.sleep(.4)
        select(1081002);results.append({'festival_original':book(1081002,'blackfriday')})
        title=run(f.w('UICardBookEntrance')+'var txt=(UnityEngine.UI.Text)w.GetType().GetField("m_TitleText",'+f.FLAGS+').GetValue(w);return "title="+txt.text+" font="+txt.fontSize+" width="+txt.rectTransform.rect.width;','blackfriday-title')
        results.append({'title':title});f.mark('原页选黑五_仍是原主书架','1081002黑五六章；没有进入节日新页或手册')
        f.group_click('UICardBookEntrance','blackfriday');assert f.active('UICardBook');assert not f.active('UICardBookHandbook')
        first=group_state('first');results.append({'blackfriday_first_group':first});f.mark('黑五第一章_原卡册详情',first)
        results.append({'first_card':f.detail_card('UICardBook',0,'黑五_第1张卡详情')});results.append({'second_card':f.detail_card('UICardBook',1,'黑五_第2张卡详情')})
        for index in range(1,6):
            f.click('UICardBook','Content/Bg/MiniGame_Bg_book2/TurnPage/right','next-'+str(index));time.sleep(.6)
            state=group_state(str(index+1));assert state!=first
            results.append({'chapter':index+1,'state':state});f.mark('黑五第'+str(index+1)+'章_仍原详情',state)
        results.append({'last_card':f.detail_card('UICardBook',0,'黑五末章_首卡详情')})
        f.click('UICardBook','Content/Bg/return','black-back');time.sleep(.4);book(1081002,'after-detail')
        f.click('UICardBookEntrance','Content/BottomUI/Buttons/Btn3','open-card-holder');time.sleep(.8);assert f.active('UICardBookCardHolder')
        packs=run(f.w('UICardBookCardHolder')+'var list=(System.Collections.IEnumerable)w.GetType().GetField("m_itemDataList",'+f.FLAGS+').GetValue(w);var sb=new System.Text.StringBuilder();foreach(cspb.ItemData item in list)sb.Append(item.cfgID+",");return sb.ToString();','pack-list')
        assert '230012' in packs and '230003' not in packs,packs
        results.append({'packs':packs});f.mark('黑五_原卡包页','当前黑五卡包列表；只浏览，不开包')
        f.click('UICardBookCardHolder','Content/PublicBg/Common_btn_PageTab1/Return','holder-back');time.sleep(.4)
        f.click('UICardBookEntrance','Content/BottomUI/Buttons/Btn1','open-recycle');time.sleep(.8);assert f.active('UICardBookRecycleMain')
        coin=run('return CardBook.CardMgr.Instance.RecycleCoinItemId;','coin');assert coin==230015,coin
        results.append({'recycle_coin':coin});f.mark('黑五_原回收页','原回收界面，货币230015；不选择或回收卡牌')
        f.click('UICardBookRecycleMain','CentreOther/BottomUI/Return','recycle-back');time.sleep(.4)
        select(1081001);book(1081001,'switch-back');f.mark('切回普通册_仍是原页','两本册可在同一原主书架切换')
        select(1081002);book(1081002,'before-exit')
        f.click('UICardBookEntrance','Content/BottomUI/Return','exit-book');time.sleep(.4)
        if not f.active('UIPlayerInfo'):run('UI.WndMgr.Show<UI.UIPlayerInfo>(new UI.UIPlayerInfoData{PlayerID=Logic.G.PlayerID});return "own profile";','profile-again');time.sleep(.7)
        f.click('UIPlayerInfo','Root/BgDown/BtnGroup/Btn_CardBook','entry-again');time.sleep(.8)
        results.append({'reentry':book(1081001,'reentry')});f.mark('重进海域藏品_仍是原页','上次选黑五，重新进入仍保留原入口')
        time.sleep(1)
    except BaseException:
        failure=traceback.format_exc();print(failure,flush=True)
        if hasattr(f,'marker') and f.marker:f.marker.mark('验证中断',failure.splitlines()[-1],verdict='bug')
    finally:
        f.rec.stop();owner=json.loads(rs.sr.OWNER.read_text(encoding='utf-8'));owner['recording']=False;rs.sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
        rs.save('flow-results.json',{'passed':failure is None,'results':results,'failure':failure});rs.save('steps-raw.json',f.marker.steps)
    print(f.rec.build(str(frames),str(ROOT/'raw.mp4')),flush=True)
    print(f.rr.compose(str(ROOT/'raw.mp4'),f.marker.steps,str(ROOT/'海域藏品选黑五_原界面完整链_实机.mp4'),title='海域藏品选黑五仍走原界面',rules=['从实际海域按钮/切册列表/章节卡位操作','黑五数据保持；旧主书架与旧详情','未拥有态为加号；只浏览不交易']),flush=True)
    assert failure is None,failure
