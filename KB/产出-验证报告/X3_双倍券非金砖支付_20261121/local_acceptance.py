import json
import sys
import time
import uuid
from pathlib import Path
from runtime_driver import ROOT, call, tel, db

UID=32847
collection=db()
result={"uid":UID,"sid":3080,"pack":3740001,"checks":{}}

def state():
    return json.loads(call('if(Logic.G.Player==null)return "{}";var g=Logic.G.Player.GetMeta<Logic.GiftMeta>();var p=Logic.G.Player.GetMeta<Logic.PayMeta>();return Newtonsoft.Json.JsonConvert.SerializeObject(new {uid=Logic.G.PlayerID,sid=Logic.G.ServerID,coupons=g.GetGiftCouponCount(),gold=p.InnerCurrency,mode=p.PurchaseMode,giftID=g.GetGiftCouponGiftInfo(3740001).ID,bought=g.GetGiftCouponGiftInfo(3740001).purchaseNum,cost=GameCommon.Cfg.CPackPrice.I(GameCommon.Cfg.CPack.I(3740001).Price).Dollar});','balances')[0])

def purchases():
    # 取消/结算完成后会转入 Common 的永久收据，不能把移出热缓存当作丢单。
    rows={}
    for receipt in collection.database.client['Common']['GiftCouponPackReceipts'].find({'playerID':UID,'revision':{'$gt':0}}).sort('revision',1):
        purchase=receipt.get('purchase')
        if purchase:
            rows[purchase['token']]=purchase
    rows.update(collection.find_one({"_id":UID},{"gift.couponPackPurchases":1}).get("gift",{}).get("couponPackPurchases",{}))
    return rows

def wait(fn,predicate,timeout=12):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        value=fn()
        if predicate(value):return value
        time.sleep(.25)
    raise AssertionError(("timeout",value))

def check(name,detail):
    result["checks"][name]=detail
    (ROOT/"local_acceptance.json").write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding="utf-8")
    print(name,detail,flush=True)

def extra(p):
    return 'new cspb.BuyGiftExtraInfo{couponExtraInfo=new cspb.BuyGiftCouponExtraInfo{purchaseToken="'+p['token']+'",ruleID=3740001,activityID='+str(p['activityID'])+'L,couponItemID=3740000}}'

try:
    initial=state();result["initial"]=initial
    assert initial['uid']==UID and initial['sid']==3080 and initial['mode']==1 and initial['coupons']==3 and initial['bought']==0,initial
    print(tel('var p=em.GetEntity<ServerPlayer>(32847L);var g=p.GetMeta("gift");return "hasFix="+(g.GetType().GetMethod("CheckCanPrepareGiftCoupon",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic)!=null);','fix_loaded_qa'),flush=True)
    tel('HEngine.ServerSwitch.IS_PUBLIC_VERSION=true;return HEngine.ServerSwitch.IS_PUBLIC_VERSION;','enable_public_condition')
    req='cashqa_'+uuid.uuid4().hex
    prepare='Logic.G.Player.SendGameMsg(new cspb.PrepareGiftCouponReq{requestID="'+req+'",giftID='+str(initial['giftID'])+'L,giftCfgID=3740001,ruleID=3740001,extraInfo=new cspb.BuyGiftExtraInfo()});return "sent";'
    call(prepare,'cash_prepare')
    rows=wait(purchases,lambda xs:any(p.get('requestID')==req for p in xs.values()))
    purchase=next(p for p in rows.values() if p.get('requestID')==req)
    result['cash_purchase']=purchase
    after=state()
    assert after['coupons']==initial['coupons'] and after['gold']==initial['gold'] and after['bought']==0
    check('public_cash_prepare_persisted_without_consuming_or_granting',True)
    call(prepare,'cash_prepare_same_request')
    time.sleep(.8)
    assert len([p for p in purchases().values() if p.get('requestID')==req])==1
    check('same_request_idempotent',True)
    call('Logic.G.Player.SendGameMsg(new cspb.BuyGiftReq{giftType=cspb.BuyType.Gift,giftID='+str(initial['giftID'])+'L,giftCfgID=3740001,extarInfo='+extra(purchase)+'});return "unpaid request sent";','unpaid_cash_attempt')
    time.sleep(1)
    assert state()==after
    assert not purchases()[purchase['token']].get('settledOrderKey')
    check('unpaid_cash_buy_rejected_without_consumption_or_reward',True)
    call('Logic.G.Player.SendGameMsg(new cspb.CancelGiftCouponReq{purchaseToken="'+purchase['token']+'",proof="IAS_ERROR_PAYMENT_IS_CANCEL"});return "cancel sent";','cash_cancel')
    wait(purchases,lambda xs:xs[purchase['token']].get('cancelled',False))
    check('confirmed_cancel_releases_reservation_without_consuming',True)
    print(tel('!gm @32847 GMAddInnerCurrency 10','qa_test_gold'),flush=True)
    call('return Logic.G.Player.GetMeta<Logic.PayMeta>().RequestSwitchShopMode(2).ToString();','switch_to_gold')
    before_gold=wait(state,lambda s:s.get('mode')==2)
    call('UI.UIHelper.OpenActivityPanel(Logic.G.Player.GetMeta<Logic.GiftMeta>().GetGiftCouponActivityId(),false);return "opened";','open_coupon_shop')
    call('Logic.G.Player.GetMeta<Logic.GiftMeta>().ReqBuyGiftCoupon(3740001,null,()=>true);return "native purchase requested";','native_gold_purchase')
    settled=wait(state,lambda s:s.get('bought')==1)
    assert settled['coupons']==before_gold['coupons']-1,(before_gold,settled)
    assert settled['gold']==before_gold['gold']-before_gold['cost'],(before_gold,settled)
    check('native_gold_purchase_consumes_one_coupon_and_exact_price',True)
    result['before_gold']=before_gold;result['after_gold']=settled
    final_rows=purchases()
    paid=next(p for p in final_rows.values() if p.get('settledOrderKey','').startswith('Local:'))
    result['gold_purchase']=paid
    call('Logic.G.Player.SendGameMsg(new cspb.BuyGiftReq{giftType=cspb.BuyType.Gift,giftID='+str(initial['giftID'])+'L,giftCfgID=3740001,extarInfo='+extra(paid)+'});return "replay sent";','gold_replay')
    time.sleep(1)
    assert state()==settled
    check('settled_order_replay_does_not_consume_again',True)
    result['status']='PASS'
except Exception as exc:
    result['status']='FAILED';result['error']=repr(exc)
    print('FAILED',repr(exc),flush=True)
    raise
finally:
    try:
        result['public_condition_restored']=tel('HEngine.ServerSwitch.IS_PUBLIC_VERSION=false;return HEngine.ServerSwitch.IS_PUBLIC_VERSION;','restore_public_condition')
        if state().get('mode')==2:
            call('return Logic.G.Player.GetMeta<Logic.PayMeta>().RequestSwitchShopMode(1).ToString();','restore_cash_mode')
    finally:
        (ROOT/'local_acceptance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
