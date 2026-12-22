import drv
C = r'''var w=UI.WndMgr.Get<UI.UIMail>();var sb=new System.Text.StringBuilder();
foreach(var t in w.FindChild("content").GetComponentsInChildren<UnityEngine.UI.Text>(false)){
 if(t.name!="lab_name"||t.text!="公会远航赛奖励补发")continue;
 var q=t.transform;for(int d=0;d<5&&q!=null;d++,q=q.parent){
  foreach(var l in q.GetComponents<TFW.EventTriggerListener>()){
   sb.Append(q.name).Append(" listener; ");
   var ev=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);
   l.OnPointerClick(ev); return "invoked on "+q.name+" depth "+d;}}
 return "no listener: "+sb.ToString();}
return "not found";'''
print(drv.cs(C.replace('\n', ' ')))
import time; time.sleep(2.5)
print(drv.cs('var w=UI.WndMgr.Get<UI.UIMailDetail>();return "detail="+(w!=null&&w.IsActive);'))
