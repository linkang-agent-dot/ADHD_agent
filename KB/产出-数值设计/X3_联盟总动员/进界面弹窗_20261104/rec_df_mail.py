# -*- coding: utf-8 -*-
"""远航赛 df 复验第 2 段（补发邮件）：活动 17:14 结束后，打开邮件→系统页→点开「公会远航赛奖励补发」看附件。
接 rec_df.py reissue（结束前加分达档不领 + 等结束，那段帧另行出 raw_reissue_part1.mp4）。"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
sys.path.insert(0, HERE)
import x3_actv_shot as s  # noqa: E402
import x3_game_rec as rec  # noqa: E402
import x3_review_rec as rr  # noqa: E402
import drv  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\进界面弹窗_20261104\df复验_20261104'
SHOTS = os.path.join(HERE, 'shots_df')

TAB = r'''var w=UI.WndMgr.Get<UI.UIMail>();var go=w.FindChild("content/centre_other/TabCtr/LayoutTab/3");if(go==null)return "no tab";
var ev=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);
UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(go,ev,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "tab sys";'''
CLICK = r'''UI.WndMgr.Hide<UI.UIMailDetail>(true);
foreach(var box in new[]{0,1,2,3,4,5,6}){var d=TFW.TgsHelper.Instance.GetMailBriefs(box);if(d==null)continue;
 foreach(var kv in d){var b=kv.Value;if(b.Title=="公会远航赛奖励补发"){
  UI.WndMgr.ShowAsSub(typeof(UI.UIMail),typeof(UI.UIMailDetail),new UI.UIMailDetailData(){MailBrief=b});
  return "shown box="+box+" id="+kv.Key;}}}
return "not found";'''
DETAIL = r'''var w=UI.WndMgr.Get<UI.UIMailDetail>();if(w==null||!w.IsActive)return "detail not shown";var sb=new System.Text.StringBuilder();int n=0;
foreach(var t in w.FindChild("content")!=null?w.FindChild("content").GetComponentsInChildren<UnityEngine.UI.Text>(false):new UnityEngine.UI.Text[0]){
 sb.Append(t.name).Append("=").Append(t.text.Replace("\n"," ")).Append(" || ");if(++n>25)break;}
return "detail "+sb.ToString();'''


def main():
    log = []
    raw = os.path.join(OUT, 'frames_mail')
    rec.start(raw, fps=24, width=720)
    m = rr.Marker()
    time.sleep(1)
    m.mark('活动已结束（17:14 本地服）', '服务端日志：GuildRegatta unclaimed reissue player:30978 … rewards:937001,937002,937003,938011…（节点档+通行证三列未领档）')
    time.sleep(2)
    m.mark('打开邮件 → 系统页', '收到「公会远航赛奖励补发」（模板 101109）')
    log.append(drv.cs('UI.WndMgr.Hide<UI.UIConfirmPopup>(true);UI.WndMgr.Hide<UI.UIActvGuildRegattaBoard>(true);'
                      'UI.WndMgr.Hide<UI.UIActvGuildRegatta>(true);UI.WndMgr.Hide<UI.UIMailDetail>(true);UI.WndMgr.Hide<UI.UIMail>(true);UI.WndMgr.Show<UI.UIMail>();return "mail";'))
    time.sleep(2.5)
    log.append(drv.cs(TAB.replace('\n', ' ')))
    time.sleep(3)
    s.shot(os.path.join(SHOTS, '8_补发邮件列表.png'))
    m.mark('点开补发邮件', '附件 = 达档未领的公会节点档 + 通行证免费/远航/船长三列奖励，一封汇总')
    log.append(drv.cs(CLICK.replace('\n', ' ')))
    time.sleep(4)
    log.append(drv.cs(DETAIL.replace('\n', ' ')))
    s.shot(os.path.join(SHOTS, '9_补发邮件详情.png'))
    time.sleep(6)
    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw_mail.mp4')
    log.append(rec.build(raw, raw_mp4))
    out = os.path.join(OUT, '远航赛df复验_结束补发邮件_20261104.mp4')
    log.append(rr.compose(raw_mp4, m.steps, out, title='公会远航赛 · dev_festival 复验：活动结束补发未领奖励',
                          rules=['结束前：GM 个人分 +600、联盟分 +3000，达档不领（见 raw_reissue_part1.mp4）',
                                 '结束时服务端把达档未领的节点档 + 通行证三列汇总成一封邮件补发',
                                 '已领的档不补；补发后记为已领，不会重复',
                                 '邮件模板 101109「通用活动奖励补发」，ActvOnline 109401 MailID=101109']))
    with open(os.path.join(HERE, 'rec_df_log_mail.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(str(x) for x in log))
    for x in log:
        print(str(x)[:300])


if __name__ == '__main__':
    main()
