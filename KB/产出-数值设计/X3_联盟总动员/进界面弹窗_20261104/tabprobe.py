import sys, time, drv
CL = r'''var w=UI.WndMgr.Get<UI.UIMail>();var go=w.FindChild("content/centre_other/TabCtr/LayoutTab/TABIDX");if(go==null)return "no tab";
var ev=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);
UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(go,ev,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "tab TABIDX clicked";'''
LS = r'''var w=UI.WndMgr.Get<UI.UIMail>();var sb=new System.Text.StringBuilder();int n=0;
foreach(var t in w.FindChild("content").GetComponentsInChildren<UnityEngine.UI.Text>(false)){
 var path=t.name;var q=t.transform.parent;int d=0;while(q!=null&&d<4){path=q.name+"/"+path;q=q.parent;d++;}
 if(path.Contains("TabCtr"))continue; sb.Append(path).Append(" = ").Append(t.text.Replace("\n"," ")).Append(" || "); if(++n>30)break;}
return sb.ToString();'''
for i in sys.argv[1:]:
    print(drv.cs(CL.replace('TABIDX', i).replace('\n', ' ')))
    time.sleep(2)
    print(drv.cs(LS.replace('\n', ' ')))
