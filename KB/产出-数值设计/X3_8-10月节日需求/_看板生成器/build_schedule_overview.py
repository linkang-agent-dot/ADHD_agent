# -*- coding: utf-8 -*-
"""节日排期总览甘特图：排期计划 × 配置状态逐行对照，标出「计划有、配置没有」。
用法：改下面 D0 / N / SEGS / ROWS，运行后在本文件上级目录生成 HTML。
换下个节日：复制本文件，ROWS 按新排期重填（状态先跑 df 的 ActvOnline 万圣/组号行对一遍）。
首用：2026-10-14 万圣（万圣排期总览_20261014.html）。
"""
import datetime
import html
import os

D0 = datetime.date(2026, 10, 16)
N = 22
SEGS = [(0, 9, 's1'), (10, 14, 's2'), (15, 21, 's3')]  # 段起止 D 与配色
HOLIDAY = datetime.date(2026, 10, 31)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '万圣排期总览_20261014.html')
TITLE = 'X3 万圣节排期总览'
SUB = '22 天：D0-D21 = 10-16 ~ 11-06（10-14 用户定 10+5+7）｜ 段1 福箱·夜玫瑰+最佳酒馆 D0-9 · 段2 猜酒杯 D10-14 · 段3 弹珠·阿迪娜 D15-21（首日 10-31 正日）｜ 提单清单：万圣iGame提单排期_20261014.md'

# (名称, AO, 起D, 止D, 状态 ok/warn/miss/pend, 说明)；AO=None 为分组标题
ROWS = [
    ("段1 福箱 · 夜玫瑰（D0-D9，10-16 ~ 10-25）", None),
    ("万圣福箱 夜玫瑰", "101041", 0, 9, "ok", "回收钥匙 1234"),
    ("福箱通行证", "102262", 0, 9, "ok", ""),
    ("万圣珍宝集市", "101352", 0, 9, "ok", "回收 1235"),
    ("万圣累充（送钥匙）+ 每日豪礼", "100614 / 103907", 0, 9, "ok", ""),
    ("每日礼包 段1", "103012", 0, 9, "ok", ""),
    ("许愿池 第1次（跨服）", "105016", 0, 9, "ok", ""),
    ("最佳酒馆（跨服）", "10071707", 0, 9, "ok", "10 天，7 阶段"),
    ("限时抢购 A", "101045", 8, 9, "ok", "福箱还开着，钥匙能用"),
    ("门头礼包（南瓜糖果屋）", "105608", 4, 9, "ok", "第 5 天上线，和福箱同时结束"),
    ("段2 猜酒杯（D10-D14，10-26 ~ 10-30）", None),
    ("猜酒杯", "109301", 10, 14, "pend", "用户：待定，下轮进包"),
    ("猜酒杯段累充", "100651", 10, 14, "ok", "!3670；猜酒杯进包才提单"),
    ("每日礼包 段2", "103013", 10, 14, "warn", "还是占位"),
    ("段3 弹珠 · 阿迪娜（D15-D21，10-31 ~ 11-06）", None),
    ("阿迪娜弹弹乐", "101042", 15, 21, "ok", "含直购连锁 861、高级兑换店"),
    ("星光集结（跨服·挂弹珠）", "108204", 15, 21, "ok", "复用周年内容 820002"),
    ("弹珠段累充 + 每日充值任务", "100650 / 103909", 15, 21, "ok", "同周年 101039：9 档 1485 弹珠"),
    ("每日礼包 段3", "103014", 15, 21, "ok", "送弹珠"),
    ("签到 期2", "101411", 15, 21, "ok", ""),
    ("许愿池 第2次（跨服）", "105016（复用）", 15, 21, "warn", "提单前奖池改弹珠"),
    ("扭蛋机", "101043", 15, 21, "ok", "庆功积分 101044 随开"),
    ("限时抢购 B（正日）", "101046", 15, 16, "ok", "送弹珠"),
    ("贯穿全程", None),
    ("预购连锁礼包", "106910", 3, 21, "ok", "10-19 开；钥匙 10-22 / 罗盘 10-26 / 弹珠 10-31"),
    ("签到 期1", "101410", 0, 14, "ok", ""),
    ("节日总累充 1 期（$600 夜玫瑰私密）", "100661", 0, 10, "warn", "11/11 对半切，待确认"),
    ("节日总累充 2 期（$600 阿迪娜私密）", "100660", 11, 21, "warn", "同上"),
    ("大富翁 P1 夜玫瑰 + 通行证", "102811 / 102263", 3, 7, "ok", "5 天；通行证要单独提"),
    ("大富翁 P2 哈妮 + 通行证", "102812 / 102264", 8, 12, "ok", "5 天"),
    ("哈妮阶梯礼包（万圣魔女典藏）", "106109", 8, 12, "ok", "跟 P2；每日首登弹出"),
    ("大富翁 P3 露娜 + 通行证", "102813 / 102265", 13, 16, "ok", "4 天（用户确认 4+5）"),
    ("露娜阶梯礼包（亡灵花祭典藏）", "106110", 13, 16, "ok", "跟 P3；每日首登弹出"),
    ("大富翁 P4 阿迪娜 + 通行证", "102814 / 102266", 17, 21, "ok", "5 天；回收罗盘 + 1202"),
    ("罗盘每日豪礼", "103908", 3, 21, "ok", "随大富翁"),
    ("不跟节日走", None),
    ("公会远航赛", "分支未合", None, None, "pend", "做好了就上"),
    ("行军 / 主城皮肤套装首期", "张力", None, None, "pend", "不着急跟节日"),
    ("团购礼包", "张力", None, None, "pend", "还做不做没定"),
    ("异族大富翁配置层", "—", None, None, "pend", "挂哪期没定"),
]

CSS = """:root{--bg:#fbfaf7;--fg:#1d1b18;--mut:#6b665e;--line:#e6e1d8;--s1:#f4ecff;--s2:#fff3e3;--s3:#e9f4ff;--ok:#2f8f5b;--warn:#d08a17;--miss:#c9382f;--pend:#7a7f8a;--card:#fff}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#16151a;--fg:#ece8e1;--mut:#9a948a;--line:#2c2a31;--s1:#231c30;--s2:#2b2216;--s3:#16222f;--card:#1e1d23}}
:root[data-theme="dark"]{--bg:#16151a;--fg:#ece8e1;--mut:#9a948a;--line:#2c2a31;--s1:#231c30;--s2:#2b2216;--s3:#16222f;--card:#1e1d23}
body{margin:0;padding:24px 16px;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,"Microsoft YaHei",sans-serif}
h1{font-size:22px;margin:0 0 4px}.sub{color:var(--mut);margin-bottom:16px}
.cards{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px}.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:90px}.card b{font-size:22px;display:block}
.gaps{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--miss);border-radius:10px;padding:10px 16px;margin-bottom:18px}.gaps ul{margin:6px 0 0;padding-left:18px}
.wrap{overflow-x:auto;border:1px solid var(--line);border-radius:10px;background:var(--card)}
table{border-collapse:collapse;min-width:1300px;width:100%}th,td{border-bottom:1px solid var(--line)}
th{font-weight:600;font-size:12px;padding:6px 2px;position:sticky;top:0;background:var(--card)}th.d span{color:var(--mut);font-weight:400}
th.s1,td.s1{background:var(--s1)}th.s2,td.s2{background:var(--s2)}th.s3,td.s3{background:var(--s3)}th.today{outline:2px solid var(--warn)}
td.n{padding:6px 10px;min-width:220px;position:sticky;left:0;background:var(--card);z-index:1}td.n small{display:block;color:var(--mut)}
td.st{padding:0 6px;white-space:nowrap}td.note{padding:0 8px;color:var(--mut);font-size:12px;min-width:180px}
td.c{width:34px;padding:0;position:relative;height:34px}.bar{position:absolute;left:0;right:0;top:11px;height:12px}
.bar.ok{background:var(--ok)}.bar.warn{background:var(--warn)}.bar.miss{background:repeating-linear-gradient(45deg,var(--miss) 0 6px,transparent 6px 10px)}.bar.pend{background:var(--pend);opacity:.6}
tr.sec td{background:var(--bg);font-weight:700;padding:8px 10px}
.tag{font-size:12px;padding:1px 7px;border-radius:9px;color:#fff}.tag.ok{background:var(--ok)}.tag.warn{background:var(--warn)}.tag.miss{background:var(--miss)}.tag.pend{background:var(--pend)}"""


def main():
    days = [D0 + datetime.timedelta(d) for d in range(N)]
    seg = lambda d: next(c for a, b, c in SEGS if a <= d <= b)
    lab = {'ok': '已配', 'warn': '要注意', 'miss': '没配', 'pend': '待定'}
    cnt = {k: 0 for k in lab}
    head = ''.join(f'<th class="d {seg(i)}{" today" if x == HOLIDAY else ""}">D{i}<br><span>{x.month}-{x.day}</span></th>' for i, x in enumerate(days))
    body = []
    for r in ROWS:
        if r[1] is None:
            body.append(f'<tr class="sec"><td colspan="{N + 3}">{html.escape(r[0])}</td></tr>')
            continue
        name, ao, s, e, st, note = r
        cnt[st] += 1
        cells = ''.join(f'<td class="c {seg(i)}">' + (f'<i class="bar {st}"></i>' if s is not None and s <= i <= e else '') + '</td>' for i in range(N))
        win = f'{days[s].month}-{days[s].day} ~ {days[e].month}-{days[e].day}' if s is not None else '—'
        body.append(f'<tr><td class="n"><b>{html.escape(name)}</b><small>{html.escape(ao)} · {win}</small></td><td class="st"><span class="tag {st}">{lab[st]}</span></td><td class="note">{html.escape(note)}</td>{cells}</tr>')
    miss = [r for r in ROWS if r[1] is not None and r[4] == 'miss']
    gl = ''.join(f'<li><b>{html.escape(r[0])}</b>：{html.escape(r[5])}</li>' for r in miss) or '<li>无</li>'
    cards = ''.join(f'<div class="card"><b>{cnt[k]}</b>{lab[k]}</div>' for k in lab)
    page = (f'<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>万圣节排期总览</title><style>{CSS}</style></head><body><h1>{TITLE}</h1><div class="sub">{SUB}</div>'
            f'<div class="cards">{cards}</div><div class="gaps"><b>计划里有、配置里没有的</b><ul>{gl}</ul></div>'
            f'<div class="wrap"><table><thead><tr><th style="text-align:left;padding-left:10px">活动</th><th>状态</th><th>说明</th>{head}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div><p class="sub">活动的实际开关时间在 iGame 提单里，配置里时间字段都是 0；条形按排期计划画。</p></body></html>')
    open(OUT, 'w', encoding='utf-8').write(page)
    print(cnt, '->', os.path.abspath(OUT))


if __name__ == '__main__':
    main()
