"""Build a reviewable Markdown priority proposal from inventory evidence, offline.

Run after inventory.py. Policy decisions are explicit below and do not assert game mechanics.
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EV = ROOT / 'evidence/20261116'

# priority / relevance (1..5; ? = not assessed) / topic to investigate, not a finding.
POLICY = {
    'wos': ('P0', 5, '跨三地区畅销信号；先查节日任务、主城/行军限定与抽奖兑换闭环'),
    'last_war': ('P0', 5, '军事生存与强养成参考；查节日阶段、限定外显的礼包/抽奖入口'),
    'lastz': ('P0', 5, '现代生存题材；查同一节日内限定外显与付费模块的组合'),
    'dark_war_survival': ('P0', 5, '末日生存方向；对照 Last Z 的节日模块与限定投放差异'),
    'last_asylum': ('P0', 5, '雷达已有热度且明文配置可得；查新竞品节日模块与限定内容'),
    'puzzles_and_survival': ('P0', 5, '美日畅销信号；查联动/节日限定与常驻活动的关系'),
    'Top-Force': ('P0', 5, '军事 SLG 且雷达有直接推荐；查限时活动与限定奖励投放'),
    'State_of_Survival': ('P0', 5, '已有周年折扣券完整先例，复用成本低；优先补限定外显投放链'),
    'TopHeroes': ('P1', 4, '已有配置可读；候选研究英雄/外显限定，热度本轮未命中'),
    'age_of_origins': ('P1', 5, '美日畅销命中；补节日阶段与成长资源/限定内容的组合'),
    'Lords_Mobile': ('P1', 4, '长期 SLG 参考；查节日商店、联动和限定外显，热度待补'),
    'puzzles_and_chaos': ('P1', 4, '同类商业化参照；查限定内容与节日活动货币'),
    'police_chief': ('P1', 4, '免费榜热度信号；题材不同，先确认是否有完整节日配置'),
    'tiles_survive': ('P1', 5, '末日生存且雷达推荐；新增养成线仅作限定奖励候选，不能当节日结论'),
    'infinity_kingdom': ('P1', 4, '奇幻 SLG 参考；查英雄/外显限定的来源和返场'),
    'rise_of_kingdoms': ('P1', 4, 'SLG 且美畅销命中；查节日积分、兑换与限定主城'),
    'survival_war': ('P1', 4, '生存题材候选，但已整理表有限；先核节日字段可读性'),
    'Z_Route': ('P1', 4, '免费与畅销均有信号；已整理表较少，先补活动原表定位'),
    'evony': ('P1', 4, '美畅销较高；查限定城堡/将领与节日模块组合'),
    'Foundation': ('P1', 4, '雷达推荐含庆典线索；科幻策略题材，优先确认限时奖励链'),
    'Last_Human': ('P1', 4, '末日题材候选；已有通用表，先确认节日配置是否可得'),
    'kinshot': ('P1', 5, '美区畅销信号（排名见同一快照热度列）；已找到旧版修正导出1735表，感恩链已拆，后续补新版本'),
    'X_Clash': ('P1', 4, '生存题材候选；有原表，热度映射有日区不同 ID 待核'),
    'sgbh_official': ('P1', 4, '国内畅销命中；查节日活动、限定外显与投放节奏'),
    'sgzzlb': ('P1', 4, '国内畅销靠前；整理表偏基础系统，先核节日配置能否取得'),
    'Top_Lords': ('P1', 4, '需求高：美日畅销前列；package_tables 当前仅 meta，不能当已可拆'),
    'warday': ('P1', 4, '军事题材候选，原表可得；热度本轮未命中'),
    'warline': ('P1', 5, '需求高：雷达首推且免费榜靠前；配置目录当前只有索引/元数据'),
    'lands_of_jail': ('P1', 4, '差异题材候选；有安装包，但配置目录仅元数据，先补可得性'),
    'lordrush': ('P1', 4, '美畅销命中且原表多；先找节日限定字段再决定深入范围'),
    'sgmdtx': ('P1', 4, '国内畅销命中；本轮没有可读表目录，不优先下载大包'),
    'total_battle': ('P1', 4, '美区畅销信号（排名见同一快照热度列）；原表主要是 tutorial 目录，先核是否有节日表'),
    'Wild_Water_World': ('P1', 5, '海上生存题材与 X3 有参考价值；查限定内容与节日礼包/抽奖'),
    'stzb': ('P1', 4, '国内畅销命中；有活动/周年配置，查节日而非赛季大框架'),
    'popepoch': ('P1', 4, '策略题材候选；有 tables/tables_hot，须定位正文表后再评估'),
    'game_of_thrones': ('P1', 4, 'IP 策略且美畅销命中；目前仅包/美术，限定配置未取到'),
    'palmon': ('P1', 4, '收集生存题材候选；有 mechanics，但限定投放配置未取到'),
    'endlesssea': ('P1', 4, '海上生存候选且雷达有收录；当前仅 APK，先等可读产物'),
    'qookkagames_xczyw_gp_jp': ('P1', 4, '日区策略候选；gamelab 标 queued，仅包未拆，不把零表当无活动'),
    'rise_of_empires': ('P1', 4, 'SLG 候选；mechanics 目录待核，热度本轮未命中'),
    'star_trek_fleet_command': ('P1', 4, '科幻 SLG/IP 限定候选；只有包/资产目录，先核数据可得性'),
    'Bulldozer_Master': ('P2', 2, '先排低：题材与重度 SLG 距离较大，尚无节日限定证据'),
    'dream_guard': ('P2', '?', '游戏/商业化相关度未核；配置目录仅索引，不猜节日机制'),
    'wildhorde': ('P2', '?', '相关度未核；没有直接配置目录，保留待查'),
    'Azure_Planet': ('P2', 3, '有国内畅销信号，但相关度较低且表目录只有索引/元数据'),
    'arena_breakout': ('P2', 3, '射击外显商业化旁证；与 SLG 活动模型有距离，当前无配置表'),
    'idle_breaker': ('P2', 2, '放置生存单点参照；先完成高相关 SLG 再查'),
    'dream_park_story': ('P2', 1, '经营买断方向旁证；不优先于 SLG 节日和限定投放'),
}

RADAR_SLGS = {
    'Doomsday: Last Survivors', 'ドゥームズデイ：ラストサバイバー',
    'トップウォー', '信長の野望 覇道', 'キングダム 覇道『キングダム』の戦略ゲームが登場',
    'Transformers: Eternal War', '部落冲突（Clash of Clans）', 'Clash of Clans',
}
PREFERRED = ['wos', 'last_war', 'lastz', 'dark_war_survival', 'last_asylum',
             'puzzles_and_survival', 'Top-Force', 'State_of_Survival']


def safe(value):
    return str(value).replace('|', '／').replace('\n', ' ')


def table_inventory(g):
    result = []
    directory = g['gamelab_dir']
    for prefix, subdir in [('package_tables_', 'package_tables'), ('tables_raw_', 'package_tables/raw'), ('tables_curated_', 'package_tables/curated')]:
        file = EV / (prefix + directory + '.json')
        if file.exists():
            data = json.loads(file.read_text(encoding='utf-8'))
            files = [v for v in data.get('items', []) if not v.get('dir') and v['name'].lower().endswith(('.csv', '.tsv', '.json')) and v['name'] not in ('meta.json', '_inventory.json')]
            if files:
                result.append((subdir, len(files)))
    if result:
        return '；'.join(f'{p}：{n}文件' for p, n in result), 3
    known = [d for d in g['root_dirs'] if d in ('apk', 'package', 'tables', 'tables_hot', 'mechanics')]
    return '未见直接可读配置；有 ' + ', '.join(known or ['资源目录']), 1


def heat(g):
    signals = [s for s in g['signals'] if s['valid_heat']]
    money = [s for s in signals if s['id'].startswith('apple:') and s['kind'] == 'grossing']
    free = [s for s in signals if s['kind'] == 'free']
    regions = {'cn': '中', 'us': '美', 'jp': '日'}
    if money:
        score = 5 if min(s['rank'] for s in money) <= 5 else 4 if min(s['rank'] for s in money) <= 10 else 3
        desc = '、'.join(regions[s['region']] + 'iOS畅销#' + str(s['rank']) for s in money)
    elif free:
        score = 2
        best = min(free, key=lambda s: s['rank'])
        desc = regions[best['region']] + ('iOS' if best['id'].startswith('apple:') else 'GP') + '免费#' + str(best['rank']) + '（非收入）'
    else:
        score = 1
        desc = '本轮未命中（非零收入）'
    return desc, score


def main():
    inv = json.loads((EV / 'inventory.json').read_text(encoding='utf-8'))
    radar_stamp = re.search(r'(20\d{2}-\d{2}-\d{2})\s+(\d{2}:\d{2})', inv['radar_header'])
    assert radar_stamp, 'Radar header must identify its snapshot date/time'
    radar_date, radar_time = radar_stamp.groups()
    region_names = {'cn': '中', 'us': '美', 'jp': '日'}
    invalid_labels = '、'.join(('GP' if k.startswith('gplay:') else 'iOS') + region_names[k.split(':')[1]]
                              for k in inv['invalid_heat_lists'])
    heat_note = (f'- {invalid_labels}的免费榜与畅销榜ID及顺序完全一致，排除对应畅销榜收入信号，免费榜仍可作发现线索。'
                 if invalid_labels else '- 此快照未发现同平台同地区免费/畅销榜完全重复；收入代理仍只用iOS畅销排名。')
    reports = json.loads((ROOT / 'research_status.json').read_text(encoding='utf-8'))
    availability = json.loads((ROOT / 'availability_status.json').read_text(encoding='utf-8'))
    assert isinstance(reports, dict)
    for info in reports.values():
        assert (ROOT / info['report']).is_file(), info['report']
    games = [g for g in inv['games'] if g['gamelab_dir']]
    assert set(POLICY) == {g['gamelab_dir'] for g in games}
    for g in games:
        p, r, why = POLICY[g['gamelab_dir']]
        desc, a = table_inventory(g)
        report = reports.get(g['gamelab_dir'])
        if report:
            source_path = (ROOT / report['report']).parent / 'source_manifest.json'
            source = json.loads(source_path.read_text(encoding='utf-8'))
            desc, a = f'报告已核可读原表；{len(source["sources"])}份源文件，版本与缺口见报告', 3
        elif g['gamelab_dir'] in availability:
            update = availability[g['gamelab_dir']]
            desc, a = update['summary'], update['score']
        hdesc, h = heat(g)
        g.update(priority=p, relevance=r, reason=why, availability=desc, heat=hdesc,
                 research=reports.get(g['gamelab_dir']),
                 assessment={'R': r, 'H': h, 'A': a, 'product': r * h * a if isinstance(r, int) else None})
    games.sort(key=lambda g: (g['priority'], PREFERRED.index(g['gamelab_dir']) if g['gamelab_dir'] in PREFERRED else 99,
                              -(g['assessment']['product'] or 0), g['name']))
    other = [g for g in inv['games'] if not g['gamelab_dir']]
    for g in other:
        g['priority'] = 'P1' if g['name'] in RADAR_SLGS else 'P2'
        g['reason'] = ('SLG 候选；gamelab 项目清单未匹配，先补可得性' if g['priority'] == 'P1' else
                       '既有活动监控对象；限于节日/限定旁证，当前未匹配 gamelab 包' if g.get('fixed_watchlist') else
                       '本轮仅雷达线索，相关度/节日内容未核，暂缓拆包')
    other.sort(key=lambda g: (g['priority'], -heat(g)[1], g['name']))
    counts = dict(Counter(g['priority'] for g in games + other))
    in_scope = [g for g in games if g['priority'] in ('P0', 'P1')]
    covered = sum(g['gamelab_dir'] in reports or g['gamelab_dir'] in availability for g in in_scope)
    report_checks = Counter(json.loads(((ROOT / info['report']).parent / 'validation.json').read_text(encoding='utf-8')).get('result', 'UNSPECIFIED') for info in reports.values())
    (EV / 'priority.json').write_text(json.dumps({'status': 'WORKING_ORDER_ADJUSTABLE', 'counts': counts,
                                                 'gamelab': games, 'radar_only': other}, ensure_ascii=False, indent=2), encoding='utf-8')
    shift_path=ROOT/'hourly_state.json'
    shift=json.loads(shift_path.read_text(encoding='utf-8')) if shift_path.is_file() else {}
    status_text=(f'本班静态研究已收口；优先级v0保留为可调整工作顺序。已形成{len(reports)}份主报告，具体数据缺口见各作正文；未获用户定稿FINAL。'
                 if shift.get('status')=='完成' else
                 f'按用户最新指令持续研究；优先级v0作为可调整工作顺序，不再停等确认。已形成{len(reports)}份首批报告，各自缺口见正文。')
    lines = [
        '# 竞品节日限定知识库', '',
        '> 用户关心：先研究哪些竞品，以及它们的节日形式与限定内容通过什么渠道投放。', '',
        '**状态：'+status_text+'**', '',
        f'gamelab内P0/P1已初筛 **{covered}/{len(in_scope)}**；报告静态校验PASS {report_checks.get("PASS", 0)}份、PASS_WITH_GAPS {report_checks.get("PASS_WITH_GAPS", 0)}份，另{len(availability)}项未形成报告的具体缺口。雷达中未匹配gamelab的P1另列，不包含在此覆盖数。', '',
        '**先按问题找参考：** [夜班选案摘要](夜班选案摘要_20261116.md)、[按目标找案例](按目标找案例.md)；标价口径见[金额与币价索引](金额与币价索引.md)；接管与换皮边界见[决策与复用边界](决策与复用边界.md)。', '',
        '**11月17日新增SKU复核：** [P&S与Last Asylum真实流程/机制/UI](两款SKU_真实流程与UI_20261117.html)；[录屏＋代码布局交叉验证标准与缺口](录屏与代码交叉验证标准.md)。SS混合包退出当前推进；旧版录像与新版机制不合写同款已验。', '',
        '**美术资产：** [节日活动、主城与行军外观索引](美术资产/README.md)，按资源身份、原件/预览、投放关联分别记录；录屏仅用于进一步探究。', '',
        '**八款外显图库（公司登录）：** [打开实图图库](https://demo.tap4fun.com/gamelab-skin-library_c201/)，直接看主城、行军、头像框、铭牌等原图与已定位投放出处，支持游戏/题材筛选和下载；[当前覆盖与原件缺口](美术资产/外显图库_当前覆盖.md)。未取得原图的记录不冒充已补齐。', '',
        '**新补UI参考：** [WOS焕彩画廊](WOS/焕彩画廊_购买解锁双倍每日任务奖励.html)：付费轨附购买后双倍每日任务权益、两档显示价、商店及主城内外原帧；后台产品/币种与同版绑定仍缺。', '',
        '工作时间：北京时间每日 21:00–次日09:30；单进程，不占 Unity/MuMu；大包仅 `D:\\gamelab_cache\\`。', '',
        '## 本轮结论与推荐', '',
        '工作顺序采用「SLG 相关度 × 雷达热度 × 可读数据可得性」，P0八款已完成首批。Kingshot已沿旧版deliverable找到修正配置并补报告；Warline、Top Lords仍缺解密/口令。SS热度未命中但已有验证过的周年先例，作为起步样本特例进入P0。可得性随新证据更新，不沿用初筛结论。', '',
        '|顺序|P0竞品|优先原因|', '|---|---|---|']
    for i, d in enumerate(PREFERRED, 1):
        g = next(g for g in games if g['gamelab_dir'] == d)
        lines.append(f'|{i}|{safe(g["name_en"])}|{safe(g["reason"])}|')
    lines += ['', '## 数据范围与判定依据', '',
              f'- 合集 **{len(inv["games"])} 个候选条目**：gamelab {len(games)} 个项目 + 雷达未匹配 {len(other)} 个条目；P0 {counts.get("P0", 0)} / P1 {counts.get("P1", 0)} / P2 {counts.get("P2", 0)}。',
              '- 已按 gamelab 商店映射及相同商店 ID/规范名称合并；跨区不同 ID、云游戏与手游/端游版本尚未强行合并。条目数不等于独立游戏数。雷达买断/休闲也保留在附录，不静默丢候选。',
              f'- 雷达快照：**{radar_date} {radar_time} 北京时间**。这是该时点的雷达记录；收入仅用iOS畅销排名作代理，不提供美元收入估计。',
              heat_note,
              '- gamelab：2026-11-16晚鉴权 `/api/me` HTTP200、项目列表与48个项目根目录均 HTTP200；随后按需下载指定包/配置/脚本，来源与实际字节数见各报告清单。',
              '- R=与X3节日/限定商业化相关度，1–5为分析建议，?为未核；H=同一快照内iOS畅销Top5/Top10/Top25分别5/4/3，只有免费榜为2，未命中为1（未知，非零）；A=目录已见可读CSV/TSV/JSON配置文件为3，只有包/资源或未深入的结构为1，无项目为0。',
              '- R×H×A仅作同档排序线索，不把人工判断伪装成客观事实。P0=本轮建议先做的8款；P1=相关但靠后或数据待补；P2=距离较远/尚未核实。A=3不表示节日字段已读到，更不表示有线上实际概率。',
              '- 可得性优先读取已验证报告源清单与availability_status.json复核结论，再参考初始目录；`module_counts.tables`仅作服务器索引，不能单独证明配置可读。静态可读与节日链完整分开判定。', '',
              '## gamelab全量48项目', '',
              f'|级别|竞品／目录|R/H/A|热度依据（{radar_date}）|可得性／当前报告|推荐理由／当前摘要|',
              '|---|---|---|---|---|---|']
    for g in games:
        v = g['assessment']
        state = reports.get(g['gamelab_dir'], {}).get('summary', '已核缺口，见可得性页' if g['gamelab_dir'] in availability else '待拆')
        lines.append(f'|{g["priority"]}|{safe(g["name"])} / `{g["gamelab_dir"]}`|{v["R"]}/{v["H"]}/{v["A"]}|{safe(g["heat"])}|{safe(g["availability"])}|{safe(g["reason"])}；{state}|')
    lines += ['', '## 雷达其余候选（完整保留）', '',
              '以下均未匹配到本轮 gamelab 项目；P1只表示应先补来源，不表示现在就拉包。名称来自雷达，不据榜单分类断言玩法；未识别条目保留待核。', '',
              f'|级别|名称|商店ID／固定对象|热度依据（{radar_date}）|下一步|', '|---|---|---|---|---|']
    for g in other:
        lines.append(f'|{g["priority"]}|{safe(g["name"])}|`{safe(g["key"])}`|{safe(heat(g)[0])}|{safe(g["reason"])}|')
    lines += ['', '## 拆解与接管入口', '',
              *[f'- [{key} 首批报告]({info["report"]})：{info["summary"]}' for key, info in reports.items()],
              '- [首批对比与后续](首批对比与后续.md)：8款已核机制、适用场景、商业数值边界与补证顺序。',
              '- [形式对照表](形式对照表.md)：只登记有出处的结论；未核不强配39种形式。',
              '- [金额与币价索引](金额与币价索引.md)：美元口径、未核币种默认价、活动币标价与完整成本缺口分开。',
              '- [可得性缺口](可得性缺口.md)：已检查但无法补全节日投放链的具体原因，不用空报告充数量。',
              '- [进度](进度.md)：当晚完成、阻塞、下一晚任务；09:30前收尾。',
              '- [取证与复用方法](方法与接管.md)：取数顺序、来源字段、版本/线上口径边界。',
              '- [按目标找案例](按目标找案例.md)、[决策与复用边界](决策与复用边界.md)：业务短入口、为什么这样研究、哪些结构可复用及产物状态。',
              '- [本轮机器清单](evidence/20261116/priority.json)、[合并源清单](evidence/20261116/inventory.json)、[gamelab原始项目列表](evidence/20261116/gamelab_projects.json)。',
              '- 每游戏只有在实际开始阅读其节日内容后才新建 `游戏名/节日限定拆解.md`；不拿空模板充当已拆。',
              '- 既有SS结论入口：`C:\\ADHD_agent\\KB\\产出-数值设计\\X3_月卡会员化_券载体_20261113\\SS折扣券调研_20261116\\README.md`。本轮已新鲜复核免费BP32券；其它历史折扣链未全量重验，范围见SS报告。', '',
              '## 产物状态', '',
              '当前README与priority.json为**可调整工作顺序v0**；research_status.json保存各游戏进度；evidence为只读来源快照；scripts为复用工具。各报告按版本写明已核与缺口，不冒称线上实证。基础按机制/投放与商品链研究，UI按需补原帧或代码/原prefab；录屏仅进一步探究需要，静态PASS不等于实机通过；不操作项目仓库、配置或MR。', '']
    archive = EV / 'priority_v0_20261114/archive.json'
    if archive.exists():
        lines += ['旧雷达口径与刷新差异：[11-14口径归档](evidence/20261116/priority_v0_20261114/archive.json)、[刷新记录](evidence/20261116/radar_refresh_check.json)。P0八款研究标准保持不变。', '']
    (ROOT / 'README.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'candidates': len(inv['games']), 'gamelab': len(games), 'priority_counts': counts,
                      'p0': PREFERRED, 'readme': str(ROOT / 'README.md')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
