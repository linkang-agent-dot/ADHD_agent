# -*- coding: utf-8 -*-
"""俱乐部互动 QTE 实机驱动（共享 Unity Play 中，经 Unity bridge 执行 C#）。

用法：python drive_qte.py <子命令> [参数]
  state                 打印 QTE 状态机当前状态 / 当前停点 / 成片时间
  gm <uid>              客户端通道发 GM：加英雄 1047、解锁 104702/104703、两层互动设为已解锁
  open                  打开俱乐部（艾琳娜 1047，直接落至尊档）
  layer <n>             点第 n 层互动按钮（1 共饮 / 2 耳语 / 3 亲昵）
  tap | swipe <dir> | hold <秒>
                        往 QTE 触摸层注入真实 UGUI 指针事件（ExecuteEvents，带画布摄像机），
                        走的是正式的坐标换算与手势判定代码，不是直接调状态机
  shot <png>            截 GameView

手势坐标：取 TouchCatcher 矩形中心为起点；滑动距离 = 触摸区高度 × 0.2（判定阈值是 dist×0.6=0.072）。
"""
import os
import sys

sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as s  # noqa: E402

PRE = (
    'var club=UI.WndMgr.Get<UI.UIHeroClub>();'
    'var bf=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public;'
)


def call(code):
    r = s.call(code.replace('\n', ' '))
    return r[0] if isinstance(r, (list, tuple)) else r


def state():
    return call(PRE + r'''
if(club==null) return "no club";
var p=typeof(UI.UIHeroClub).GetField("mQtePlayer",bf).GetValue(club) as UI.HeroClubQtePlayer;
if(p==null) return "no qte player";
var root=typeof(UI.UIHeroClub).GetField("mGoCgVideoRoot",bf).GetValue(club) as UnityEngine.GameObject;
var st=p.CurrentStep;
return p.CurrentState+" step="+(st==null?"-":st.kind+"@"+st.stop)+" t="+Render.RVideoPlayer.GetEmbedVideoTime(root).ToString("F2");''')


def gm(uid):
    cmds = ['GMAddHero 1047', 'GMUnlockHeroSkin 104702', 'GMUnlockHeroSkin 104703',
            'GMHeroClubSetInteractLayerUnlock 1047 0 1']
    out = []
    for c in cmds:
        out.append(call('GMDebug.GMDebug.Instance.DispatchGM("%s"); return "sent %s";' % (c, c)))
    return out


def open_club():
    return call(r'''
UI.WndMgr.Show<UI.UIHeroClub>(new UI.UIHeroClubData{ heroCfgID=1047, showAdvanceTab=true });
return "show";''')


def layer(n):
    return call(PRE + r'''
if(club==null) return "no club";
var m=typeof(UI.UIHeroClub).GetMethod("OnClickInteractLayer",bf);
m.Invoke(club,new object[]{%d});
return "clicked layer %d";''' % (n, n))


def _pointer(kind_code):
    """kind_code：在已准备好 go(TouchCatcher)、ev(PointerEventData)、c(起点) 的上下文里执行的 C#。"""
    return call(PRE + r'''
if(club==null) return "no club";
var view=typeof(UI.UIHeroClub).GetField("mQteView",bf).GetValue(club);
if(view==null) return "no view";
var go=view.GetType().GetField("mTouchCatcher",bf).GetValue(view) as UnityEngine.GameObject;
if(go==null||!go.activeInHierarchy) return "touch catcher inactive";
var rt=(UnityEngine.RectTransform)go.transform;
var canvas=go.GetComponentInParent<UnityEngine.Canvas>().rootCanvas;
var cam=canvas.renderMode==UnityEngine.RenderMode.ScreenSpaceOverlay?null:canvas.worldCamera;
var ray=canvas.GetComponent<UnityEngine.UI.GraphicRaycaster>();
var corners=new UnityEngine.Vector3[4]; rt.GetWorldCorners(corners);
var lo=UnityEngine.RectTransformUtility.WorldToScreenPoint(cam,corners[0]);
var hi=UnityEngine.RectTransformUtility.WorldToScreenPoint(cam,corners[2]);
var c=(lo+hi)*0.5f; float hpx=hi.y-lo.y;
var es=UnityEngine.EventSystems.EventSystem.current;
var rr=new UnityEngine.EventSystems.RaycastResult{ gameObject=go, module=ray, screenPosition=c };
UnityEngine.EventSystems.PointerEventData Ev(UnityEngine.Vector2 pos){ var e=new UnityEngine.EventSystems.PointerEventData(es){ position=pos, pressPosition=c, pointerPressRaycast=rr, pointerCurrentRaycast=rr }; return e; }
''' + kind_code)


def tap():
    return _pointer(r'''
UnityEngine.EventSystems.ExecuteEvents.Execute(go,Ev(c),UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);
UnityEngine.EventSystems.ExecuteEvents.Execute(go,Ev(c+new UnityEngine.Vector2(2,1)),UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);
return "tap at "+c+" h="+hpx;''')


def swipe(direction):
    v = {'down': '0,-1', 'up': '0,1', 'left': '-1,0', 'right': '1,0'}[direction]
    return _pointer(r'''
var d=new UnityEngine.Vector2(%s)*hpx*0.2f;
UnityEngine.EventSystems.ExecuteEvents.Execute(go,Ev(c),UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);
for(int i=1;i<=6;i++) UnityEngine.EventSystems.ExecuteEvents.Execute(go,Ev(c+d*(i/6f)),UnityEngine.EventSystems.ExecuteEvents.dragHandler);
UnityEngine.EventSystems.ExecuteEvents.Execute(go,Ev(c+d),UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);
return "swipe %s from "+c+" by "+d;''' % (v, direction))


def hold_down():
    return _pointer(r'''
UnityEngine.EventSystems.ExecuteEvents.Execute(go,Ev(c),UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);
return "hold down at "+c;''')


def hold_up():
    return _pointer(r'''
UnityEngine.EventSystems.ExecuteEvents.Execute(go,Ev(c),UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);
return "hold up";''')


def shot(path):
    return s.shot(path) if hasattr(s, 'shot') else 'no shot helper'


if __name__ == '__main__':
    import time
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == 'state':
        print(state())
    elif cmd == 'gm':
        print(gm(args[0]))
    elif cmd == 'open':
        print(open_club())
    elif cmd == 'layer':
        print(layer(int(args[0])))
    elif cmd == 'tap':
        print(tap())
    elif cmd == 'swipe':
        print(swipe(args[0]))
    elif cmd == 'hold':
        print(hold_down())
        time.sleep(float(args[0]) if args else 1.4)
        print(hold_up())
    elif cmd == 'shot':
        print(shot(args[0]))
