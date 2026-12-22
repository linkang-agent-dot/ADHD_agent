# -*- coding: utf-8 -*-
"""!5083 远航赛个人榜改「整组排名」实机录屏（一条连续 MP4，左游戏右说明）。
前置：主仓已按 D:/X3_regatta_rankgroup_live_20261104/live_feed.py 叠 Center 新代码 + 本单配置；Play 已登录 30978；
本期实例已部署并撕票；同组他盟成员 uid 已查好（见 OTHERS）。
用法：python rec_group_rank.py <activityId> <groupId>
"""
import os
import sys
import time
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = r'C:\ADHD_agent\KB\方法论\tools'
sys.path.insert(0, TOOLS)
sys.path.insert(0, HERE)
import x3_actv_shot as s  # noqa: E402
import x3_game_rec as rec  # noqa: E402
import x3_review_rec as rr  # noqa: E402
import drv  # noqa: E402
import rec_df  # noqa: E402  (clear_push)

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\进界面弹窗_20261104\组榜_20261104'
SHOTS = os.path.join(HERE, 'shots_group')
# 同组另外 3 个公会各挑 1 名成员（REPL 读 ServerUnion.MembersMeta.Members）
OTHERS = [('7694546332360376427', 'Ironreef275238 成员', 1500),
          ('7694546336655343637', '同组公会B 成员', 900),
          ('7694546336655344069', '同组公会C 成员', 300)]
LOG = []


def note(k, v):
    LOG.append((time.strftime('%H:%M:%S'), k, str(v)))
    print(k, str(v)[:300])


def gm(args, sid=True):
    cmd = ['python', os.path.join(TOOLS, 'x3_gm.py')] + (['--sid', '3080'] if sid else ['--csid', '65']) + ['--wait', '12', args]
    r = subprocess.run(cmd, capture_output=True, timeout=180)
    return r.stdout.decode('utf-8', 'replace').strip().splitlines()[-2:] if r.stdout else r.stderr.decode('utf-8', 'replace')[-200:]


RANKTXT = r'''var w=UI.WndMgr.Get<UI.UIActvGuildRegattaRank>();if(w==null||!w.IsActive)return "rank not shown";
var sb=new System.Text.StringBuilder();int n=0;
foreach(var t in w.FindChild("content")!=null?w.FindChild("content").GetComponentsInChildren<UnityEngine.UI.Text>(false):new UnityEngine.UI.Text[0]){
 if(string.IsNullOrEmpty(t.text))continue; sb.Append(t.text.Replace("\n"," ")).Append(" | "); if(++n>60)break;}
return sb.ToString();'''
MAILFIND = r'''foreach(var box in new[]{0,1,2,3,4,5,6}){var d=TFW.TgsHelper.Instance.GetMailBriefs(box);if(d==null)continue;
 foreach(var kv in d){var b=kv.Value;if(b.Title!=null&&b.Title.Contains("公会远航赛")&&b.Title.Contains("排名奖励")){
  UI.WndMgr.Hide<UI.UIMailDetail>(true);
  UI.WndMgr.ShowAsSub(typeof(UI.UIMail),typeof(UI.UIMailDetail),new UI.UIMailDetailData(){MailBrief=b});
  return "shown box="+box+" title="+b.Title;}}}
return "none";'''


def main(aid, gid):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    note('close', drv.close())
    rec_df.clear_push()
    raw = os.path.join(OUT, 'frames')
    rec.start(raw, fps=12, width=720)
    m = rr.Marker()
    time.sleep(1)

    m.mark('同组 5 个公会共用一张个人榜', 'Center 查看分组：本组 5 个公会的 personalRankId 全是 groupId（每组一张个人榜）')
    note('groups', gm('!gm GMGuildRegattaGroups %s' % aid, sid=False))
    time.sleep(2)

    m.mark('本公会 + 同组另外 3 个公会的成员加功勋', '30978（本公会）+600；同组另 3 个公会成员各写入组榜 1500 / 900 / 300（服务端 REPL 调 RankMeta，离线机器人成员；另一公会成员此前已有 50）')
    note('self', drv.gm('GMGuildRegattaAddPersonalScore 600'))
    for uid, who, sc in OTHERS:
        r = subprocess.run(['python', os.path.join(HERE, 'rank_write.py'), uid, '2093', gid, str(sc)], capture_output=True, timeout=200)
        note('other %s' % uid, r.stdout.decode('utf-8', 'replace').strip()[-120:])
    time.sleep(2)

    m.mark('打开远航赛 → 排名 → 个人榜', '同一张榜上能看到 4 个不同公会的成员，按功勋排名；我的名次=组内名次')
    rec_df.clear_push()
    note('open_main', drv.open_())
    time.sleep(1.5)
    note('close_popup', drv.cs('UI.WndMgr.Hide<UI.UIConfirmPopup>(true);return "ok";'))
    note('rank', drv.cs(drv.AID + 'UI.UIActvGuildRegattaRank.OpenPersonalOnce=true;'
                        'UI.WndMgr.Show<UI.UIActvGuildRegattaRank>(new UI.UIActivityData{ActivityId=aid,CfgId=m.GetActivityData(aid).cfgID});return "rank";'))
    time.sleep(4)
    note('rank_text', drv.cs(RANKTXT.replace('\n', ' ')))
    s.shot(os.path.join(SHOTS, '1_组内个人榜.png'))
    time.sleep(4)

    m.mark('立即结算（Center GM）', '升降段 + 个人榜名次奖：按组取前 50 名，每组只发一次；奖励邮件随机延迟 10 秒~5 分钟到达')
    note('settle', gm('!gm GMGuildRegattaSettle %s' % aid, sid=False))
    rec_df.clear_push()
    note('close', drv.close())

    got = 'none'
    for _ in range(80):
        got = drv.cs(MAILFIND.replace('\n', ' '))
        if got and got.startswith('shown'):
            break
        time.sleep(5)
    note('mail', got)
    m.mark('收到个人榜排名奖励邮件', '模板 1000063：「…位于本组第N名…」，附件=该名次档奖励')
    time.sleep(5)
    s.shot(os.path.join(SHOTS, '2_本组第N名邮件.png'))
    time.sleep(5)
    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw.mp4')
    note('build', rec.build(raw, raw_mp4))
    out = os.path.join(OUT, '远航赛个人榜组榜_同组同榜与结算邮件_20261104.mp4')
    note('compose', rr.compose(raw_mp4, m.steps, out, title='公会远航赛 · 个人榜改整组排名（!5083）',
                               rules=['个人榜：每组一张（ID=groupId），本组所有参赛成员按功勋一起排',
                                      '结算：按组取前 50 名发名次奖，每组只发一次（原来每个公会各发一次）',
                                      '邮件 1000063：「位于本组第N名」；名次奖档位不调（用户 11-04 定）',
                                      '测试手段：GM 加功勋 / GM 立即结算；Center 叠 !5083 代码，本单配置']))


if __name__ == '__main__':
    try:
        main(sys.argv[1], sys.argv[2])
    finally:
        with open(os.path.join(HERE, 'rec_group_rank_log.txt'), 'w', encoding='utf-8') as f:
            for t, k, v in LOG:
                f.write('%s\t%s\t%s\n' % (t, k, v))
