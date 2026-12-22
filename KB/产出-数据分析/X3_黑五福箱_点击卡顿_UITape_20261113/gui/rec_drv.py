# -*- coding: utf-8 -*-
"""福箱 !5543 录屏驱动：按屏幕坐标走 EventSystem 射线点到最上层节点（不直调回调），读运行时状态。
走 x3_actv_shot.call（与 x3_game_rec 同一 Unity bridge，每次新连接）。"""
import sys, time, json
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as s

BF = 'System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.FlattenHierarchy'
PRE = ('var BF=%s;var ui=UI.WndMgr.Get(typeof(UI.UIActvCrafting)) as UI.UIActvCrafting;'
       'UnityEngine.GameObject go=ui==null?null:(UnityEngine.GameObject)typeof(UI.UIBase).GetProperty("GameObject",BF).GetValue(ui);') % BF


def call(code):
    r = s.call((PRE + code).replace('\n', ' '))
    if r[0] is None:
        raise RuntimeError(r[1][:600])
    return r[0]


def center(rel):
    """福箱界面下某节点的屏幕中心（像素，左下原点）"""
    return call('''var t=go.transform.Find("%s") as UnityEngine.RectTransform;if(t==null)return "none";
var cs=new UnityEngine.Vector3[4];t.GetWorldCorners(cs);var cam=go.GetComponentInParent<UnityEngine.Canvas>().rootCanvas.worldCamera;
var a=UnityEngine.RectTransformUtility.WorldToScreenPoint(cam,cs[0]);var b=UnityEngine.RectTransformUtility.WorldToScreenPoint(cam,cs[2]);
return ((int)((a.x+b.x)/2))+","+((int)((a.y+b.y)/2));''' % rel)


def tap(x, y):
    """射线命中最上层节点后发 down/up/click；返回命中节点路径"""
    return call('''var es=UnityEngine.EventSystems.EventSystem.current;var pd=new UnityEngine.EventSystems.PointerEventData(es){position=new UnityEngine.Vector2(%d,%d),button=UnityEngine.EventSystems.PointerEventData.InputButton.Left};
var rs=new System.Collections.Generic.List<UnityEngine.EventSystems.RaycastResult>();es.RaycastAll(pd,rs);if(rs.Count==0)return "nohit";
var h=rs[0].gameObject;pd.pointerCurrentRaycast=rs[0];pd.pointerPressRaycast=rs[0];pd.pressPosition=pd.position;pd.clickTime=UnityEngine.Time.unscaledTime;pd.clickCount=1;
var d=UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(h,pd,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);pd.pointerPress=d??UnityEngine.EventSystems.ExecuteEvents.GetEventHandler<UnityEngine.EventSystems.IPointerClickHandler>(h);pd.rawPointerPress=h;
UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(h,pd,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);
UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(h,pd,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);
string p=h.name;var x=h.transform.parent;int n=0;while(x!=null&&n<4){p=x.name+"/"+p;x=x.parent;n++;}return p;''' % (x, y))


TAP_CS = '''var es=UnityEngine.EventSystems.EventSystem.current;var pd=new UnityEngine.EventSystems.PointerEventData(es){position=new UnityEngine.Vector2(X,Y),button=UnityEngine.EventSystems.PointerEventData.InputButton.Left};
var rs=new System.Collections.Generic.List<UnityEngine.EventSystems.RaycastResult>();es.RaycastAll(pd,rs);string hp="nohit";if(rs.Count>0){var h=rs[0].gameObject;hp=h.transform.parent.name+"/"+h.name;pd.pointerCurrentRaycast=rs[0];pd.pointerPressRaycast=rs[0];pd.pressPosition=pd.position;pd.clickTime=UnityEngine.Time.unscaledTime;pd.clickCount=1;
var d=UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(h,pd,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);pd.pointerPress=d??UnityEngine.EventSystems.ExecuteEvents.GetEventHandler<UnityEngine.EventSystems.IPointerClickHandler>(h);pd.rawPointerPress=h;
UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(h,pd,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(h,pd,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);}'''


def arm_tap_during_anim(x, y, delay=0.3, anim='Open'):
    """挂一次性 update 回调：检测到开箱动画 anim 开始后 delay 秒，在 Unity 内部按 (x,y) 射线点击；结果写 AppDomain 'fubox_armed'。"""
    tap = TAP_CS.replace('X', str(x)).replace('Y', str(y))
    code = '''var dom=System.AppDomain.CurrentDomain;dom.SetData("fubox_armed","armed");var f=typeof(UI.UIActvCrafting).GetField("mPlayingAnimID",BF);float seen=-1f;
UnityEditor.EditorApplication.CallbackFunction cb=null;cb=()=>{var u=UI.WndMgr.Get(typeof(UI.UIActvCrafting)) as UI.UIActvCrafting;if(u==null)return;var a=f.GetValue(u) as string;float now=UnityEngine.Time.realtimeSinceStartup;
if(seen<0){if(a=="%s")seen=now;return;}if(now-seen<%sf)return;UnityEditor.EditorApplication.update-=cb;string before=a??"null";
%s
var a2=f.GetValue(u) as string;dom.SetData("fubox_armed","hit="+hp+";animBefore="+before+";animAfterSameFrame="+(a2??"null")+";dtFromAnimStart="+(now-seen).ToString("F2"));};
UnityEditor.EditorApplication.update+=cb;return "armed";''' % (anim, delay, tap)
    return call(code)


def arm_measure(key='fubox_dur'):
    """挂一次性回调：测下一段开箱动画（Open）从开始到结束的时长，写 AppDomain key。"""
    code = '''var dom=System.AppDomain.CurrentDomain;dom.SetData("%s","waiting");var f=typeof(UI.UIActvCrafting).GetField("mPlayingAnimID",BF);float seen=-1f;
UnityEditor.EditorApplication.CallbackFunction cb=null;cb=()=>{var u=UI.WndMgr.Get(typeof(UI.UIActvCrafting)) as UI.UIActvCrafting;if(u==null)return;var a=f.GetValue(u) as string;float now=UnityEngine.Time.realtimeSinceStartup;
if(seen<0){if(a=="Open")seen=now;return;}if(a==null){UnityEditor.EditorApplication.update-=cb;dom.SetData("%s",(now-seen).ToString("F2"));}};
UnityEditor.EditorApplication.update+=cb;return "measuring";''' % (key, key)
    return call(code)


def get_data(key):
    return call('return (System.AppDomain.CurrentDomain.GetData("%s") as string)??"none";' % key)


def armed_result():
    return call('return (System.AppDomain.CurrentDomain.GetData("fubox_armed") as string)??"none";')


def close_skin_preview():
    xy = call('''var sp=UI.WndMgr.Get(typeof(UI.UIHeroSkinPreview)) as UI.UIHeroSkinPreview;if(sp==null||!sp.IsActive)return "none";var g=(UnityEngine.GameObject)typeof(UI.UIBase).GetProperty("GameObject",BF).GetValue(sp);
var t=g.transform.Find("Root/Btn/UIBtnUse") as UnityEngine.RectTransform;var cs=new UnityEngine.Vector3[4];t.GetWorldCorners(cs);var cam=g.GetComponentInParent<UnityEngine.Canvas>().rootCanvas.worldCamera;
var a=UnityEngine.RectTransformUtility.WorldToScreenPoint(cam,cs[0]);var b=UnityEngine.RectTransformUtility.WorldToScreenPoint(cam,cs[2]);return ((int)((a.x+b.x)/2))+","+((int)((a.y+b.y)/2));''')
    if xy == 'none':
        return 'none'
    x, y = map(int, xy.split(','))
    return tap(x, y)


def state():
    return call('''var f=typeof(UI.UIActvCrafting).GetField("mPlayingAnimID",BF);var m=go.transform.Find("Root/Sp_Mask");
var sp=UI.WndMgr.Get(typeof(UI.UIHeroSkinPreview)) as UI.UIHeroSkinPreview;string skin="-";
if(sp!=null&&sp.IsActive){var d=typeof(UI.UIBase<UI.UIHeroSkinPreviewData>).GetProperty("Data",BF).GetValue(sp) as UI.UIHeroSkinPreviewData;skin=d==null?"?":d.SkinID.ToString();}
var sel=typeof(UI.UIActvCrafting).GetField("mSupremePreviewSelected",BF).GetValue(ui);
return "anim="+(f.GetValue(ui)??"null")+";mask="+m.gameObject.activeSelf+";keys="+Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(1242)+";skinPreview="+skin+";supremeTab="+sel;''')


if __name__ == '__main__':
    for n in ['Root/Animation/Bottom/BtnCraft', 'Root/Animation/FeatureEntries/AdvanceTab/Base', 'Root/Animation/FeatureEntries/AdvanceTab/Advance', 'Root/Animation/Middle/FlyRoot', 'Root/HeroTapArea']:
        print(n, center(n))
    print(state())
