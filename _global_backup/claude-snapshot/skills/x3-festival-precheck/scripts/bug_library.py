# -*- coding: utf-8 -*-
"""
按玩法类型的 BUG 库 —— 索引侧（机器维护）
==========================================
`references/bug_library_by_type.md` 是**人写的复查项**（沉淀，手工维护）；
本脚本维护的是**原始单号索引**（会变，随时重拉）。两份分开，别混。

用法：
    python bug_library.py --refresh                 # 重拉 Jira，刷新 references/_bug_index.md
    python bug_library.py --type 转盘               # 只看某类玩法的历史单
    python bug_library.py --type 转盘 --since 2026-06-01
    python bug_library.py --list                    # 列出所有玩法分类和当前单数

新玩法 / 新关键词 → 改下面的 FAMILIES，再 --refresh。
☠ 关键词别用泛词（活动/礼包/排行榜/宝箱）：实测「活动」一个词就能把整个项目捞进来。
"""
import argparse, base64, collections, io, json, os, re, ssl, sys, time
import urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.normpath(os.path.join(HERE, '..', 'references'))
CACHE = os.path.join(HERE, '_bug_cache.json')
INDEX = os.path.join(REFS, '_bug_index.md')

JIRA = 'https://jira.tap4fun.com'
# ☠ JQL 写 issuetype="缺陷/故障" 会 400（本实例不认中文名），用 Bug / id 10004
JQL = 'project=X3NEW AND issuetype=Bug ORDER BY created ASC'

# 玩法类型 → (ActvType, 关键词)。ActvType 取自 ActvOnline 实表，空=非 ActvType 维度
FAMILIES = [
    ('转盘',          '10/60/509', ['转盘', '大转盘', '轮盘', 'LuckyWheel', '黄金卷轴']),   # 509=小额随机转盘（26圣诞 150901）
    ('开箱福箱',      '15',    ['开箱', '福箱', '天马福箱', '致她的信']),
    ('大富翁航海',    '28',    ['大富翁', '航海之路', '巡游', '骰子', '珍珠贝', '存钱罐', '储蓄罐',
                                'Voyage', 'Monopoly', '成就礼包']),
    ('BP通行证',      '22/82', ['通行证', '战令', '星光集结', 'BattlePass']),
    ('拼图',          '18',    ['拼图', '美人鱼的梦境', '记忆卡片']),
    ('拜访',          '56',    ['拜访', '门头', '庆典之约', '柔情海湾', '金字塔之城']),
    ('累充',          '5/39',  ['累充', '累计充值', '充值积分', '每日豪礼', '每日充值']),
    ('兑换集市',      '13',    ['兑换商店', '集市', '珍宝集市', '商会大促销', '兑换币', '兑换项']),
    ('签到',          '14',    ['签到']),
    ('许愿池',        '50/26', ['许愿池', '许愿', '星愿']),
    ('扭蛋机',        '83',    ['扭蛋']),
    ('限时抢购',      '84',    ['抢购', 'FlashSale']),
    ('推币机',        '65',    ['推币', '夺宝总动员', 'Treasure Rush', '投币', '币堆']),
    ('周卡',          '70',    ['周卡']),
    ('阶梯连锁礼包',  '63',    ['阶梯礼包', '连锁礼包', '装饰礼包', 'ChainPack', '链式礼包', '门票特惠']),
    ('进度每日礼包',  '29',    ['每日礼包', '进度礼包', '日周月礼包', '怦然心动', '砰然心动', '队列礼包']),
    ('酒馆积分',      '7',     ['最佳酒馆', '酒馆争霸', '庆功宴', '酒后闲谈', '醉酒聊天']),
    ('弹弹乐',        '86',    ['弹弹乐', '弹珠']),
    # 2026-12-14 补：圣诞范围里这三类 ActvType 原来一条历史单都匹配不到
    # ☠ 别加「飞艇/大炮/加农炮」：实测全捞到飞艇皮肤、船装备大炮、竞技场加农炮、推币机大炮
    ('打飞艇',        '513',   ['打飞艇', '击落飞艇', '飞艇活动', 'Airship']),
    ('双倍券折扣券',  '',      ['双倍券', '折扣券', '代金券', '优惠券']),
    ('预购连锁',      '88',    ['预购', 'PreOrder']),
    ('皮肤直购位',    '87',    ['直购位', '皮肤直购', '纪念册']),
    ('寻宝拓荒',      '81',    ['寻宝', '拓荒', '挖孔', '陨星之争', '抢车位']),
    ('纪念卡集卡册',  '',      ['纪念卡', '集卡册', '卡册', '回忆卡', '炫彩卡', '卡包', '卡面', '收藏品', '收藏册']),
    ('竞猜',          '71',    ['竞猜', '对阵', '世界杯']),
    ('垂钓',          '17',    ['垂钓', '钓鱼']),
    ('排行榜',        '',      ['排行榜', '排名奖励', '冲榜', '上榜']),
    ('首充三选一',    '64',    ['三选一', '首充', '自选礼包']),
    ('触发破冰礼包',  '',      ['触发礼包', '破冰礼包']),
    ('外显皮肤头衔',  '',      ['皮肤', '头衔', '头像框', '铭牌', '表情', '外显', '立绘']),
    ('邮件补发回收',  '',      ['补发', '回收', 'ItemRecycle', '结算邮件', '邮件模板']),
]


def _jira_get(url):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE          # ☠ curl 直连偶发 SSL handshake 失败，这里绕过
    token = os.environ.get('JIRA_TOKEN', '')
    user = os.environ.get('JIRA_USER', 'linkang')
    if token:
        auth = base64.b64encode(('%s:%s' % (user, token)).encode()).decode()
    else:
        # 没设环境变量 ⇒ 用 BUG 巡检同一份凭据（_jira_query.py 同款读法），省得每次手设
        p = os.path.join(os.path.expanduser('~'), r'.claude\scripts\bug_scan_prompt.txt')
        m = os.path.exists(p) and re.search(r"base64\.b64encode\(b'([^']+)'\)", io.open(p, encoding='utf-8').read())
        if not m:
            raise SystemExit('缺 JIRA_TOKEN 环境变量，且 ~/.claude/scripts/bug_scan_prompt.txt 里没找到凭据')
        auth = base64.b64encode(m.group(1).encode()).decode()
    req = urllib.request.Request(url, headers={'Authorization': 'Basic ' + auth})
    return json.load(urllib.request.urlopen(req, context=ctx, timeout=120))


def refresh():
    fields = 'key,summary,created,status,customfield_10205,customfield_12916'
    out, start = [], 0
    while True:
        url = '%s/rest/api/2/search?jql=%s&fields=%s&maxResults=100&startAt=%d' % (
            JIRA, urllib.parse.quote(JQL), fields, start)
        r = _jira_get(url)
        for i in r['issues']:
            f = i['fields']
            out.append({
                'key': i['key'],
                'summary': f.get('summary', ''),
                'created': (f.get('created') or '')[:10],
                'status': (f.get('status') or {}).get('name', ''),
                'lvl': (f.get('customfield_10205') or {}).get('value', ''),
                'end': [x.get('value') for x in (f.get('customfield_12916') or [])],
            })
        start += 100
        sys.stderr.write('  fetched %d / %d\n' % (len(out), r['total']))
        if start >= r['total']:
            break
    with io.open(CACHE, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False)
    return out


def load(allow_stale=True):
    if os.path.exists(CACHE):
        age = (time.time() - os.path.getmtime(CACHE)) / 86400.0
        if allow_stale or age < 7:
            with io.open(CACHE, encoding='utf-8') as f:
                return json.load(f), age
    return refresh(), 0.0


def classify(bugs):
    fam = collections.OrderedDict((n, []) for n, _, _ in FAMILIES)
    for x in bugs:
        s = x['summary']
        for name, _t, kws in FAMILIES:
            if any(k in s for k in kws):
                fam[name].append(x)
    return fam


def write_index(fam, age):
    lines = [u'# 按玩法类型的 BUG 单号索引（机器生成，别手改）', u'']
    # 写绝对日期：原来写「缓存 0.0 天前」，生成那刻永远是 0，事后读的人会误以为是新的（12-14 实际已旧 49 天）
    lines.append(u'> `python scripts\\bug_library.py --refresh` 重拉。Jira 拉取日期：%s（build_review 超 7 天自动重拉）。'
                 % time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(CACHE))))
    lines.append(u'> 复查项写在 `bug_library_by_type.md`，那份是手工维护的沉淀。')
    lines.append(u'')
    lines.append(u'| 玩法 | ActvType | 历史单 | A级 | 线上 |')
    lines.append(u'|---|---|---|---|---|')
    tmap = {n: t for n, t, _ in FAMILIES}
    for name, g in fam.items():
        a = sum(1 for x in g if x['lvl'] == 'A')
        on = sum(1 for x in g if u'线上' in x['summary'])
        lines.append(u'| %s | %s | %d | %d | %d |' % (name, tmap[name] or u'—', len(g), a, on))
    lines.append(u'')
    for name, g in fam.items():
        if not g:
            continue
        lines.append(u'## %s（%s）· %d 单' % (name, tmap[name] or u'非ActvType维度', len(g)))
        lines.append(u'')
        for x in sorted(g, key=lambda y: y['created'], reverse=True):
            lines.append(u'- `%s` %s [%s] %s' % (x['key'], x['created'], x['lvl'] or '-', x['summary']))
        lines.append(u'')
    with io.open(INDEX, 'w', encoding='utf-8') as f:
        f.write(u'\n'.join(lines))
    return INDEX


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--refresh', action='store_true', help='重拉 Jira 并刷新索引')
    ap.add_argument('--type', default='', help='只看某类玩法（模糊匹配分类名）')
    ap.add_argument('--since', default='', help='只看这个日期之后的（YYYY-MM-DD）')
    ap.add_argument('--list', action='store_true', help='列出所有分类和单数')
    a = ap.parse_args()

    if a.refresh:
        bugs = refresh()
        age = 0.0
    else:
        bugs, age = load()
    fam = classify(bugs)

    def endof(x):
        # 老缓存用 fixend，新缓存用 end；两种都吃，且过滤掉 None
        return '/'.join([v for v in (x.get('end') or x.get('fixend') or []) if v]) or '-'

    if a.type:
        hit = [n for n in fam if a.type in n]
        if not hit:
            raise SystemExit(u'没有这个分类，可选：%s' % u' / '.join(fam))
        for n in hit:
            g = [x for x in fam[n] if x['created'] >= a.since]
            sys.stdout.buffer.write((u'## %s · %d 单\n' % (n, len(g))).encode('utf-8'))
            for x in sorted(g, key=lambda y: y['created'], reverse=True):
                sys.stdout.buffer.write(
                    (u'- `%s` %s [%s][%s] %s\n' % (x['key'], x['created'], x['lvl'] or '-',
                                                   endof(x), x['summary'])).encode('utf-8'))
        return 0

    if a.list:
        for n, g in fam.items():
            sys.stdout.buffer.write((u'%-14s %4d\n' % (n, len(g))).encode('utf-8'))
        return 0

    p = write_index(fam, age)
    sys.stderr.write('index -> %s\n' % p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
