# -*- coding: utf-8 -*-
"""公会远航赛 实机录屏（10-21）：任务板（个人 + 联盟）、每类专属图标、点开任务看详情；重开几期让整板重抽。
前置：本地服 3080 + Center 65，Unity Play 已登录 30978，109401 一期已部署 + 已撕票 + 已分组（Center GMGuildRegattaMatch）。
用法：python 实机测试_录屏_20261021.py <activityId> [重开期数=2]
产物：D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\实机测试_20261021\\ 下 frames/、raw.mp4、验收_任务板.mp4
"""
import os
import subprocess
import sys
import time

T = r'C:\ADHD_agent\KB\方法论\tools'
sys.path.insert(0, T)
import x3_actv_shot as s  # noqa: E402
import x3_flow_shot as f  # noqa: E402
import x3_game_rec as rec  # noqa: E402
import x3_review_rec as rr  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\实机测试_20261021'
RAW = os.path.join(OUT, 'frames')
GM = os.path.join(T, 'x3_gm.py')
WANT = [  # (描述, TaskType, Parameter1 或 None)  点开详情的顺序
    ('建筑加速', 441, None), ('招募加速', 443, None), ('使用高级木板', 440, 55100), ('使用英雄美酒', 440, 7001), ('使用驯养经验', 440, 1142),
    ('击败海兽', 451, None), ('海妖集结', 4003, None), ('买礼包', 901, None), ('使用同游票', 440, 140033), ('消耗传奇英雄信物', 444, 4),
    ('约会抽卡', 800, None), ('黑市鉴定', 621, None), ('捐公会银币', 466, None), ('声望增长', 332, None),
]


def cs(code):
    return s.call(code)[0]


def board_list(aid):
    """返回 [(类型 'P'/'U', 槽, TaskType, Parameter1)]"""
    r = cs('var d=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetGuildRegattaData(%dL);if(d==null)return "";var sb=new System.Text.StringBuilder();'
           'for(int i=0;i<d.personalTasks.Count;i++){var c=GameCommon.Cfg.CActvGuildRegattaTask.I(d.personalTasks[i].cfgId);if(c!=null)sb.Append("P,"+i+","+c.TaskType+","+c.Parameter1+";");}'
           'if(d.unionData!=null)for(int i=0;i<d.unionData.tasks.Count;i++){var c=GameCommon.Cfg.CActvGuildRegattaTask.I(d.unionData.tasks[i].cfgId);if(c!=null)sb.Append("U,"+i+","+c.TaskType+","+c.Parameter1+";");}'
           'return sb.ToString();' % aid)
    out = []
    for part in (r or '').split(';'):
        if part:
            k, i, tt, p1 = part.split(',')
            out.append((k, int(i), int(tt), int(p1)))
    return out


def _sr_code():
    return ('var w=UI.WndMgr.Get<UI.UIActvGuildRegattaBoard>();if(w==null)return "no wnd";var bf=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;'
            'var ul=(System.Collections.IList)w.GetType().GetField("mUnionTiles",bf).GetValue(w);'
            'var g0=(UnityEngine.GameObject)ul[0].GetType().GetField("Go").GetValue(ul[0]);var sr=g0.GetComponentInParent<UnityEngine.UI.ScrollRect>(true);')


def scroll(pos):
    """联盟任务区滚动到 pos（1=顶 0=底）"""
    return cs(_sr_code() + 'if(sr==null)return "no scroll";sr.verticalNormalizedPosition=%sf;return "scroll";' % pos)


def click_tile(kind, slot):
    field = 'mPersonalTiles' if kind == 'P' else 'mUnionTiles'
    return cs(_sr_code() + 'var list=(System.Collections.IList)w.GetType().GetField("%s",bf).GetValue(w);var tile=list[%d];'
              'w.GetType().GetMethod("OnTileClick",bf).Invoke(w,new object[]{tile});'
              'var go=(UnityEngine.GameObject)tile.GetType().GetField("Go").GetValue(tile);'
              'if(sr!=null&&go.GetComponentInParent<UnityEngine.UI.ScrollRect>(true)==sr){UnityEngine.Canvas.ForceUpdateCanvases();var c=sr.content;var vp=sr.viewport!=null?sr.viewport:(UnityEngine.RectTransform)sr.transform;'
              'float h=c.rect.height-vp.rect.height;if(h>0){var rt=(UnityEngine.RectTransform)go.transform;float y=-c.InverseTransformPoint(rt.position).y-rt.rect.height*0.5f-vp.rect.height*0.5f;'
              'sr.verticalNormalizedPosition=UnityEngine.Mathf.Clamp01(1f-y/h);}}return "clicked";' % (field, slot))


def gm(cmd, center=False):
    args = ['python', '-X', 'utf8', GM] + (['--csid', '65'] if center else ['--sid', '3080']) + ['--wait', '10', cmd]
    return subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.strip().splitlines()[-2:]


def new_period():
    """下掉当前期 → 重新部署 → 撕票 → 分组，返回新 activityId"""
    gm('!gm GMRemoveCrossServerActivityByCfgId 109401', center=True)
    time.sleep(8)
    print('deploy', gm('!gm GMDeployAsArkByCfgId 109401 7200 3080', center=True))
    aid = 0
    for _ in range(30):
        time.sleep(2)
        r = cs('var ids=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetActivityIdsByCfgID(109401);return string.Join(",",ids);')
        if r:
            aid = int(r.split(',')[-1])
            break
    cs('Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReqGuildRegattaJoin(%dL);return "join";' % aid)
    time.sleep(4)
    print('match', gm('!gm GMGuildRegattaMatch %d' % aid, center=True))
    time.sleep(6)
    return aid


def tour(aid, m, seen, label):
    s.close_all()
    s.open_actv(aid)
    time.sleep(3)
    f.show('UIActvGuildRegattaBoard', 'UIActivityData', {'ActivityId': aid, 'CfgId': 109401})
    time.sleep(3)
    board = board_list(aid)
    nu = sum(1 for b in board if b[0] == 'U')
    m.mark(f'{label}·任务板', f'个人 {sum(1 for b in board if b[0] == "P")} 格 + 联盟 {nu} 格；每类任务一张专属图标')
    time.sleep(4)
    for pos in ('0.5', '0'):
        scroll(pos)
        m.mark(f'{label}·联盟任务往下翻', '联盟池已覆盖个人池：道具消耗、同游票等也会出现在联盟任务里')
        time.sleep(3)
    scroll('1')
    time.sleep(1)
    for name, tt, p1 in WANT:
        if name in seen:
            continue
        hit = next((b for b in board if b[2] == tt and (p1 is None or b[3] == p1)), None)
        if not hit:
            continue
        click_tile(hit[0], hit[1])
        seen.add(name)
        m.mark(f'{label}·{name}', '点开看详情：图标、要求数量、积分、品质底板')
        time.sleep(3.5)
    return board


def main():
    aid = int(sys.argv[1])
    reopen = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(['powershell', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(T, 'unity_focus.ps1')], capture_output=True)
    seen, all_types = set(), set()
    rec.start(RAW, fps=24, width=540)
    m = rr.Marker()
    for k in range(reopen + 1):
        if k > 0:
            s.close_all()
            aid = new_period()
        board = tour(aid, m, seen, f'第 {k + 1} 期')
        all_types |= {(b[2], b[3] if b[2] in (440, 444, 901) else 0) for b in board}
    s.close_all()
    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw.mp4')
    rec.build(RAW, raw_mp4)
    print(rr.compose(raw_mp4, m.steps, os.path.join(OUT, '验收_任务板.mp4'), title='公会远航赛 · 任务板（10-21 数值定版）',
                     rules=['每类任务一张专属图标（买礼包=礼盒，使用钻石=钻石，道具消耗=道具本图）',
                            '联盟任务池覆盖个人池全部任务', '已删任务（竞技场、珍宝舰队、开拓航道、商店四类、招募/升级英雄、黑市售卖、使用玫瑰）不再出现']))
    print('看到的任务类别', len(all_types), sorted(all_types))
    print('点开详情', sorted(seen))
    print('LAST_AID', aid)


if __name__ == '__main__':
    main()
