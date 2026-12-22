# -*- coding: utf-8 -*-
"""远航赛进界面弹窗（领奖 / 推荐任务）实机驱动小工具：走 Unity bridge，不控制电脑。
用法：python drv.py <命令> [参数]
  info                      当期远航赛实例、报名、积分、curTask、剩余次数、开赛时间
  join                      报名（撕票）
  gm "<客户端GM>"            GMDebug.DispatchGM
  after <秒>                把推荐弹窗的「开赛满 N 秒」门槛临时调成 <秒>（反射改 sRecommendAfter，仅本次 Play）
  reset                     清「本次登录已弹过推荐」记录
  open                      打开远航赛主界面（会触发进界面弹窗）
  close                     关掉所有窗口
  top                       当前最上层窗口名 + 弹窗标题/正文/按钮文字
  click <1|2>               点确认框按钮 1(蓝) / 2(绿)
"""
import sys
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as s  # noqa: E402

BF = 'var bf=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.Instance;'
META = 'var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();'
AID = (META + 'long aid=0;foreach(var id in m.GetActivityIdsByType(93)){aid=id;}')


def cs(code):
    r, raw = s.call(code)
    return r if r is not None else raw[-600:]


def info():
    return cs(AID + 'if(aid==0)return "no regatta";var d=m.GetGuildRegattaData(aid);var it=m.GetActivityData(aid);'
              'return "aid="+aid+" cfg="+it.cfgID+" joined="+(d!=null&&d.joined)+" score="+(d==null?-1:d.score)+" cur="+(d?.curTask==null?"none":(d.curTask.type+"#"+d.curTask.slot+" cfg"+d.curTask.cfgId+" done="+d.curTask.completed))'
              '+" remain="+m.GetGuildRegattaRemainTimes(aid)+"/"+m.GetGuildRegattaMaxTimes(aid)+" preview="+m.IsGuildRegattaPreview(aid)+" raceStart="+m.GetGuildRegattaRaceStartTime(aid)+" now="+GameCommon.GameTime.Time'
              '+" ptasks="+(d?.personalTasks?.Count??0)+" utasks="+(d?.unionData?.tasks?.Count??0)+" pass="+(d==null?-1:d.passLevel);')


def join():
    return cs(AID + 'm.ReqGuildRegattaJoin(aid);return "join sent "+aid;')


def gm(cmd):
    return cs('GMDebug.GMDebug.Instance.DispatchGM("%s",true);return "gm";' % cmd)


def after(sec):
    return cs(s.FIND + BF + 'var t=FT("UIActvGuildRegatta");t.GetField("sRecommendAfter",bf).SetValue(null,(long)%d);return "after="+t.GetField("sRecommendAfter",bf).GetValue(null);' % int(sec))


def reset():
    return cs(s.FIND + BF + 'var t=FT("UIActvGuildRegatta");var h=t.GetField("sRecommendShown",bf).GetValue(null);h.GetType().GetMethod("Clear").Invoke(h,null);return "cleared";')


def open_():
    return cs(AID + 'UI.WndMgr.Show<UI.UIActvGuildRegatta>(new UI.UIActivityData{ActivityId=aid,CfgId=m.GetActivityData(aid).cfgID});return "open "+aid;')


def close():
    return cs('UI.WndMgr.Hide<UI.UIConfirmPopup>(true);UI.WndMgr.Hide<UI.UIActvGuildRegattaBoard>(true);UI.WndMgr.Hide<UI.UIActvGuildRegatta>(true);return "closed";')


def top():
    return cs(BF + 'var w=UI.WndMgr.Get<UI.UIConfirmPopup>();var info="confirm="+(w!=null&&w.IsActive);'
              'if(w!=null&&w.IsActive){foreach(var p in new[]{"Root/Title","Root/Scroll View/Viewport/Content/Desc","Root/Btns/UIBtnCancel/title","Root/Btns/UIBtnConfirm/title"}){'
              'var tg=w.FindChild(p);var tr=tg==null?null:tg.transform;var tx=tr==null?null:tr.GetComponent<UnityEngine.UI.Text>();info+=" | "+p.Substring(p.LastIndexOf("/")+1)+"="+(tx==null?"?":tx.text)+(tr==null?"":(tr.gameObject.activeInHierarchy?"":"(hidden)"));}}'
              'var b=UI.WndMgr.Get<UI.UIActvGuildRegattaBoard>();if(b!=null&&b.IsActive){info+=" | board sel="+b.GetType().GetField("mSelType",bf).GetValue(b)+"#"+b.GetType().GetField("mSelSlot",bf).GetValue(b);}'
              'var mw=UI.WndMgr.Get<UI.UIActvGuildRegatta>();info+=" | main="+(mw!=null&&mw.IsActive);return info;')


def click(n):
    node = 'UIBtnCancel' if n == '1' else 'UIBtnConfirm'
    return cs(BF + 'var w=UI.WndMgr.Get<UI.UIConfirmPopup>();if(w==null)return "no popup";var go=w.FindChild("Root/Btns/%s");if(go==null)return "no btn";'
              'var ev=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);'
              'UnityEngine.EventSystems.ExecuteEvents.Execute(go,ev,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "clicked %s";' % (node, node))


if __name__ == '__main__':
    c = sys.argv[1]
    a = sys.argv[2:]
    print({'info': info, 'join': join, 'gm': lambda: gm(a[0]), 'after': lambda: after(a[0]), 'reset': reset, 'open': open_,
           'close': close, 'top': top, 'click': lambda: click(a[0])}[c]() if c in ('gm', 'after', 'click') else
          {'info': info, 'join': join, 'reset': reset, 'open': open_, 'close': close, 'top': top}[c]())
