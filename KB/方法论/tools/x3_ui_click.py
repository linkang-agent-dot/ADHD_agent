# -*- coding: utf-8 -*-
"""Unity Play 里按节点路径「点」一个按钮（录屏验收逐个打开子界面用，配 x3_actv_shot.py）。

用法：
  python x3_ui_click.py <窗口根名前缀> <相对路径>          # 点击；如 UIActvCrafting Root/Animation/Top/UIBtnGift
  python x3_ui_click.py --top                              # 列出当前最上层 5 个显示中的窗口名
  python x3_ui_click.py --back <窗口类型名>                # 关掉该窗口（WndMgr.Hide(string)）
做法：对节点依次派发 pointerDown → pointerUp → pointerClick（TFW 的 EventTriggerListener 有的挂 Click、有的挂 Down/Up）。
窗口根 = 名字以前缀开头、且「显示中」的 RectTransform（同名多实例取 activeInHierarchy 的）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_actv_shot as s

FIND_ROOT = ('UnityEngine.Transform root=null;foreach(var tr in UnityEngine.Object.FindObjectsOfType<UnityEngine.RectTransform>()){'
             'if(tr.name.StartsWith("%s")&&tr.gameObject.activeInHierarchy&&tr.name.Contains("Shown")){root=tr;break;}}'
             'if(root==null){foreach(var tr in UnityEngine.Object.FindObjectsOfType<UnityEngine.RectTransform>()){'
             'if(tr.name.StartsWith("%s")&&tr.gameObject.activeInHierarchy){root=tr;break;}}}')


def click(prefix, path):
    code = (FIND_ROOT % (prefix, prefix) +
            'if(root==null)return "no root";var n=root.Find("%s");if(n==null)return "no node";'
            'if(!n.gameObject.activeInHierarchy)return "node inactive";'
            'var es=UnityEngine.EventSystems.EventSystem.current;var ev=new UnityEngine.EventSystems.PointerEventData(es);'
            'ev.position=UnityEngine.RectTransformUtility.WorldToScreenPoint(null,n.position);'
            'UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(n.gameObject,ev,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);'
            'UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(n.gameObject,ev,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);'
            'UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(n.gameObject,ev,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);'
            'return "clicked "+root.name;') % path
    r, raw = s.call(code)
    return r if r is not None else raw[-400:]


def top():
    code = ('var l=new System.Collections.Generic.List<string>();foreach(var tr in UnityEngine.Object.FindObjectsOfType<UnityEngine.RectTransform>()){'
            'if(tr.name.Contains("[state: Shown"))l.Add(tr.name.Split(' + "' '" + ')[0]);}return string.Join(",",l);')
    return s.call(code)[0]


def back(name):
    """关掉指定类型名的窗口：WndMgr.Hide(string typeName, bool)"""
    code = ('foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){foreach(var y in a.GetTypes()){if(y.Name!="WndMgr")continue;'
            'foreach(var m in y.GetMethods()){var ps=m.GetParameters();if(m.Name=="Hide"&&ps.Length==2&&ps[0].ParameterType==typeof(string)){'
            'm.Invoke(null,new object[]{"%s",false});return "hidden %s";}}}}return "no Hide(string)";') % (name, name)
    return s.call(code)[0]


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--top':
        print(top())
    elif a and a[0] == '--back':
        print(back(a[1]))
    elif len(a) == 2:
        print(click(a[0], a[1]))
    else:
        print(__doc__)
