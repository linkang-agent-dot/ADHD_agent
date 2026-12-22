# -*- coding: utf-8 -*-
"""!5083 组榜录屏第 2 段：打开邮件 → 个人榜排名奖励邮件（模板 1000063「本组第N名」）详情。接 rec_group_rank.py。"""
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
import rec_df  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\进界面弹窗_20261104\组榜_20261104'
FIND = r'''foreach(var box in new[]{0,1,2,3,4,5,6}){var d=TFW.TgsHelper.Instance.GetMailBriefs(box);if(d==null)continue;
 foreach(var kv in d){var b=kv.Value;if(b.MailTemplateNo==1000063){
  UI.WndMgr.Hide<UI.UIMailDetail>(true);
  UI.WndMgr.ShowAsSub(typeof(UI.UIMail),typeof(UI.UIMailDetail),new UI.UIMailDetailData(){MailBrief=b});
  return "shown box="+box+" tpl=1000063 title="+b.Title;}}}
return "none";'''


def main():
    log = []
    rec_df.clear_push()
    log.append(drv.close())
    raw = os.path.join(OUT, 'frames_mail')
    rec.start(raw, fps=12, width=720)
    m = rr.Marker()
    time.sleep(1)
    m.mark('打开邮件', '结算后 Center 按组只发一次个人榜奖励（日志：SendRankSpecialRewardMails RankUniqueId=2093_<groupId>，名单含 3 个公会的成员）')
    log.append(drv.cs('UI.WndMgr.Hide<UI.UIMailDetail>(true);UI.WndMgr.Hide<UI.UIMail>(true);UI.WndMgr.Show<UI.UIMail>();return "mail";'))
    time.sleep(3)
    m.mark('个人榜排名奖励邮件（模板 1000063）', '正文「…位于本组第N名…」，附件=该名次档奖励（名次奖档位不调，用户 11-04 定）')
    got = 'none'
    for _ in range(40):
        got = drv.cs(FIND.replace('\n', ' '))
        if got and got.startswith('shown'):
            break
        time.sleep(5)
    log.append(got)
    time.sleep(4)
    s.shot(os.path.join(HERE, 'shots_group', '2_本组第N名邮件.png'))
    time.sleep(5)
    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw_mail.mp4')
    log.append(rec.build(raw, raw_mp4))
    out = os.path.join(OUT, '远航赛个人榜组榜_结算邮件本组第N名_20261104.mp4')
    log.append(rr.compose(raw_mp4, m.steps, out, title='公会远航赛 · 个人榜改整组排名（!5083）· 结算邮件',
                          rules=['个人榜每组一张，结算按组只发一次', '邮件模板 1000063「位于本组第N名」', '接上一段：同组同榜 + 立即结算']))
    for x in log:
        print(str(x)[:300])


if __name__ == '__main__':
    main()
