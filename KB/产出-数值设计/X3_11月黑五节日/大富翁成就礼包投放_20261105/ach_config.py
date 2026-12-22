# -*- coding: utf-8 -*-
"""大富翁成就礼包逐档内容 / 估值 / ROI（周年 W1~W4、万圣 P1~P4、黑五 P1~P4）。
python ach_config.py [ref]   默认 origin/dev_festival；输出 ach_config.json + 打印表。
估值口径 = KB\\方法论\\tools\\x3_pack_rate_compare.py 内置锚（1 USD=500 钻）；没锚的道具计 0 并单列（纪念卡、表情等）。"""
import sys, os, json, subprocess, csv, io
sys.stdout.reconfigure(encoding='utf-8')
TOOLS = r'C:\ADHD_agent\KB\方法论\tools'
sys.path.insert(0, TOOLS)
import x3_pack_rate_compare as T  # noqa

REF = sys.argv[1] if len(sys.argv) > 1 else 'origin/dev_festival'
d = T.load(r'C:/x3-project', REF)
raw = subprocess.run(['git', '-C', r'C:\x3-project', 'show', f'{REF}:gdconfig/tsv/Pack__AchievePack.tsv'], capture_output=True).stdout.decode('utf-8')
ap = {r[0]: r for r in csv.reader(io.StringIO(raw), delimiter='\t') if r and r[0].isdigit()}
GROUPS = [('周年', 'W1 凌霜', '108', '102806'), ('周年', 'W2 赛米拉', '107', '102805'), ('周年', 'W3 柳柳', '109', '102807'), ('周年', 'W4 海盗', '111', '102809'),
          ('万圣', 'P1 夜玫瑰', '113', '102811'), ('万圣', 'P2 哈妮', '114', '102812'), ('万圣', 'P3 露娜', '115', '102813'), ('万圣', 'P4 阿迪娜', '116', '102814'),
          ('黑五', 'P1 艾琳娜', '131', '102815'), ('黑五', 'P2 克里斯塔尔', '132', '102816'), ('黑五', 'P3 爱莉希雅', '133', '102817'), ('黑五', 'P4 星璃', '134', '102818')]
out = []
for fest, period, gid, ao in GROUPS:
    if gid not in ap: continue
    r = ap[gid]; packs = r[4].split('|'); laps = r[7].split('|')
    assert r[9] == ao, (gid, r[9], ao)
    for k, (pid, lap) in enumerate(zip(packs, laps), 1):
        pr = d['pack'][pid]; usd = T.dollars(d, pr); items = T.contents(d, pr)
        v, unk = T.value(d, items)
        out.append(dict(fest=fest, period=period, group=gid, ao=ao, tier=k, laps=int(lap), pack=pid, ison=pr[12], buycount=pr[20],
                        usd=usd, items=[(x[3], d['item'].get(x[3], x[3]), float(x[5] or 0), T.UNIT.get(x[3])) for x in items],
                        value=v, roi=round(v / (usd * T.USD), 2) if usd else None, unpriced=sorted(unk)))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ach_config.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for o in out:
    print(o['fest'], o['period'], f"档{o['tier']} {o['laps']}圈 ${o['usd']} ROI {o['roi']} on={o['ison']} bc={o['buycount']}",
          ' + '.join(f"{n}×{q:g}" for _, n, q, _ in o['items']), '| 无锚:', ','.join(o['unpriced']))
