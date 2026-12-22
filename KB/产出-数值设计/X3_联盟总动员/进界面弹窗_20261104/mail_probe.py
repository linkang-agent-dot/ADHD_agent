# -*- coding: utf-8 -*-
"""打开邮件界面，列出可见文字（找补发邮件那一条），可选点开第 N 条。python mail_probe.py [list|open <idx>]"""
import sys
import drv

LIST = r'''var sb=new System.Text.StringBuilder();int n=0;
foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.UI.Text>()){
 if(!t.gameObject.activeInHierarchy)continue;
 var path=t.name;var q=t.transform.parent;int d=0;
 while(q!=null&&d<7){path=q.name+"/"+path;q=q.parent;d++;}
 if(!path.Contains("Mail"))continue;
 sb.Append(path).Append(" = ").Append(t.text.Replace("\n"," ")).Append(" || ");
 if(++n>40)break;}
return sb.ToString();'''

OPEN = r'''var items=new System.Collections.Generic.List<UnityEngine.Transform>();
foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.RectTransform>()){
 if(!t.gameObject.activeInHierarchy)continue;
 if(t.name.StartsWith("UIMailItem")||t.name.StartsWith("MailItem")) items.Add(t);}
items.Sort((a,b)=>b.position.y.CompareTo(a.position.y));
if(items.Count<=IDX)return "items="+items.Count;
var go=items[IDX].gameObject;
var ev=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);
UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(go,ev,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);
return "clicked "+go.name+" of "+items.Count;'''


def show_mail():
    return drv.cs('UI.WndMgr.Hide<UI.UIConfirmPopup>(true);UI.WndMgr.Hide<UI.UIActvGuildRegattaBoard>(true);'
                  'UI.WndMgr.Hide<UI.UIActvGuildRegatta>(true);UI.WndMgr.Show<UI.UIMail>();return "mail";')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'list':
        print(show_mail())
        import time
        time.sleep(2.5)
        print(drv.cs(LIST.replace('\n', ' ')))
    elif a[0] == 'open':
        print(drv.cs(OPEN.replace('IDX', a[1]).replace('\n', ' ')))
