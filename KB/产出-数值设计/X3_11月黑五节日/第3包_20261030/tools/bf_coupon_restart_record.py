"""Replay persisted local QA authorization after actual Game/Map process restart."""
import datetime,json,time
from pathlib import Path
from bf_runtime_driver import call,pinned_recording_tools

rec,review=pinned_recording_tools()
base=json.loads(Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\bf_coupon_local_20261030_121641\result.json').read_text(encoding='utf-8'))
settled=base['settled'];token=settled['token'];request=settled['requestID']
root=Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日')/('bf_coupon_restart_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'));root.mkdir()
result={'status':'RUNNING','sid':3080,'uid':30978,'qa_only':True,'settled_token':token,'request_id':request,'restart_evidence':r'D:\X3RuntimeEvidence\bf_cold_restart_20261030T042410Z\ready_audit.json'}
marker=None


def balances():
    return json.loads(call('var s=Logic.G.Player.GetMeta<Logic.StorageMeta>();return Newtonsoft.Json.JsonConvert.SerializeObject(new{coupon=s.GetItemNum(1244),token=s.GetItemNum(52003),exp=s.GetItemNum(1008),gem=s.GetItemNum(1002),vipItem=s.GetItemNum(2022),gold=Logic.G.Player.GetMeta<Logic.PayMeta>().InnerCurrency,goldMode=Logic.G.Player.GetMeta<Logic.PayMeta>().IsGoldBrickMode,sid=Logic.G.ServerID,uid=Logic.G.PlayerID});','coupon_cold_restart_balances')[0])


def mark(title,note,verdict='warn'):
    marker.mark(title,note,verdict)
    (root/'steps.json').write_text(json.dumps(marker.steps,ensure_ascii=False,indent=2),encoding='utf-8')


try:
    before=balances();assert before==base['after_duplicate'],(before,base['after_duplicate'])
    result['before']=before
    assert 'rec started' in rec.start(str(root/'raw'),fps=30,width=540)
    marker=review.Marker()
    mark('新进程与新登录后的余额','Game78076／Map68520重新启动并READY；本次登录恢复1券、95868金砖和已发奖余额。','ok')
    time.sleep(2)
    mark('重发已结算订单的Prepare','使用原requestID和原礼包参数；期望只返回原凭证，不创建新预约。')
    call('Logic.G.Player.SendGameMsg(new cspb.PrepareGiftCouponReq{requestID="'+request+'",giftID=2810005L,giftCfgID=2810005,ruleID=1,extraInfo=new cspb.BuyGiftExtraInfo()});return "persisted prepare replay sent";','coupon_cold_prepare_replay')
    time.sleep(2)
    assert balances()==before
    mark('重发已结算BuyGiftReq','携带同一冻结凭证；服务端必须跨进程识别已经结算，不能再消费或发奖。')
    call('Logic.G.Player.SendGameMsg(new cspb.BuyGiftReq{giftType=cspb.BuyType.Gift,giftID=2810005L,giftCfgID=2810005,extarInfo=new cspb.BuyGiftExtraInfo{couponExtraInfo=new cspb.BuyGiftCouponExtraInfo{purchaseToken="'+token+'",ruleID=1,activityID=7702295024593010688L,couponItemID=1244}}});return "settled local purchase replay sent";','coupon_cold_buy_replay')
    time.sleep(3)
    after=balances();assert after==before
    result['after']=after
    mark('冷重启后没有多扣多发','券、金砖、传奇信物、阅历、钻石余额全部不变；本次新服务端日志另核原凭证与duplicate ignored。','ok')
    time.sleep(2)
    result['status']='COLD_RESTART_COUPON_REPLAY_BALANCES_PASS_PENDING_SERVER_LOG'
except Exception as exc:
    result.update(status='FAILED',error=repr(exc))
    if marker:mark('未通过项',repr(exc),'bug')
    raise
finally:
    print(rec.stop(),flush=True)
    (root/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('CASE_ROOT',root,flush=True)
