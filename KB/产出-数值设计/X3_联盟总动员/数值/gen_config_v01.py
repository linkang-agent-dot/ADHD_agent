# -*- coding: utf-8 -*-
"""公会远航赛（ActvType=93）配置生成器：读 model_v01 / tasks_v01 的数值 → 写 7 张 ActvGuildRegatta__*.tsv。
用法：python gen_config_v01.py <x3仓 gdconfig/tsv 目录>
数值改了就改 model/tasks 脚本再重跑，禁止手改生成出来的 tsv。
表结构见 KB X3_联盟总动员/16_协议与表结构_草案_20261008.md §四。

🟡 占位（上线前必须换掉）：
- REWARD_PLACEHOLDER：奖励节点 / 通行证 / 名次奖的 Reward 还没建，先挂一个现役 Reward
- PACK_*：远航 / 船长通行证礼包还没建，填 0
- 名次奖组（SpecialRewardSettlement）还没建，段位表填 0
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_v01 as M  # noqa: E402
import tasks_v01 as T  # noqa: E402

REWARD_PLACEHOLDER = 786051
PACK_VOYAGE = 0
PACK_CAPTAIN = 0
RANK_PERSONAL = 2093
RANK_UNION = 2094
RANK_MAIL_PERSONAL = 1000018   # 沿用现役跨服个人榜名次奖模板（RankCfg 124 同款：活动名/分/名次）
RANK_MAIL_UNION = 1000053      # 沿用现役跨服联盟榜名次奖模板（RankCfg 2022 同款）

CONTENT_ID = 9301
LINE_KEY = 1          # 联赛线 key：跨期不变，段位历史按它存
LEAGUE_GROUP = 9301
SHIP_GROUP = 9331
ACTIVE_GROUP = 9341
PASS_GROUP = 9351
POOL_P_LOW, POOL_U_LOW, POOL_P_HIGH, POOL_U_HIGH, POOL_ICE = 9311, 9312, 9313, 9314, 9315

# 段位表：跨服版按 12 §三 的说明「换回 P2 结构」——名次/组容量用 P2 线上值，积分线用 X3 值
LEAGUE_NAMES = ['青铜', '白银', '黄金', '史诗', '传说']
UNION_SLOTS = [17, 21, 25, 29, 29]
UP_SCORE = [40000, 55000, 65000, 75000, 0]
UP_RANK = [999999, 4, 2, 2, 0]
DOWN_SCORE = [0, 15000, 20000, 25000, 30000]
DOWN_RANK = [0, 2, 4, 2, 2]
GROUP_MAX = [12, 12, 12, 12, 12]
GROUP_MIN = [1, 6, 6, 6, 6]   # 青铜下限 1：小组不冻结升段（08 §5.3.4）
PERSONAL_SLOTS = 2
PERSONAL_REFRESH, UNION_REFRESH = 5, 60
PERSONAL_CD, UNION_CD = 5 * 60, 60 * 60
PREVIEW_MINUTES = 60
JOIN_CITY_LEVEL, JOIN_MEMBER_MIN = 10, 15   # P1 待拍，先用 P2 锚
ICE_BREAK_COUNT = 3
SHIP_CAPTAINS = [0, 1, 3, 6, 12]
SHIP_REFRESH = [0, 1, 2, 3, 4]
LIMIT_MIN = {1: 8 * 60, 2: 24 * 60, 3: 48 * 60}
VOYAGE_EXTRA_CHANCE = M.PASS_CHANCE
VOYAGE_REFRESH = 5


def table(path, cols, rows):
    """cols: (flag, type, ref, comment, cn, en)"""
    lines = ['\t'.join(c[i] for c in cols) for i in range(6)]
    for r in rows:
        lines.append('\t'.join('' if v is None else str(v) for v in r))
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    print('[OK] %s %d rows' % (os.path.basename(path), len(rows)))


def C(en, cn, typ='int', ref='', comment='', flag='cs'):
    return (flag, typ, ref, comment, cn, en)


def task_rows():
    tasks = T.build()
    out = []
    ice = []

    def add(pool, idx, t, weight, high):
        n, _, _ = T.size(t['m'], t['unit'], t['q'], high)
        full = 1 if '满级忽略：建筑' in t['note'] else 2 if '满级忽略：科研' in t['note'] else 0
        out.append([pool * 1000 + idx, pool, t['tt'], t['p1'], '', n, 1, LIMIT_MIN[t['q']], weight,
                    t['pts'], t['q'], full, 1, '', t['name'].split('：')[0]])

    # build() 没带 unit / m，回 TASKS 原表补
    meta = {}
    for cat, name, tt, p1, m, unit, qs, pools, note in T.TASKS:
        for q in qs:
            meta.setdefault((cat, tt, p1, q, note), (m, unit))
    for t in tasks:
        t['m'], t['unit'] = meta[(t['cat'], t['tt'], t['p1'], t['q'], t['note'])]

    for pool_name, (low, high_pool) in (('个人', (POOL_P_LOW, POOL_P_HIGH)), ('公会', (POOL_U_LOW, POOL_U_HIGH))):
        w = T.weights(tasks, pool_name)
        for pool, high in ((low, False), (high_pool, True)):
            idx = 0
            for t in tasks:
                if id(t) not in w:
                    continue
                idx += 1
                add(pool, idx, t, max(1, round(w[id(t)] * 10000)), high)
                if pool == POOL_P_LOW and t['q'] == 1 and len(ice) < 6:
                    ice.append(t)
            cw = sum(c[4] for c in T.C_TASKS)
            for price, pp, q, pts, cwt in T.C_TASKS:
                idx += 1
                out.append([pool * 1000 + idx, pool, 901, pp, '', 1, 1, LIMIT_MIN[q],
                            max(1, round(T.C_SHARE * cwt / cw * 10000)), pts, q, 0, 3, '',
                            '购买 1 个 $%s 及以上价位的礼包' % price])
    for i, t in enumerate(ice, 1):
        add(POOL_ICE, i, t, 1, False)
    return out


def main(tsv_dir):
    pre = os.path.join(tsv_dir, 'ActvGuildRegatta__')

    table(pre + 'ActvGuildRegatta.tsv', [
        C('ID', '编号', comment='ActvOnline.ContentID 引用'),
        C('LineKey', '联赛线', comment='跨期不变；段位历史按它存，换皮新期沿用同一个值'),
        C('PreviewMinutes', '预告期分钟', comment='活动开始后这段时间只能撕票，到点 Center 分组；iGame 部署开始时间要提前这么多'),
        C('JoinCityLevel', '入场主城等级'),
        C('JoinMemberMin', '入场联盟人数下限'),
        C('BuyChancePrices', '买次数钻石价', 'int[]', comment='第 N 次买的价格，长度=本期上限'),
        C('LeagueGroup', '段位组', ref='ActvGuildRegattaLeague.LeagueGroup'),
        C('IceBreakPool', '破冰池', comment='-1=无；新玩家前 IceBreakCount 次个人槽优先出没做过的'),
        C('IceBreakCount', '破冰次数'),
        C('ShipGroup', '船阶段组', ref='ActvGuildRegattaShip.ShipGroup'),
        C('ActiveGroup', '活跃度组', ref='ActvGuildRegattaActive.ActiveGroup'),
        C('PassGroup', '通行证组', ref='ActvGuildRegattaPass.PassGroup'),
        C('VoyagePackID', '远航通行证礼包', comment='0=未配'),
        C('CaptainPackID', '船长通行证礼包', comment='0=未配；只有船长计入船队人数'),
        C('VoyageExtraChance', '通行证加参赛次数'),
        C('VoyageRefreshBonus', '通行证加个人刷新'),
        C('PersonalRankID', '个人榜', comment='RankCfg，catalog 12，ID=groupId'),
        C('UnionRankID', '联盟榜', comment='RankCfg，catalog 18，ID=groupId'),
        C('PersonalRankMail', '个人榜名次奖邮件', ref='MailTemplate', comment='RankCfg 不自动发奖（MailID 须为 0），名次奖由 Center 按段位发，模板放这里'),
        C('UnionRankMail', '联盟榜名次奖邮件', ref='MailTemplate', comment='联盟榜奖由各服联盟实体发给首个联盟是本盟的撕票成员'),
        C('备注', '备注', 'string', flag=''),
    ], [[CONTENT_ID, LINE_KEY, PREVIEW_MINUTES, JOIN_CITY_LEVEL, JOIN_MEMBER_MIN,
         '|'.join(str(x) for x in M.BUY_PRICES), LEAGUE_GROUP, POOL_ICE, ICE_BREAK_COUNT, SHIP_GROUP,
         ACTIVE_GROUP, PASS_GROUP, PACK_VOYAGE, PACK_CAPTAIN, VOYAGE_EXTRA_CHANCE, VOYAGE_REFRESH,
         RANK_PERSONAL, RANK_UNION, RANK_MAIL_PERSONAL, RANK_MAIL_UNION, 'v0.1 生成；礼包/奖励为占位']])

    nodes, leagues = [], []
    for i, lg in enumerate(M.LEAGUES):
        lv = i + 1
        node_group = 9320 + lv
        high = lv >= 4
        ladder = M.UNION_LADDER + M.EXTRA.get(lg[0], [])
        k = 0
        for score, pmin in ladder:
            k += 1
            nodes.append([node_group * 100 + k, node_group, 2, score, pmin, REWARD_PLACEHOLDER, '公会档'])
        for name, score in M.titles(lg):
            k += 1
            nodes.append([node_group * 100 + k, node_group, 1, score, 0, REWARD_PLACEHOLDER, '称号 ' + name])
        leagues.append([LEAGUE_GROUP * 100 + lv, LEAGUE_GROUP, lv, LEAGUE_NAMES[i], '',
                        POOL_P_HIGH if high else POOL_P_LOW, POOL_U_HIGH if high else POOL_U_LOW, lg[1],
                        PERSONAL_SLOTS, UNION_SLOTS[i], PERSONAL_REFRESH, UNION_REFRESH, PERSONAL_CD, UNION_CD,
                        node_group, UP_RANK[i], UP_SCORE[i], DOWN_RANK[i], DOWN_SCORE[i], GROUP_MAX[i], GROUP_MIN[i],
                        0, 0])

    table(pre + 'ActvGuildRegattaLeague.tsv', [
        C('ID', '编号'),
        C('LeagueGroup', 'BD_段位组'),
        C('Level', '段位', comment='1 起；初始段位=最小 level；升降段按 level±1 反查'),
        C('Name', '段位名', 'string', comment='玩家可见名走 i18n 自动 key'),
        C('DK_Icon', '段位图标', 'string', flag='c'),
        C('PersonalPool', '个人任务池', ref='ActvGuildRegattaTask.Pool'),
        C('UnionPool', '联盟任务池', ref='ActvGuildRegattaTask.Pool'),
        C('UseTimes', '本期参赛次数'),
        C('PersonalSlots', '个人槽数'),
        C('UnionSlots', '联盟槽数'),
        C('PersonalRefreshLimit', '个人每日刷新'),
        C('UnionRefreshLimit', '联盟每日刷新'),
        C('PersonalRefreshCD', '个人刷新冷却秒'),
        C('UnionRefreshCD', '联盟刷新冷却秒'),
        C('NodeGroup', '奖励节点组', ref='ActvGuildRegattaNode.NodeGroup'),
        C('UpRank', '升段名次', comment='名次<=它 且 积分>=升段积分 才升；999999=只看积分'),
        C('UpScore', '升段积分'),
        C('DownRank', '降段名次', comment='倒数名次<它 且 积分<=降段积分上限 才降；0=不降'),
        C('DownScore', '降段积分上限'),
        C('GroupMax', '组人数上限'),
        C('GroupMin', '组人数下限', comment='组内联盟数<它整组不升不降（0 分照样降）'),
        C('PersonalRankReward', '个人名次奖组', comment='SpecialRewardSettlement.GroupId；0=未配'),
        C('UnionRankReward', '联盟名次奖组', comment='SpecialRewardSettlement.GroupId；0=未配'),
    ], leagues)

    table(pre + 'ActvGuildRegattaTask.tsv', [
        C('ID', '编号'),
        C('Pool', 'BD_任务池'),
        C('TaskType', '任务类型', ref='TaskType'),
        C('Parameter1', '额外参数1'),
        C('Parameter2', '额外参数2'),
        C('Count', '任务计数'),
        C('PreTrace', '计数追踪起始点', comment='1=接取后才计数（本期行为一律 1）'),
        C('LimitMinutes', '限时分钟', comment='联盟任务超时进放弃名单'),
        C('Weight', '权重'),
        C('Score', '积分'),
        C('Quality', '品质', comment='1 普通 / 2 稀有 / 3 史诗'),
        C('FullLvlIgnore', '满级忽略', comment='0 无 / 1 建筑满级不能接 / 2 科研满级不能接'),
        C('ContentClass', '内容类', comment='1 A 活跃（吃活跃度加成）/ 2 B 导流 / 3 C 消费'),
        C('Jump', '跳转', ref='ItemObtain'),
        C('备注', '备注', 'string', flag=''),
    ], task_rows())

    table(pre + 'ActvGuildRegattaNode.tsv', [
        C('ID', '编号'),
        C('NodeGroup', 'BD_节点组'),
        C('Owner', '归属', comment='1 个人（看个人分）/ 2 联盟（看联盟分 + 个人分下限）'),
        C('Score', '积分门槛'),
        C('PersonalMin', '个人积分下限', comment='防搭便车；0=不限'),
        C('Reward', '奖励', ref='Reward'),
        C('备注', '备注', 'string', flag=''),
    ], nodes)

    table(pre + 'ActvGuildRegattaShip.tsv', [
        C('ID', '编号'),
        C('ShipGroup', 'BD_船阶段组'),
        C('Stage', '阶段'),
        C('CaptainNum', '船长人数', comment='历史累计船长人数达到即解锁外观，并按此档给全会刷新加成'),
        C('DK_Ship', '船图', 'string', flag='c'),
        C('DK_Sail', '帆图', 'string', flag='c'),
        C('Fx', '特效', 'string', flag='c'),
        C('RefreshBonus', '全会个人刷新加成'),
    ], [[SHIP_GROUP * 100 + s, SHIP_GROUP, s, SHIP_CAPTAINS[s], '', '', '', SHIP_REFRESH[s]] for s in range(5)])

    table(pre + 'ActvGuildRegattaActive.tsv', [
        C('ID', '编号'),
        C('ActiveGroup', 'BD_活跃度组'),
        C('CoverMin', '覆盖率下限', comment='万分比：完成过任务的撕票成员 / 撕票成员'),
        C('ScoreBonus', 'A类积分加成', comment='万分比'),
    ], [[ACTIVE_GROUP * 100 + i, ACTIVE_GROUP, int(c * 10000), int(b * 10000)]
        for i, (c, b) in enumerate(M.ACTIVE_TIERS, 1)])

    table(pre + 'ActvGuildRegattaPass.tsv', [
        C('ID', '编号'),
        C('PassGroup', 'BD_通行证组'),
        C('Level', '等级'),
        C('Score', '个人积分门槛'),
        C('FreeReward', '免费奖励', ref='Reward'),
        C('VoyageReward', '远航奖励', ref='Reward'),
        C('CaptainReward', '船长奖励', ref='Reward'),
    ], [[PASS_GROUP * 100 + i, PASS_GROUP, i, s, REWARD_PLACEHOLDER, REWARD_PLACEHOLDER, REWARD_PLACEHOLDER]
        for i, s in enumerate(M.PASS_TRACK, 1)])


if __name__ == '__main__':
    main(sys.argv[1])
