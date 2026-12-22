"""渲染审计：gt.json 关键数必须原样出现在 HTML 里；HTML 不许有外部资源。"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); G = json.load(open(os.path.join(H, '..', 'gt.json'), encoding='utf-8'))
s = open(os.path.join(H, '..', 'X3_黑五_折扣券一期回归_FINAL.html'), encoding='utf-8').read()
m = lambda x: f"${x:,.0f}"; p = lambda x: f"{x*100:.1f}%"
need = {'cov_win_rev': m(G['cov']['win_rev']), 'cov_pre_rev': m(G['cov']['pre_rev']), 'give': m(G['funnel']['give']), 'adj_lift': m(G['roi']['adj_lift']),
        'payers_win': f"{G['overall']['payers_win']:,}", 'payers_pre': f"{G['overall']['payers_pre']:,}", 'use_users': str(G['funnel']['use_users']),
        'use_rate': p(G['funnel']['use_rate_claimers']), 'use_rate_pay': p(G['funnel']['use_rate_claimed_payers']), 'claimers': f"{G['overall']['claimers']:,}",
        'rebate': str(G['funnel']['rebate']), 'capped': str(G['funnel']['capped_users']), 'ratio_adj': f"{G['roi']['lift_per_give_adj']:.2f}",
        'cov_pr_w': p(G['roi']['cov_payrate_win']), 'cov_pr_p': p(G['roi']['cov_payrate_pre'])}
HWG = G['halloween']
for k in ['bf_win|bf82', 'hw_win|hw102']:
    need[f'hw_{k}_payrate'] = p(HWG['like8'][k]['payrate']); need[f'hw_{k}_arpu'] = f"${HWG['like8'][k]['arpu']:.2f}"; need[f'hw_{k}_arppu'] = f"${HWG['like8'][k]['arppu']:.2f}"
need['hw_new_lift'] = m(HWG['lift_total_new']['total_lift']); need['hw_new_per_give'] = f"{HWG['lift_total_new']['per_give']:.2f}"
need['hw_like8_per_give'] = f"{HWG['lift_like8_full']['per_give']:.2f}"; need['hw_common_per_give'] = f"{HWG['lift_like8_common']['per_give']:.2f}"
for i, x in enumerate(HWG['sensitivity']):
    need[f'sens{i}_l8'] = f"{x['like8_per_give']:.2f}"; need[f'sens{i}_tot'] = f"{x['total_per_give']:.2f}"; need[f'sens{i}_lift'] = m(x['total_lift'])
for r in G['by_r']:
    need[f"r_{r['tier']}_give"] = m(r['give'])
miss = {k: v for k, v in need.items() if v not in s}
ext = re.findall(r'(?:src|href)="(?!#)([^"]+)"', s)
res = dict(checked=len(need), missing=miss, external_refs=ext, img_tags=len(re.findall(r'<img', s)), ok=not miss and not ext)
json.dump(res, open(os.path.join(H, '..', 'audit_result.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(res)
