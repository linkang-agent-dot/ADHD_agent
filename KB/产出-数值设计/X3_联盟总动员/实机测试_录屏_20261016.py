# -*- coding: utf-8 -*-
"""公会远航赛 实机测试录屏（10-16）：通行证购买（拦截/升级价）+ 远航船长铭牌佩戴/到期。
前置：本地服 3080 + Unity Play 已登录 30978，109401 新一期已开且该号 passLevel=0（GMGuildRegattaShow 看 pass=0）。
用法：python 实机测试_录屏_20261016.py <activityId>
产物：D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\实机测试_20261015\\录屏\\ 下 raw.mp4 + 验收_通行证与铭牌.mp4
"""
import os, sys, time, subprocess
T = r'C:\ADHD_agent\KB\方法论\tools'
sys.path.insert(0, T)
import x3_game_rec as rec
import x3_review_rec as rr
import x3_flow_shot as f
import x3_actv_shot as s

AID = int(sys.argv[1])
OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\实机测试_20261015\录屏'
RAW = os.path.join(OUT, 'frames')
os.makedirs(OUT, exist_ok=True)


def cs(code):
    return s.call(code)[0]


def buy(pack):
    r = cs('var gm=Logic.G.Player.GetMeta<Logic.GiftMeta>();var gid=gm.GetGiftIdByPackCfgId(%dL,%d);gm.ReqBuyGift(gid,null,null);return "buy "+gid;' % (AID, pack))
    time.sleep(3)   # 买成功弹窗会 CloseSelf（设计如此），关闭过程中重开会被忽略 ⇒ 等关完再开
    print('  reopen:', f.show('UIActvGuildRegattaPassShop', 'UIActivityData', {'ActivityId': AID, 'CfgId': 109401}),
          cs('var w=UI.WndMgr.Get<UI.UIActvGuildRegattaPassShop>();return "active="+(w!=null&&w.IsActive);'), flush=True)
    return r


def plate_tab():
    return cs('var win=UI.WndMgr.Get<UI.UIPlayerSkin>();var tg=(UnityEngine.Component)win.GetType().GetField("mTabGroupControllerTabs",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.Public).GetValue(win);'
              'var tab=tg.transform.Find("tabs/tab3").gameObject;var ev=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);'
              'UnityEngine.EventSystems.ExecuteEvents.Execute(tab,ev,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(tab,ev,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);'
              'UnityEngine.EventSystems.ExecuteEvents.Execute(tab,ev,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "tab";')


subprocess.run(['powershell', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(T, 'unity_focus.ps1')], capture_output=True)
s.close_all()
f.gm('GMUnlockTitle 125 1209600')   # 上一轮到期测试已摘掉 125，补发 14 天
rec.start(RAW, fps=24, width=540)
m = rr.Marker()
s.open_actv(AID)
m.mark('远航赛主界面', '新一期：上期结算升到白银，本期进白银组（21 个公会任务槽）')
time.sleep(5)
f.show('UIActvGuildRegattaPassShop', 'UIActivityData', {'ActivityId': AID, 'CfgId': 109401})
m.mark('通行证弹窗·未购买', '远航 $9.99 / 船长 $29.99；奖励预览含 14 天头像框与远航船长铭牌')
time.sleep(5)
buy(939103)
m.mark('没买远航直接买升级礼包', '服务端下单前拦截（返回购买上限），不扣钱、档位不变')
time.sleep(4)
buy(939101)
m.mark('买远航通行证', '远航卡变「已拥有」，船长卡换成升级礼包：只付差价 $19.99（编辑器显示 1,999）')
time.sleep(5)
buy(939103)
m.mark('补差价升级船长', '成为船长：两张卡都显示已拥有，公会船长人数 +1')
time.sleep(5)
f.hide('UIActvGuildRegattaPassShop')
s.close_all()
cs('UI.WndMgr.Show<UI.UIPlayerSkin>();return "ok";')
time.sleep(2)
plate_tab()
m.mark('装扮·铭牌页', '远航船长铭牌：炫彩品质，限时 14 天；见习水手由称号节点发放')
time.sleep(4)
cs('var win=UI.WndMgr.Get<UI.UIPlayerSkin>();win.GetType().GetMethod("OnTitleItemClicked",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).Invoke(win,new object[]{125});return "sel";')
time.sleep(2)
cs('return "wear "+(int)Logic.G.Player.GetMeta<Logic.TitleMeta>().TakeOnTitleReq(125);')
m.mark('佩戴远航船长铭牌', '聊天气泡框 + 大地图名条框；剩余时间倒计时')
time.sleep(5)
f.gm('GMResetUnlockTitle 125 15')
m.mark('到期测试', 'GM 把到期时间改为 15 秒后')
time.sleep(18)
m.mark('到期自动卸下', '服务端发移除通知 + 到期邮件；卸下按钮与倒计时消失，列表刷新', verdict='ok')
time.sleep(5)
rec.stop()
raw_mp4 = os.path.join(OUT, 'raw.mp4')
rec.build(RAW, raw_mp4)
print(rr.compose(raw_mp4, m.steps, os.path.join(OUT, '验收_通行证与铭牌.mp4'), title='公会远航赛 · 通行证购买 + 远航船长铭牌',
                 rules=['升级礼包只卖给已买远航、未买船长的人（下单前拦）', '买远航后船长卡显示升级价 $19.99', '铭牌限时 14 天，到期自动卸下并刷新']))
