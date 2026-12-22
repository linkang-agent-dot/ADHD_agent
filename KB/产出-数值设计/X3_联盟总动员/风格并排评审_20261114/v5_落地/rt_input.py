# -*- coding: utf-8 -*-
"""远航赛运行档：Unity Play 里「真点 / 真拖」（走 EventSystem 射线命中，不按节点直发事件）。

tap(win, path)      取节点中心的屏幕坐标 → EventSystem.RaycastAll → 对最上层命中物派发 down/up/click。
                    返回命中物路径；命中的不是目标（或其子孙）= 被遮挡，原样报出来，不硬点。
drag(win, path, dx, dy, frames)
                    从节点中心起，用 EditorApplication.update 逐帧移动指针：
                    initializePotentialDrag → beginDrag → drag×N → endDrag（ScrollRect 惯性/回弹照常生效）。
node(win, path)     节点 anchoredPosition / 屏幕坐标 / active，用来核上抬值、滚动位置。
win = 窗口根节点名前缀（如 UIActvGuildRegatta），path = 根下相对路径。
"""
import os
import sys
import time

sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as s  # noqa: E402

ROOT = ('UnityEngine.Transform root=null;foreach(var tr in UnityEngine.Object.FindObjectsOfType<UnityEngine.RectTransform>()){'
        'if(tr.name.StartsWith("%s")&&tr.gameObject.activeInHierarchy&&(root==null||tr.name.Contains("Shown")))root=tr;}'
        # 路径段可写 Name[k] = 第 k 个（0 起）显示中的同名子节点（运行时克隆行都叫 xxx(Clone)）
        'if(root==null)return "no root";UnityEngine.Transform n=root;foreach(var seg in "%s".Split((char)47)){if(n==null)break;int b=seg.IndexOf((char)91);'
        'if(b<0){n=n.Find(seg);continue;}var nm=seg.Substring(0,b);int k=int.Parse(seg.Substring(b+1,seg.Length-b-2));UnityEngine.Transform hit=null;'
        'foreach(UnityEngine.Transform c in n){if(c.name==nm&&c.gameObject.activeSelf){if(k==0){hit=c;break;}k--;}}n=hit;}if(n==null)return "no node";'
        'var cv=n.GetComponentInParent<UnityEngine.Canvas>().rootCanvas;var cam=cv.renderMode==UnityEngine.RenderMode.ScreenSpaceOverlay?null:cv.worldCamera;'
        'var rtn=(UnityEngine.RectTransform)n;var sp=UnityEngine.RectTransformUtility.WorldToScreenPoint(cam,rtn.TransformPoint(rtn.rect.center));')

PATH_OF = ('System.Func<UnityEngine.Transform,string> PO=(t)=>{var q=t.name;var x=t.parent;int k=0;while(x!=null&&k<6){q=x.name+"/"+q;x=x.parent;k++;}return q;};')


def cs(code):
    r, raw = s.call(code)
    return r if r is not None else raw[-500:]


def tap(win, path):
    code = (ROOT % (win, path) + PATH_OF +
            'var es=UnityEngine.EventSystems.EventSystem.current;var ev=new UnityEngine.EventSystems.PointerEventData(es){position=sp,button=UnityEngine.EventSystems.PointerEventData.InputButton.Left};'
            'var hits=new System.Collections.Generic.List<UnityEngine.EventSystems.RaycastResult>();es.RaycastAll(ev,hits);'
            'if(hits.Count==0)return "miss@"+sp;var h=hits[0].gameObject;bool ok=h.transform==n||h.transform.IsChildOf(n);'
            'ev.pointerCurrentRaycast=hits[0];ev.pointerPressRaycast=hits[0];ev.pressPosition=sp;'
            'if(!ok)return "BLOCKED by "+PO(h.transform);'
            'var down=UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(h,ev,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);'
            'var clk=UnityEngine.EventSystems.ExecuteEvents.GetEventHandler<UnityEngine.EventSystems.IPointerClickHandler>(h);ev.pointerPress=down??clk;ev.rawPointerPress=h;'
            'UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(h,ev,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);'
            'if(clk!=null)UnityEngine.EventSystems.ExecuteEvents.Execute(clk,ev,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);'
            'return "tap "+PO(h.transform)+" @"+sp;')
    return cs(code)


def drag(win, path, dx, dy=0, frames=24):
    code = (ROOT % (win, path) + PATH_OF +
            'var es=UnityEngine.EventSystems.EventSystem.current;var ev=new UnityEngine.EventSystems.PointerEventData(es){position=sp,button=UnityEngine.EventSystems.PointerEventData.InputButton.Left};'
            'var hits=new System.Collections.Generic.List<UnityEngine.EventSystems.RaycastResult>();es.RaycastAll(ev,hits);if(hits.Count==0)return "miss";'
            'var h=hits[0].gameObject;var tgt=UnityEngine.EventSystems.ExecuteEvents.GetEventHandler<UnityEngine.EventSystems.IDragHandler>(h);if(tgt==null)return "no drag handler under "+PO(h.transform);'
            'ev.pointerPressRaycast=hits[0];ev.pointerCurrentRaycast=hits[0];ev.pressPosition=sp;ev.pointerDrag=tgt;'
            'UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(h,ev,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);'
            'UnityEngine.EventSystems.ExecuteEvents.Execute(tgt,ev,UnityEngine.EventSystems.ExecuteEvents.initializePotentialDrag);'
            # ☠ 和 EventSystem 一致：指针先移过拖动阈值，才 BeginDrag（ScrollRectFilter 在 BeginDrag 时按 press→当前位移方向决定转不转给 ScrollRect）
            'int i=0;int N=%d;var step=new UnityEngine.Vector2(%ff/N,%ff/N);UnityEditor.EditorApplication.CallbackFunction cb=null;'
            'cb=()=>{if(!UnityEngine.Application.isPlaying){UnityEditor.EditorApplication.update-=cb;return;}i++;ev.delta=step;ev.position+=step;'
            'if(i==1){ev.dragging=true;UnityEngine.EventSystems.ExecuteEvents.Execute(tgt,ev,UnityEngine.EventSystems.ExecuteEvents.beginDragHandler);}'
            'UnityEngine.EventSystems.ExecuteEvents.Execute(tgt,ev,UnityEngine.EventSystems.ExecuteEvents.dragHandler);'
            'if(i>=N){UnityEngine.EventSystems.ExecuteEvents.Execute(tgt,ev,UnityEngine.EventSystems.ExecuteEvents.endDragHandler);'
            'UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(h,ev,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);ev.dragging=false;UnityEditor.EditorApplication.update-=cb;}};'
            'UnityEditor.EditorApplication.update+=cb;return "drag "+PO(tgt.transform)+" from "+sp;') % (frames, dx, dy)
    r = cs(code)
    time.sleep(frames / 30 + 0.8)
    return r


def children(win, path):
    """容器下显示中的子节点名（运行时生成的行/格子用它取路径）。"""
    r = cs(ROOT % (win, path) + 'var l=new System.Collections.Generic.List<string>();foreach(UnityEngine.Transform c in n)if(c.gameObject.activeSelf)l.Add(c.name);return string.Join("|",l);')
    return r.split('|') if isinstance(r, str) and not r.startswith('no ') else []


def node(win, path):
    return cs(ROOT % (win, path) + 'return "act="+n.gameObject.activeInHierarchy+" ap="+rtn.anchoredPosition+" sp="+sp;')


if __name__ == '__main__':
    a = sys.argv[1:]
    print({'tap': lambda: tap(a[1], a[2]), 'node': lambda: node(a[1], a[2]),
           'drag': lambda: drag(a[1], a[2], float(a[3]), float(a[4]) if len(a) > 4 else 0)}[a[0]]())
