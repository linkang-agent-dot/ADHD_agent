# roi_target.py 的延伸：特权改成「局内全部奖励 ×q」（不只击杀），二分 q 让中大额·一般·一键买齐 = 8.0×，再看六条路径
# 用法：python -X utf8 roi_target_allmult.py [目标=8.0]（先跑 roi_target.py 得到 s）
import json, sys
src = open('roi_target.py', encoding='utf-8').read().split('\nmid = next(')[0].replace("TARGET = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0", "TARGET = 4.0")
exec(src)
s = json.load(open('roi_target.json', encoding='utf-8'))['s']; GOAL = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
def fx_q(q, tag):
    TIER[3]['m'] = 1.0; fx = fixture(s * q, 3, tag)   # 全部奖励 ×q（含伤害档信物，见 path 的 s 传参）
    return fx
mid = next(p for p in PATHS if p['key'] == 'midgen')
lo, hi = 1.0, 4.0
for _ in range(10):
    q = (lo + hi) / 2; r = path(fx_q(q, 'qprobe'), mid, 3, s * q, 'qprobe')
    if r['roi'] > GOAL: hi = q
    else: lo = q
q = round((lo + hi) / 2, 3); fx = fx_q(q, 'qfinal'); res = {p['key']: path(fx, p, 3, s * q, 'qfinal') for p in PATHS}
base = json.load(open('roi_target.json', encoding='utf-8'))['res']
print('q', q)
for p in PATHS:
    b = base[f"0_{p['key']}"]; x = res[p['key']]
    print(p['name'], f"不买 ${b['value']:,.0f}", f"一键(全奖励×{q}) ${x['value']:,.0f} / {x['roi']:.2f}×", f"特权这笔钱换来 {(x['value'] - b['value']) / 59.99:.1f}×")
json.dump(dict(q=q, s=s, res=res), open('roi_target_allmult.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
