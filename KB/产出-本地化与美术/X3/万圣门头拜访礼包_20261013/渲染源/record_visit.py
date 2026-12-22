# -*- coding: utf-8 -*-
"""录：万圣拜访门头礼包界面（本地服 3080 / 30978）。"""
import os, sys, time
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_game_rec as rec
import x3_actv_shot as s
import x3_review_rec as rr

OUT = r'D:\x3_review\万圣门头礼包_20261013'
RAW = os.path.join(OUT, 'raw')
AID = '7696085811848019968'

FIX_COLOR = ('int n=0; foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.UI.Text>()){ if(t.name=="PackDesc"){ '
             'UnityEngine.Color c; UnityEngine.ColorUtility.TryParseHtmlString("#FFE9C2", out c); t.color=c; n++; }} return "color "+n;')

def click(path_suffix):
    code = ('var root=UnityEngine.GameObject.Find("UIActvVisitPack"); if(root==null){foreach(var g in UnityEngine.Object.FindObjectsOfType<UnityEngine.RectTransform>()){if(g.name.StartsWith("UIActvVisitPack")){root=g.gameObject;break;}}}'
            'if(root==null) return "no root"; var tr=root.transform.Find("%s"); if(tr==null){ foreach(var x in root.GetComponentsInChildren<UnityEngine.Transform>(true)){ if(x.name=="%s"){tr=x;break;} } }'
            'if(tr==null) return "no node"; var ev=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);'
            'UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(tr.gameObject, ev, UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler); return "clicked "+tr.name;') % (path_suffix, path_suffix.split('/')[-1])
    r, _ = s.call(code)
    print('click', path_suffix, '->', r)

rec.start(RAW, fps=24, width=540)
m = rr.Marker()
time.sleep(1.0)
m.mark('打开拜访活动「万圣之约」', '背景=南瓜门头万圣背景；阶段奖励 10/20/30/50 次各 5 把万圣夜钥匙')
os.system('python "%s" "%s" visit_rec=%s --wait 2.5 >nul 2>&1' % (r'C:\ADHD_agent\KB\方法论\tools\x3_actv_shot.py', os.path.join(OUT, 'shots'), AID))
print(s.call(FIX_COLOR)[0])
time.sleep(5)
m.mark('每日领取万圣邀请函', '邀请函图标=万圣邀请函，每日 5 张')
click('Root/Animation/Content/BtnInvitation')
time.sleep(4)
m.mark('礼包 211172「南瓜糖果屋」', '$99.99：横梁/地板/墙纸三件 + 钻石 5 万 + VIP 500；礼包图 v3 飘带加宽、描述改浅色')
print(s.call(FIX_COLOR)[0])
time.sleep(5)
rec.stop()
time.sleep(2)
raw_mp4 = os.path.join(OUT, 'raw.mp4')
rec.build(RAW, raw_mp4)
print(rr.compose(raw_mp4, m.steps, os.path.join(OUT, '万圣拜访门头礼包_本地服录屏.mp4'), title='万圣拜访门头礼包（本地服 3080）',
                 rules=['配置=dev_festival@4b9a36d（MR !3608+!3611）', '服务端日志已验：开活动/发礼包奖励解锁三件门头/邀请函回收']))
