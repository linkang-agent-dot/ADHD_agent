# 审计：报告 HTML 里的关键数必须能在 gt.json 里找到同值（渲染值 ≠ JSON = 报告改漏了）；另查无外链/无 <img>
import json, re
from pathlib import Path
P = Path(__file__).resolve().parent
g = json.load(open(P / 'gt.json', encoding='utf-8'))
h = (P / 'X3_黑五集卡册回归_FINAL.html').read_text(encoding='utf-8')
txt = re.sub(r'<[^>]+>', ' ', h)
cc, ck, dia, pen, col, dvp = g['pay_cardbook_cash']['合计'], g['pay_incl_skin']['合计'], g['diamond']['合计'], g['penetration']['合计'], g['collect'], g['done_vs_path']
pct = lambda x: f'{x*100:.1f}%'
checks = {
    '卡册现金': f"${cc['rev']:,.2f}", '卡册付费率': pct(cc['pay_rate']), '卡册ARPU': f"${cc['arpu_payer']:,.2f}", '卡册ARPPU': f"${cc['arppu']:,.2f}",
    '含皮肤收入': f"${ck['rev']:,.2f}", '钻石人数': f"{dia['users_distinct']:,}", '钻石等值': f"${dia['usd_eq']:,.0f}",
    '打开率': pct(pen['open_rate_active']), '付费玩家打开率': pct(pen['open_rate_payer']), '持卡人': f"{col['holders']:,}",
    '全齐': f"{dvp['done']} 人", '鉴赏证毕业率': pct(dvp['done_rate_pass']), '分母N': f"N={g['denominator']['合计']['payers']:,}",
    '第1章完成': str(g['chapters'][0]['done']), '第6章完成': str(g['chapters'][5]['done']), '自选未用': str(g['optional']['unused_total']),
    '互赠': f"{g['social']['donate_total']:,}", '回收': f"{g['social']['recycle_total']:,}", '水位': g['meta']['watermark_utc'],
}
bad = [k for k, v in checks.items() if v not in txt]
for r in ['1超R', '2大R', '3中R', '4小R', '5非R']:
    a = g['pay_cardbook_cash'][r]
    for v in (pct(a['pay_rate']), f"${a['arpu_payer']:,.2f}"):
        if v not in txt: bad.append(f'{r}:{v}')
ext = re.findall(r'(?:src|href)="(https?:[^"]+)"', h)
imgs = re.findall(r'<img\b', h)
print('checked', len(checks) + 10, 'values; mismatches:', bad or 'none')
print('external refs:', ext or 'none', '| <img> tags:', len(imgs))
raise SystemExit(1 if bad or ext else 0)
