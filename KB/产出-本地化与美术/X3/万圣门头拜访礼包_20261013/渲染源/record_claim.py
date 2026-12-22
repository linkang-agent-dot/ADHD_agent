# -*- coding: utf-8 -*-
"""补录：每日领取万圣邀请函（直接调 ItemUnitView.onClick 回调），然后合进总片。"""
import os, sys, time
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_game_rec as rec
import x3_actv_shot as s
import x3_review_rec as rr

OUT = r'D:\x3_review\万圣门头礼包_20261013'
RAW = os.path.join(OUT, 'raw_claim')
AID = '7696085811848019968'

CLAIM = r'''
object view=null;
foreach(var mb in UnityEngine.Object.FindObjectsOfType<UnityEngine.MonoBehaviour>()){
  if(mb.GetType().Name=="ItemUnitView"){ var p=mb.transform; bool under=false; while(p!=null){ if(p.name=="BtnInvitation"){under=true;break;} p=p.parent; } if(under){view=mb;break;} }
}
if(view==null){
  // ItemUnitView 可能不是 MonoBehaviour：从 UIActvVisitPack 实例字段取
  foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){ foreach(var t in a.GetTypes()){ if(t.Name=="WndMgr"){ } } }
  return "no view";
}
var f=view.GetType().GetField("onClick", System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic);
var pr=view.GetType().GetProperty("onClick");
object del = f!=null ? f.GetValue(view) : (pr!=null ? pr.GetValue(view) : null);
if(del==null) return "no onClick";
((System.Delegate)del).DynamicInvoke(view);
return "invoked";
'''

FIX_COLOR = ('int n=0; foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.UI.Text>()){ if(t.name=="PackDesc"){ '
             'UnityEngine.Color c; UnityEngine.ColorUtility.TryParseHtmlString("#FFE9C2", out c); t.color=c; n++; }} return "color "+n;')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'probe':
        print(s.call(CLAIM.replace('((System.Delegate)del).DynamicInvoke(view);', ''))[0])
        sys.exit()
    rec.start(RAW, fps=24, width=540)
    m = rr.Marker()
    time.sleep(1.0)
    m.mark('每日领取万圣邀请函（领取前）', '邀请函格子在发光=今日未领')
    print(s.call(FIX_COLOR)[0])
    time.sleep(3)
    m.mark('点击领取', '服务端 ActivityVisitPackReceiveDailyRewardReq → 获得万圣邀请函 ×5')
    print(s.call(CLAIM)[0])
    time.sleep(5)
    rec.stop()
    time.sleep(2)
    raw_mp4 = os.path.join(OUT, 'raw_claim.mp4')
    rec.build(RAW, raw_mp4)
    print(rr.compose(raw_mp4, m.steps, os.path.join(OUT, '万圣拜访_每日领邀请函_本地服录屏.mp4'), title='万圣拜访：每日领取邀请函（本地服 3080）',
                     rules=['配置=dev_festival（MR !3608+!3611）', '回执以服务端日志为准']))
