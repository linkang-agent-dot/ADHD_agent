# -*- coding: utf-8 -*-
"""远航赛原生化 · 运行档连续录屏（11-17，Unity 第 5 棒）。
前置：主仓已 overlay 本分支 15 文件；Play 已登录 30978；109401 一期已部署、撕票、分组（黄金组 5 盟），
      组内公会分 45000/36000/28000/15000/6000，个人 1300（军衔 4 档；首录时 1000），普通通行证。
操作：页签/按钮一律 rt_input.tap（屏幕坐标射线命中后派发），底栏用 rt_input.drag 逐帧拖。
测试手段（只在本地服/本次 Play）：军衔晋升 = 主页开着时 GM 加个人分跨档（代码自己弹）；
      本期功勋只在赛季结束后弹 ⇒ WndMgr.Show 直接打开；任务完成 = GM FinishTask。
产出：D:\\KB_录屏过程稿\\...\\v5_落地\\运行档_20261117\\ 原始帧 + raw.mp4 + 成片；整页截图 D:\\X3_v5_runtime\\<prefab>.png
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
T = r'C:\ADHD_agent\KB\方法论\tools'
sys.path.insert(0, T)
sys.path.insert(0, HERE)
sys.path.insert(0, r'C:\ADHD_agent\KB\产出-数值设计\X3_联盟总动员\进界面弹窗_20261104')
import x3_actv_shot as s  # noqa: E402
import x3_game_rec as rec  # noqa: E402
import x3_review_rec as rr  # noqa: E402
import rt_input as ri  # noqa: E402
import rec_df  # noqa: E402
import drv  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\风格并排评审_20261114\v5_落地\运行档_20261117'
SHOTS = r'D:\X3_v5_runtime'
MAIN = 'UIActvGuildRegatta'
BAR = 'Root/TabBar/TabScroll/Viewport/Content/'
VIEW = 'Root/TabBar/TabScroll/Viewport'  # 拖拽从视口中心起手（页签可能已滑出视口，11-17 首录踩过）
LOG = []


def log(k, v):
    LOG.append({'t': time.strftime('%H:%M:%S'), 'k': k, 'v': v})
    print(k, '→', v, flush=True)


def gm(cmd):
    r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(T, 'x3_gm.py'), '--sid', '3080', '--wait', '10', cmd],
                       capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8')).stdout.decode('utf-8', 'replace')
    return ' '.join(l for l in r.splitlines() if l.strip() and not l.startswith(('>', '#')))[-200:]


def shot(name):
    p = os.path.join(SHOTS, name + '.png')
    s.shot(p)
    log('shot', p)


def tap(win, path, wait=1.2):
    r = ri.tap(win, path)
    log('tap %s/%s' % (win, path), r)
    time.sleep(wait)
    return r


def texts(win, path):
    return ri.cs(ri.ROOT % (win, path) + 'var q="";foreach(var t in n.GetComponentsInChildren<TFW.UI.TFWText>())q+=t.name+"="+t.text+"; ";return q;')


def lift_report():
    out = {}
    for k in ['Race', 'Task', 'Reward', 'Rank', 'Fleet', 'Merit']:
        out[k] = ri.node(MAIN, BAR + 'Tab_%s/Img' % k).split(' sp=')[0] + ' | txt ' + ri.node(MAIN, BAR + 'Tab_%s/Txt' % k).split(' sp=')[0]
    return out


def top_windows():
    return ri.cs('var l=new System.Collections.Generic.List<string>();foreach(var tr in UnityEngine.Object.FindObjectsOfType<UnityEngine.RectTransform>()){'
                 'if(tr.name.Contains("[state: Shown"))l.Add(tr.name.Split((char)32)[0]);}return string.Join(",",l);')


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    rec_df._patch_clear()
    drv.close()
    time.sleep(1)
    rec_df.clear_push()
    raw = os.path.join(OUT, 'frames')
    rec.start(raw, fps=24, width=540)
    m = rr.Marker()

    # 1 主页 + 底栏真拖 + G 上抬
    m.mark('打开远航赛主页', 'GM 已开 109401（黄金组 5 公会），本号排第 2')
    drv.open_()
    time.sleep(2.5)
    shot('UIActvGuildRegatta')
    log('lift@race', lift_report())
    m.mark('真拖底栏 → 左滑到底', 'ScrollRect 横向；左滑露出 排名/船队/功勋')
    log('drag', ri.drag(MAIN, VIEW, -520, 0, 26))
    log('content', ri.node(MAIN, 'Root/TabBar/TabScroll/Viewport/Content'))
    time.sleep(0.8)
    m.mark('真拖底栏 → 右滑回原位')
    log('drag', ri.drag(MAIN, VIEW, 520, 0, 26))
    log('content', ri.node(MAIN, 'Root/TabBar/TabScroll/Viewport/Content'))
    time.sleep(0.8)

    # 2 任务：Q 底格子 可接 → 接取 → 完成
    m.mark('点「任务」页签', 'G：选中页签图标上抬 6、文字上抬 3')
    tap(MAIN, BAR + 'Tab_Task', 2)
    log('lift@task', lift_report())
    shot('UIActvGuildRegattaBoard')
    m.mark('点个人任务第 2 格 → 接取', 'H：任务格 Q 底可接态 → 进行中')
    tap('UIActvGuildRegattaBoard', 'Root/PersonalGrid/Tile(Clone)[1]')
    log('sel', texts('UIActvGuildRegattaBoard', 'Root/SelectedPanel'))
    tap('UIActvGuildRegattaBoard', 'Root/SelectedPanel/BtnRow/BtnAction', 2)
    log('sel after accept', texts('UIActvGuildRegattaBoard', 'Root/SelectedPanel'))
    shot('UIActvGuildRegattaBoard_accepted')
    m.mark('GM 完成当前任务', '测试手段：GMGuildRegattaFinishTask；格子转「可领取」')
    log('gm finish', gm('!gm @30978 GMGuildRegattaFinishTask'))
    time.sleep(2.5)
    rec_df.clear_push()
    tap('UIActvGuildRegattaBoard', 'Root/PersonalGrid/Tile(Clone)[1]')
    log('sel after finish', texts('UIActvGuildRegattaBoard', 'Root/SelectedPanel'))
    shot('UIActvGuildRegattaBoard_done')

    # 3 奖励
    m.mark('点「奖励」页签', '奖励行运行时生成')
    tap(MAIN, BAR + 'Tab_Reward', 2)
    shot('UIActvGuildRegattaReward')

    # 4 排名（先左拖底栏把「排名」拖进视口）
    m.mark('左拖底栏，点「排名」', 'H：排名行模板')
    ri.drag(MAIN, VIEW, -520, 0, 26)
    tap(MAIN, BAR + 'Tab_Rank', 2.5)
    log('lift@rank', lift_report())
    shot('UIActvGuildRegattaRank')
    m.mark('排名 · 切个人榜')
    tap('UIActvGuildRegattaRank', 'Root/Tab_Personal', 2)
    shot('UIActvGuildRegattaRank_personal')
    tap('UIActvGuildRegattaRank', 'Root/Tab_Union', 1.5)

    # 5 名次奖励（E 缎带 + 联赛页签选中态）
    m.mark('点「名次奖励」', 'E：第 1/2/3 名用现役缎带奖章，4 名后照旧字底')
    tap('UIActvGuildRegattaRank', 'Root/BtnReward', 2)
    shot('UIActvGuildRegattaRankReward')
    log('rr rows', ri.children('UIActvGuildRegattaRankReward', 'Root/RowScroll/Content'))
    m.mark('名次奖励 · 切「青铜」联赛页签', 'H：联赛页签选中态（选中原色、未选压灰）')
    tap('UIActvGuildRegattaRankReward', 'Root/League1', 1.5)
    shot('UIActvGuildRegattaRankReward_L1')
    m.mark('名次奖励 · 切个人榜')
    tap('UIActvGuildRegattaRankReward', 'Root/Tab_Personal', 1.5)
    shot('UIActvGuildRegattaRankReward_personal')
    tap('UIActvGuildRegattaRankReward', 'Root/BtnClose', 1.5)

    # 6 船队（B：「!」规则 + N级 + 填充；阶段名 4 个）
    m.mark('点「船队」页签', 'B：等级条左端「!」规则钮 +「N级」；4 个阶段名')
    tap(MAIN, BAR + 'Tab_Fleet', 2.5)
    log('lift@fleet', lift_report())
    log('fleet merit', texts('UIActvGuildRegattaFleet', 'Root/Img_MeritBg'))
    log('fleet fill', ri.node('UIActvGuildRegattaFleet', 'Root/Img_MeritBg/Img_LvFill'))
    log('fleet texts', texts('UIActvGuildRegattaFleet', 'Root'))
    shot('UIActvGuildRegattaFleet')
    m.mark('点等级条「!」', 'B：打开活动规则（与主页右上「!」同一个规则页）')
    tap('UIActvGuildRegattaFleet', 'Root/Img_MeritBg/Btn_Rule', 2)
    log('top after rule', top_windows())
    shot('Fleet_rule')
    rule = [w for w in top_windows().split(',') if 'Rule' in w]
    log('rule windows', rule)
    for w in rule:
        log('close rule', __import__('x3_ui_click').back(w))
    time.sleep(1.2)

    # 7 功勋
    m.mark('点「功勋」页签')
    tap(MAIN, BAR + 'Tab_Merit', 2)
    shot('UIActvGuildRegattaMerit')

    # 8 段位介绍
    m.mark('右拖底栏，回「远航赛」→ 点段位横幅', '段位介绍弹窗')
    ri.drag(MAIN, VIEW, 520, 0, 26)
    tap(MAIN, BAR + 'Tab_Race', 2)
    tap(MAIN, 'Root/BtnLeague', 2)
    shot('UIActvGuildRegattaLeague')
    tap('UIActvGuildRegattaLeague', 'Root/BtnClose', 1.5)

    # 9 军衔晋升（F：叠在主页上的黑色底带）
    m.mark('GM 加个人分 +300 跨军衔 5 档', 'F：主页开着时晋升窗由代码自己弹，看黑色底带叠在主页上')
    log('gm add', gm('!gm @30978 GMGuildRegattaAddPersonalScore 300'))
    for _ in range(12):
        time.sleep(0.5)
        if 'MeritUp' in top_windows():
            break
    log('top', top_windows())
    time.sleep(1.5)
    shot('UIActvGuildRegattaMeritUp')
    tap('UIActvGuildRegattaMeritUp', 'Root/BtnOk', 1.5)

    # 10 本期功勋（E 缎带）
    m.mark('打开本期功勋', '测试手段：WndMgr.Show（正式只在赛季结束弹）；E：前三行缎带')
    drv.cs(drv.AID + 'UI.WndMgr.Show<UI.UIActvGuildRegattaSeasonMerit>(new UI.UIActivityData{ActivityId=aid,CfgId=m.GetActivityData(aid).cfgID});return "sm";')
    time.sleep(2.5)
    shot('UIActvGuildRegattaSeasonMerit')
    tap('UIActvGuildRegattaSeasonMerit', 'Root/BtnClose', 1.5)
    m.mark('结束')
    time.sleep(1)

    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw.mp4')
    rec.build(raw, raw_mp4)
    json.dump({'steps': m.steps, 'log': LOG}, open(os.path.join(OUT, 'run_log.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    final = os.path.join(OUT, '远航赛原生化_运行档_20261117.mp4')
    rr.compose(raw_mp4, m.steps, final, title='公会远航赛 · 原生化运行档（11-17）',
               rules=['真点 = 屏幕坐标射线命中后派发；底栏真拖逐帧', 'B「!」规则+N级 · E 前三缎带 · G 选中上抬', 'F 晋升底带 · H 运行时行/格/页签'])
    print('FINAL', final)


if __name__ == '__main__':
    main()
