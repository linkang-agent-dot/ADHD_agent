"""Local QA only: real coupon protocols, persisted reservation and gold-brick delivery."""
import datetime
import json
from pathlib import Path
import time
import uuid
from pymongo import MongoClient
from bf_runtime_driver import call, pinned_recording_tools

rec, review=pinned_recording_tools()
root=Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日')/('bf_coupon_local_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
root.mkdir()
p=Path(r'C:\x3-project\server\Resource\config\env')
base=json.loads((p/'env.json').read_text(encoding='utf-8-sig'))
local=json.loads((p/'env.local.json').read_text(encoding='utf-8-sig'))
uri=local['Common']['dbUrls'];uri=uri if uri.startswith('mongodb://') else 'mongodb://'+uri
collection=MongoClient(uri,serverSelectionTimeoutMS=5000)[base['Common']['gameDB']+'_3080'].ServerPlayer
marker=None
result={'status':'RUNNING','sid':3080,'uid':30978,'qa_only':True,'pack':2810005,'rule':1}


def balances():
    return json.loads(call('''var s=Logic.G.Player.GetMeta<Logic.StorageMeta>();return Newtonsoft.Json.JsonConvert.SerializeObject(new{
coupon=s.GetItemNum(1244),token=s.GetItemNum(52003),exp=s.GetItemNum(1008),gem=s.GetItemNum(1002),
vipItem=s.GetItemNum(2022),gold=Logic.G.Player.GetMeta<Logic.PayMeta>().InnerCurrency,
goldMode=Logic.G.Player.GetMeta<Logic.PayMeta>().IsGoldBrickMode,sid=Logic.G.ServerID,uid=Logic.G.PlayerID});''','coupon_balances')[0])


def purchases():
    row=collection.find_one({'_id':30978},{'gift.couponPurchases':1})
    return row.get('gift',{}).get('couponPurchases',{})


def wait_for(getter,predicate):
    end=time.monotonic()+20
    while time.monotonic()<end:
        value=getter()
        if predicate(value):return value
        time.sleep(.3)
    raise AssertionError(('timeout',value))


def mark(title,note,verdict='warn'):
    marker.mark(title,note,verdict)
    (root/'steps.json').write_text(json.dumps(marker.steps,ensure_ascii=False,indent=2),encoding='utf-8')


def click(path):
    value=call('''foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>()){
if(!t.name.StartsWith("UIConfirmPopup [")||t.childCount==0)continue;var b=t.Find("'''+path+'''");if(b==null)return "missing";
UnityEngine.EventSystems.ExecuteEvents.Execute(b.gameObject,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "clicked";}return "no popup";''','coupon_actual_button')[0]
    assert value=='clicked',value
    time.sleep(.8)


try:
    before=balances();result['before']=before
    assert before['sid']==3080 and before['uid']==30978 and before['goldMode'] is True
    assert before['coupon']>=2 and before['gold']>=9999
    initial=purchases();result['initial_purchases']=initial
    assert 'rec started' in rec.start(str(root/'raw'),fps=30,width=540)
    marker=review.Marker()
    mark('多倍券本地QA','普通邀请函1244模拟券，2810005测试礼包，2倍；用测试金砖购买，不调用真钱SDK。')
    mark('关闭选券弹窗','从真实ReqBuyGift入口显示的选券窗关闭，期望不下单、不扣金砖与券。')
    click('Root/Return')
    assert balances()==before and purchases()==initial
    mark('关闭未下单','券、金砖和所有相关资产不变，持久化订单数量不变。','ok')
    request='bfqa_'+uuid.uuid4().hex
    mark('真实Prepare请求','只准备订单，读取Mongo已落盘凭证；此步不购买、不消费券。')
    call('Logic.G.Player.SendGameMsg(new cspb.PrepareGiftCouponReq{requestID="'+request+'",giftID=2810005L,giftCfgID=2810005,ruleID=1,extraInfo=new cspb.BuyGiftExtraInfo()});return "prepare sent";','coupon_prepare_only')
    rows=wait_for(purchases,lambda xs:any(p.get('requestID')==request for p in xs.values()))
    purchase=next(p for p in rows.values() if p.get('requestID')==request)
    token=purchase['token'];result['prepared']=purchase
    assert balances()==before and not purchase.get('settledOrderKey') and not purchase.get('cancelled',False)
    mark('准备凭证已持久化','Prepare已落盘；仅占用可用券，不扣券、不发奖。','ok')
    mark('未知网络错误不能释放预约','发送network_timeout取消证明；应拒绝并保持预约。')
    call('Logic.G.Player.SendGameMsg(new cspb.CancelGiftCouponReq{purchaseToken="'+token+'",proof="network_timeout"});return "unknown state request sent";','coupon_unknown_cancel_request')
    time.sleep(2)
    assert not purchases()[token].get('cancelled',False) and balances()==before
    mark('未知态仍保留预约','数据库cancelled仍false，券和资产未变；具体错误码以同次日志核对。','ok')
    mark('SDK确定取消释放预约','使用IAS_ERROR_PAYMENT_IS_CANCEL证明，期望落盘cancelled且不消费券。')
    call('Logic.G.Player.SendGameMsg(new cspb.CancelGiftCouponReq{purchaseToken="'+token+'",proof="IAS_ERROR_PAYMENT_IS_CANCEL"});return "confirmed cancel sent";','coupon_confirmed_cancel_request')
    rows=wait_for(purchases,lambda xs:xs[token].get('cancelled') is True)
    assert balances()==before;result['cancelled']=rows[token]
    mark('确定取消已持久化','cancelled=true并记录确定取消证明；仍未扣券、未发奖。','ok')
    call('Logic.G.Player.GetMeta<Logic.GiftMeta>().ReqBuyGift(2810005L,new cspb.BuyGiftExtraInfo());return "actual purchase selection";','coupon_reopen_actual_purchase')
    mark('点击使用券后购买','走选券窗真实确认按钮，Prepare完成后自动沿原金砖购买链结算。')
    time.sleep(2)
    click('Root/Btns/UIBtnConfirm')
    rows=wait_for(purchases,lambda xs:any(p.get('settledOrderKey','').startswith('Local:') for k,p in xs.items() if k not in initial))
    settled=next(p for p in rows.values() if p.get('settledOrderKey','').startswith('Local:'))
    after=wait_for(balances,lambda x:x['coupon']==before['coupon']-1 and x['gold']==before['gold']-9999)
    assert after['token']==before['token']+94,(before,after)
    assert after['exp']==before['exp']+120000,(before,after)
    assert after['gem']==before['gem']+50000,(before,after)
    result['settled']=settled;result['after_purchase']=after
    mark('支付结算与白名单奖励通过','扣1券、9999测试金砖；传奇信物+94、阅历+120000；钻石仅原包+50000。VIP用同次服务端到账另核。','ok')
    stoken=settled['token']
    mark('同凭证重复购买请求','绕过客户端限购再发同一BuyGiftReq，期望不重复扣券、扣金砖或发奖。')
    call('Logic.G.Player.SendGameMsg(new cspb.BuyGiftReq{giftType=cspb.BuyType.Gift,giftID=2810005L,giftCfgID=2810005,extarInfo=new cspb.BuyGiftExtraInfo{couponExtraInfo=new cspb.BuyGiftCouponExtraInfo{purchaseToken="'+stoken+'",ruleID=1,activityID=7702295024593010688L,couponItemID=1244}}});return "local replay sent";','coupon_local_duplicate_request')
    time.sleep(3)
    assert balances()==after
    result['after_duplicate']=balances();result['purchases_final']=purchases()
    mark('重复请求没有多扣多发','券、金砖、白名单奖励和原包钻石余额全不变；还需同期日志与重登复核。','ok')
    time.sleep(2)
    result['status']='LOCAL_COUPON_PREPARE_CANCEL_PAYMENT_REPLAY_PASS_PENDING_LOG_RELOGIN'
except Exception as exc:
    result.update(status='FAILED',error=repr(exc))
    if marker:mark('未通过项',repr(exc),'bug')
    raise
finally:
    print(rec.stop(),flush=True)
    (root/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print('CASE_ROOT',root,flush=True)
