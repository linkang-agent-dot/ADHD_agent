import json,sys,time,traceback
from pathlib import Path
if __name__=='__main__':
    raise SystemExit('补录用户取消（leader16:42）：仅保留脚本，不调用Unity或开启录制。')
    _owner=json.loads(Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json').read_text(encoding='utf-8'))
    assert _owner['current_owner']=='01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498' and _owner['live_written'],'WAIT B restoration and our exclusive overlay before recording'
import runtime_session4 as rs
import record_combined_flow as prior
f=prior.f;D=rs.ROOT
def run(code,name):return f.run(code,name)
def jobj(code,name):
    v=run(code,name);return json.loads(v) if isinstance(v,str) else v
def state(label):
    code='var m=CardBook.CardMgr.Instance;int expectedRed=0;var packs=m.GetCardBookPackageList(m.GetSelectCardBookID());if(packs!=null)foreach(var id in packs)if(Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(id)>0)expectedRed++;return new Newtonsoft.Json.Linq.JObject{{"selected",m.GetSelectCardBookID()},{"auto",m.GetCardBookIdAuto()},{"new",m.GetCardBookNewSign(1081002)},{"top_new",m.GetTopNewCardBookId()},{"prompted",m.HasPromptedSwitchToNewCardBook(1081002)},{"item_red",m.GetItemRedCount()},{"expected_item_red",expectedRed}}.ToString();'
    v=jobj(code,'state-'+label);assert v['item_red']==v['expected_item_red'],v;return v
def assertbook(bookid):
    v=run(f.w('UICardBookEntrance')+'return "book="+w.GetType().GetField("m_CurBookId",'+f.FLAGS+').GetValue(w)+" keep="+w.Data.KeepOriginalUI;','book')
    assert v==f'book={bookid} keep=True',v
def profile():
    if not f.active('UIPlayerInfo'):run('UI.WndMgr.Show<UI.UIPlayerInfo>(new UI.UIPlayerInfoData{PlayerID=Logic.G.PlayerID});return "own profile";','profile');time.sleep(.6)
def cardholder(bookid,label):
    f.click('UICardBookEntrance','Content/BottomUI/Buttons/Btn3','holder-'+label);time.sleep(.7)
    code=f.w('UICardBookCardHolder')+'var actual=new System.Collections.Generic.List<int>();foreach(cspb.ItemData item in (System.Collections.IEnumerable)w.GetType().GetField("m_itemDataList",'+f.FLAGS+').GetValue(w))actual.Add(item.cfgID);return new Newtonsoft.Json.Linq.JObject{{"selected",CardBook.CardMgr.Instance.GetSelectCardBookID()},{"actual",Newtonsoft.Json.Linq.JArray.FromObject(actual)},{"expected",Newtonsoft.Json.Linq.JArray.FromObject(CardBook.CardMgr.Instance.GetCardBookPackageList('+str(bookid)+'))}}.ToString();'
    data=jobj(code,'holder-data-'+label);assert data['selected']==bookid and set(data['actual'])==set(data['expected']) and data['actual'],data
    f.mark(label,'卡包列表与当前册一致，未开包');f.click('UICardBookCardHolder','Content/PublicBg/Common_btn_PageTab1/Return','holder-return');time.sleep(.4);return data
if __name__=='__main__':
    assert f.active('UIPlayerInfo');frames=D/'frames-supplement';assert not frames.exists();results=[];failure=None;f.shots=[];f.marker=None
    owner=json.loads(rs.sr.OWNER.read_text(encoding='utf-8'));assert owner['current_owner']==rs.sr.SID;owner['recording']=True;rs.sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
    try:
        initial=state('before');assert initial['selected']==1081002 and initial['new']==1 and not initial['prompted'],initial
        assert 'rec started' in str(f.rec.start(str(frames),fps=20,width=720));f.marker=f.rr.Marker();f.mark('准备后从海域进入','QA本期新册未提示，本地原选黑五')
        f.click('UIPlayerInfo','Root/BgDown/BtnGroup/Btn_CardBook','sea-first');time.sleep(1);assertbook(1081001);assert f.active('UICardBookSwitch');v=state('first');assert v['selected']==1081001 and v['prompted'] and v['new']==1,v;results.append({'first_prompt':v});f.mark('首次提示只弹一次','海域写回常驻；本期提示标记已写入')
        f.click('UICardBookSwitch','CardRoot/CommonBottom/Return','close-prompt-no-select');time.sleep(.4);results.append({'ordinary_cardholder':cardholder(1081001,'海域后常驻卡包')})
        for n in [2,3]:
            f.click('UICardBookEntrance','Content/BottomUI/Return','exit-'+str(n));time.sleep(.4);profile();f.click('UIPlayerInfo','Root/BgDown/BtnGroup/Btn_CardBook','reenter-'+str(n));time.sleep(.8);assertbook(1081001);assert not f.active('UICardBookSwitch');v=state('repeat-'+str(n));assert v['selected']==1081001 and v['new']==1 and v['top_new']==1081002 and v['prompted'],v;results.append({'repeat_entry':n,'state':v});f.mark('第'+str(n)+'次海域不再弹提示','新册标记仍为1，同一期提示不重复')
        prior.select(1081002);assertbook(1081002);results.append({'black_selected':state('black')});f.mark('黑五原主书架','标题单行、六章节牌可读，大奖与进度正确')
        f.click('UICardBookEntrance','Content/ContTop/Bk/award/CD/ContBuild/BuildIcon','grand-preview');time.sleep(1)
        data=jobj(f.w('UISkinPreview')+'bool matches=false;var rewards=GameCommon.Endow.EndowHelper.GetPreviewEndowItems(GameCommon.Cfg.CCardGallaryBook.I(1081002).Rewards);if(rewards!=null)foreach(var r in rewards)if(r.itemID==w.Data.cfgId)matches=true;return new Newtonsoft.Json.Linq.JObject{{"cfgId",w.Data.cfgId},{"matches_book_reward",matches}}.ToString();','grand-preview-data');assert data['matches_book_reward'];assert not f.active('UIItemInfo');results.append({'grand_preview':data});f.mark('黑五大奖打开外观预览','UISkinPreview正确大奖；没有数量和使用按钮')
        f.click('UISkinPreview','Root/BG/Close','grand-preview-close');time.sleep(.5);results.append({'black_cardholder':cardholder(1081002,'黑五藏品宝箱')})
        f.click('UICardBookEntrance','Content/BottomUI/Buttons/Btn2','wish');time.sleep(.8);assert f.active('UICardMakeWish');f.mark('黑五底部互赠','实际打开原互赠页；不赠卡、不提交许愿');f.click('UICardMakeWish','CentreOther/PublicBg/Common_btn_PageTab1/Return','wish-return');time.sleep(.4)
        f.click('UICardBookEntrance','Content/BottomUI/Buttons/Btn1','recycle');time.sleep(.7)
        data=jobj(f.w('UICardBookRecycleMain')+'var coin=CardBook.CardMgr.Instance.RecycleCoinItemId;var img=(UnityEngine.UI.Image)w.GetType().GetField("m_CoinImg",'+f.FLAGS+').GetValue(w);var txt=(UnityEngine.UI.Text)w.GetType().GetField("m_CoinTxt",'+f.FLAGS+').GetValue(w);return new Newtonsoft.Json.Linq.JObject{{"coin",coin},{"cfg_coin",GameCommon.Cfg.CCardGallaryBook.I(1081002).RecycleCoin},{"dk",GameCommon.Cfg.CItem.I(coin).DKIcon},{"sprite",img.sprite==null?"":img.sprite.name},{"amount",txt.text},{"original_return",go.transform.Find("CentreOther/BottomUI/Return").gameObject.activeInHierarchy},{"festival_footer",go.transform.Find("FestivalBottomUI").gameObject.activeSelf}}.ToString();','recycle-data');assert data['coin']==data['cfg_coin']==230015 and data['sprite'] and data['original_return'] and not data['festival_footer'],data;results.append({'recycle':data});f.mark('黑五回收货币和原界面','配置币230015、真实货币图与数量；原返回栏，无节日底栏')
        f.click('UICardBookRecycleMain','CentreOther/BottomUI/Return','recycle-return');time.sleep(.4);f.group_click('UICardBookEntrance','black-details')
        data=jobj(f.w('UICardBook')+'var flags='+f.FLAGS+';return new Newtonsoft.Json.Linq.JObject{{"group",w.GetType().GetField("m_GroupCfgID",flags).GetValue(w)},{"keep",w.Data.KeepOriginalUI},{"done",((UnityEngine.GameObject)w.GetType().GetField("m_Godone",flags).GetValue(w)).activeSelf},{"undone",((UnityEngine.GameObject)w.GetType().GetField("m_Goundone",flags).GetValue(w)).activeSelf},{"completed",((UnityEngine.GameObject)w.GetType().GetField("m_GoAwardCompleteState",flags).GetValue(w)).activeSelf}}.ToString();','reward-button-state');assert data['group']==11071017 and data['keep'] and not data['done'] and data['undone'] and not data['completed'],data;results.append({'reward_button':data});f.mark('黑五原详情领奖状态','真实0/9：未集齐、领奖入口不可用，未实际领奖');results.append({'original_card':prior.detail(0,'黑五原详情点卡',11232601)})
        f.click('UICardBook','Content/Bg/return','detail-return');time.sleep(.4);f.click('UICardBookEntrance','Content/BottomUI/Return','leave-black');time.sleep(.4);profile();f.click('UIPlayerInfo','Root/BgDown/BtnGroup/Btn_CardBook','set-normal-again');time.sleep(.8);assertbook(1081001);v=state('before-festival');assert v['selected']==1081001 and not f.active('UICardBookSwitch');results.append({'before_independent':v});f.mark('节日入口前本地为常驻','从实际海域再次进入后，本地1081001')
        f.click('UICardBookEntrance','Content/BottomUI/Return','leave-normal');time.sleep(.4);run('UI.WndMgr.Hide(typeof(UI.UIPlayerInfo));UI.WndMgr.Show<UI.UIActvMainPanel>(new UI.UIActvMainPanelData{openType=UI.ActivityOpenType.Group,groupId=168});return "prepare blackfriday activity center";','prepare-activity-center');time.sleep(.8)
        run(f.w('UIActvMainPanel')+'UnityEngine.GameObject target=null;foreach(var t in go.GetComponentsInChildren<UnityEngine.Transform>(false))if(t.name=="106113"){target=t.gameObject;break;}'+f.CLICK,'independent-tab');time.sleep(.9)
        data=jobj(f.w('UICardBookFestival')+'return new Newtonsoft.Json.Linq.JObject{{"book",w.Data.BookId},{"local",CardBook.CardMgr.Instance.GetSelectCardBookID()}}.ToString();','festival-context');assert data['book']==1081002 and data['local']==1081001,data;results.append({'independent_festival':data});f.mark('本地常驻仍打开节日册','真实106113活动页签显式传1081002，不受本地常驻影响')
        f.click('UICardBookFestival','Content/BottomUI/Buttons/BtnOpenPack','festival-packs');time.sleep(.8)
        data=jobj(f.w('UICardPackFestival')+'var ids=new System.Collections.Generic.List<int>();foreach(var p in (System.Collections.IEnumerable)w.GetType().GetField("m_Packs",'+f.FLAGS+').GetValue(w))ids.Add((int)p.GetType().GetField("Item1").GetValue(p));return new Newtonsoft.Json.Linq.JObject{{"book",w.Data.BookId},{"local",CardBook.CardMgr.Instance.GetSelectCardBookID()},{"actual",Newtonsoft.Json.Linq.JArray.FromObject(ids)},{"expected",Newtonsoft.Json.Linq.JArray.FromObject(CardBook.CardMgr.Instance.GetCardBookPackageList(1081002))}}.ToString();','festival-pack-context');assert data['book']==1081002 and data['local']==1081001 and set(data['actual'])==set(data['expected']) and data['actual'],data;results.append({'independent_pack':data});f.mark('节日导航仍是黑五卡包','本地1081001，显式BookId1081002；只浏览不打开卡包')
        f.click('UICardPackFestival','Content/FestivalBottomUI/Return','festival-pack-return');time.sleep(.7);f.group_click('UICardBookFestival','independent-handbook');assert f.active('UICardBookHandbook');normal=f.detail_card('UICardBookHandbook',0,'独立手册普通页首卡');assert normal.startswith('id=11232601 num=');f.click('UICardBookHandbook','Content/Page/BookTabs/TabBlack','black-tab');time.sleep(.4);black=f.detail_card('UICardBookHandbook',0,'独立手册黑金页首卡');assert black.startswith('id=11232601 num=');results.append({'handbook_first_cards':[normal,black]});time.sleep(.7)
    except BaseException:
        failure=traceback.format_exc();print(failure,flush=True)
        if f.marker:f.marker.mark('补验中断',failure.splitlines()[-1],verdict='bug',issue='保留原片，不把失败标通过')
    finally:
        try:f.rec.stop()
        finally:
            owner=json.loads(rs.sr.OWNER.read_text(encoding='utf-8'));owner['recording']=False;rs.sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8');rs.save('flow-results.json',{'passed':failure is None,'results':results,'failure':failure});rs.save('steps-raw.json',f.marker.steps if f.marker else [])
    print(f.rec.build(str(frames),str(D/'raw.mp4')),flush=True);print(f.rr.compose(str(D/'raw.mp4'),f.marker.steps,str(D/'海域选册副作用与黑五三点补验_连续实机.mp4'),title='海域选册与黑五原界面三点补验',rules=['首次提示后重复海域；大奖和三个底部入口','本地常驻下独立节日开包与手册首卡','QA32693数量0；未购买、领奖、回收或赠卡']),flush=True);assert failure is None,failure
