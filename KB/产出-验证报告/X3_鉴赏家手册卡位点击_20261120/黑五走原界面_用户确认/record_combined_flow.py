import json,sys,time,traceback
from pathlib import Path
import runtime_session3 as rs
sys.path.insert(0,str(rs.prev.PREV))
import record_flow as f
ROOT=rs.ROOT
def run(code,name):return f.run(code,name)
def book(expected,label):
    value=run(f.w('UICardBookEntrance')+'return "book="+w.GetType().GetField("m_CurBookId",'+f.FLAGS+').GetValue(w)+" keep="+w.Data.KeepOriginalUI+" selected="+CardBook.CardMgr.Instance.GetSelectCardBookID();','assert-'+label)
    assert value==f'book={expected} keep=True selected={expected}',value
    assert not f.active('UICardBookFestival') and not f.active('UICardBookHandbook')
    if f.active('UICardBookSwitch'):f.click('UICardBookSwitch','CardRoot/CommonBottom/Return','dismiss-new-book');time.sleep(.4)
    return value
def select(bookid):
    f.click('UICardBookEntrance','Content/ContTop/BtnSwitchRoot','switch');time.sleep(.6)
    run(f.w('UICardBookSwitch')+'var dic=(System.Collections.IDictionary)w.GetType().GetField("m_CardBookSwitchItemDic",'+f.FLAGS+').GetValue(w);UnityEngine.GameObject target=null;foreach(System.Collections.DictionaryEntry pair in dic){var item=(UI.UICardBookSwitchItem)pair.Value;if(item.m_CardBookId=='+str(bookid)+'){target=item.m_Go;break;}}'+f.CLICK,'select-'+str(bookid));time.sleep(.8)
def detail(index,label,expected):
    run(f.w('UICardBook')+'var cards=go.transform.Find("Content/Bg/MiniGame_Bg_book2/ScrollRect").GetComponentsInChildren<UI.MiniGameCardItem>(false);if(cards.Length<='+str(index)+')return "ERROR missing card slot";var slot=cards['+str(index)+'];if(slot.TriggerListener==null)return "ERROR missing serialized native trigger";var target=slot.TriggerListener.gameObject;'+f.CLICK,'card-'+label);time.sleep(.8)
    data=run(f.w('UIFirstGetCard')+'return "id="+w.Data.Data.CfgID+" num="+w.Data.Data.Num;','detail-'+label);assert data.startswith(f'id={expected} num='),data
    f.mark(label,data+'；由卡位原生绑定触发');f.click('UIFirstGetCard','Content/TFWImage','close-'+label);time.sleep(.4);return data
def group(label):return run(f.w('UICardBook')+'return (int)w.GetType().GetField("m_GroupCfgID",'+f.FLAGS+').GetValue(w);','group-'+label)
if __name__=='__main__':
    assert f.active('UIPlayerInfo');frames=ROOT/'frames-combined';assert not frames.exists();failure=None;results=[];f.shots=[];f.marker=None
    owner=json.loads(rs.sr.OWNER.read_text(encoding='utf-8'));owner['recording']=True;rs.sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
    try:
        assert 'rec started' in str(f.rec.start(str(frames),fps=20,width=720));f.marker=f.rr.Marker()
        f.mark('玩家信息_海域藏品入口','组合最终态：入口四文件 + 手册序列化绑定')
        f.click('UIPlayerInfo','Root/BgDown/BtnGroup/Btn_CardBook','enter-sea');time.sleep(.9)
        results.append({'ordinary':book(1081001,'ordinary')});f.mark('普通册_原主书架','实际海域按钮进入；底部原藏品宝箱/互赠/回收')
        f.group_click('UICardBookEntrance','ordinary');f.mark('普通册_原章节详情','原UICardBook，真实卡面、奖励与数量')
        results.append({'ordinary_card':detail(0,'普通册_原首卡详情',11231001)})
        f.click('UICardBook','Content/Bg/return','back-ordinary');time.sleep(.4)
        select(1081002);results.append({'blackfriday':book(1081002,'blackfriday')});f.mark('海域内选黑五_原主书架','1081002六章；标题单行，章节牌、大奖进度正常')
        f.group_click('UICardBookEntrance','blackfriday');assert group('first')==11071017;assert not f.active('UICardBookHandbook');f.mark('黑五_原UICardBook第一章','真实章11071017；卡面奖励进度保留黑五数据')
        results.append({'first_card':detail(0,'黑五_原详情首卡',11232601)});results.append({'second_card':detail(1,'黑五_原详情第二卡',11232602)})
        for i in range(1,6):
            f.click('UICardBook','Content/Bg/MiniGame_Bg_book2/TurnPage/right','chapter-'+str(i+1));time.sleep(.5);gid=group(str(i+1));assert gid==11071017+i,gid;results.append({'chapter':i+1,'group':gid});f.mark('黑五第'+str(i+1)+'章_原详情','原翻页按钮，实际组号'+str(gid))
        results.append({'last_card':detail(0,'黑五末章_原首卡详情',11233101)})
        f.click('UICardBook','Content/Bg/return','back-black');time.sleep(.4);book(1081002,'after-detail')
        f.click('UICardBookEntrance','Content/BottomUI/Buttons/Btn3','card-packs');time.sleep(.6);assert f.active('UICardBookCardHolder')
        packs=run(f.w('UICardBookCardHolder')+'var list=(System.Collections.IEnumerable)w.GetType().GetField("m_itemDataList",'+f.FLAGS+').GetValue(w);var sb=new System.Text.StringBuilder();foreach(cspb.ItemData item in list)sb.Append(item.cfgID+",");return sb.ToString();','packs');assert '230012' in packs and '230003' not in packs,packs;results.append({'packs':packs});f.mark('黑五_原卡包页','列表按当前黑五册；仅浏览，不开包')
        f.click('UICardBookCardHolder','Content/PublicBg/Common_btn_PageTab1/Return','back-packs');time.sleep(.4)
        f.click('UICardBookEntrance','Content/BottomUI/Buttons/Btn1','recycle');time.sleep(.6);assert f.active('UICardBookRecycleMain');coin=run('return CardBook.CardMgr.Instance.RecycleCoinItemId;','coin');assert coin==230015,coin;results.append({'coin':coin});f.mark('黑五_原回收页','实际配置货币230015；只打开，不回收')
        f.click('UICardBookRecycleMain','CentreOther/BottomUI/Return','back-recycle');time.sleep(.4)
        select(1081001);book(1081001,'ordinary-again');f.mark('切回常驻册_仍原书架','同一切册列表切回1081001')
        f.click('UICardBookEntrance','Content/BottomUI/Return','leave-sea');time.sleep(.4)
        run('UI.WndMgr.Hide(typeof(UI.UIPlayerInfo));UI.WndMgr.Show<UI.UIActvMainPanel>(new UI.UIActvMainPanelData{openType=UI.ActivityOpenType.Group,groupId=168});return "prepared actual blackfriday activity center group168; no album opened directly";','activity-center');time.sleep(1)
        f.mark('独立活动入口_黑五活动中心','打开组168宿主，下一步点真实106113集卡册页签')
        run(f.w('UIActvMainPanel')+'UnityEngine.GameObject target=null;foreach(var t in go.GetComponentsInChildren<UnityEngine.Transform>(false)){if(t.name=="106113"){target=t.gameObject;break;}}'+f.CLICK,'activity-tab-106113');time.sleep(1)
        assert f.active('UICardBookFestival') and not f.active('UICardBookEntrance');f.mark('独立入口_节日Festival','实际106113页签打开Festival，海域上下文未串入')
        f.group_click('UICardBookFestival','standalone');assert f.active('UICardBookHandbook');f.mark('独立入口_鉴赏家手册普通页','实际Festival点章进入手册')
        normal0=f.detail_card('UICardBookHandbook',0,'手册普通页_第1张卡');normal1=f.detail_card('UICardBookHandbook',1,'手册普通页_第2张卡');assert normal0.startswith('id=11232601 num=') and normal1.startswith('id=11232602 num=')
        f.click('UICardBookHandbook','Content/Page/BookTabs/TabBlack','black-tab');time.sleep(.5);f.mark('手册_黑金页','通过真实黑金页签切换')
        black0=f.detail_card('UICardBookHandbook',0,'手册黑金页_第1张卡');black1=f.detail_card('UICardBookHandbook',1,'手册黑金页_第2张卡');assert black0.startswith('id=11232601 num=') and black1.startswith('id=11232602 num=')
        results.append({'standalone_cards':[normal0,normal1,black0,black1]})
        f.click('UICardBookHandbook','Content/BottomUI/Return','return-handbook');time.sleep(.5);f.click('UICardBookFestival','Content/BottomUI/Return','return-festival');time.sleep(.5)
        run('UI.WndMgr.Show<UI.UIPlayerInfo>(new UI.UIPlayerInfoData{PlayerID=Logic.G.PlayerID});return "own profile";','profile-again');time.sleep(.6)
        f.click('UIPlayerInfo','Root/BgDown/BtnGroup/Btn_CardBook','reentry');time.sleep(.8);results.append({'reentry':book(1081001,'reentry')});f.mark('再进海域藏品_仍原主书架','经历海域切黑五与独立节日入口后，海域仍原页');time.sleep(1)
    except BaseException:
        failure=traceback.format_exc();print(failure,flush=True)
        if f.marker:f.marker.mark('验证中断',failure.splitlines()[-1],verdict='bug',issue='本次失败保留，不标通过')
    finally:
        try:f.rec.stop()
        finally:
            owner=json.loads(rs.sr.OWNER.read_text(encoding='utf-8'));owner['recording']=False;rs.sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8');rs.save('flow-results.json',{'passed':failure is None,'results':results,'failure':failure});rs.save('steps-raw.json',f.marker.steps if f.marker else [])
    print(f.rec.build(str(frames),str(ROOT/'raw.mp4')),flush=True)
    print(f.rr.compose(str(ROOT/'raw.mp4'),f.marker.steps,str(ROOT/'海域原界面与独立节日手册_完整实机.mp4'),title='海域原界面与独立节日手册验证',rules=['真实海域/切册/章节/卡位/活动页签点击','黑五原书架与原详情；独立入口仍手册','QA32693未拥有卡为加号；不交易']),flush=True)
    assert failure is None,failure
