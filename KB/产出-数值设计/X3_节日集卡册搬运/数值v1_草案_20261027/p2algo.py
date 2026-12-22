# 按 P2 节日集卡册数值表（KB/方法论/节日集卡册数值.xlsx）的算法算 X3 节日册投放：
# 卡片定价 → 卡包期望价值 → 整期投放 → 期望不重复数量 / 付费缺口 / 重复回收
N = {3: 32, 4: 13, 5: 6, 6: 3}                     # X3 节日册各星级件数
VAL = {3: 0.08, 4: 0.5, 5: 2.0, 6: 8.0}            # 卡价($)：X3 3★≈P2 1~2★、4★≈P2 3★、5★≈P2 4★、6★≈P2 5★
PROB = {'蓝': {3: 1.0}, '紫': {3: .8, 4: .2}, '橙': {3: .7, 4: .22, 5: .08}, '红': {3: .6, 4: .25, 5: .10, 6: .05}}
def chest_val(c): return sum(p * VAL[s] for s, p in PROB[c].items())
def evaluate(plan, title):
    k = {s: sum(n * PROB[c].get(s, 0) for c, n in plan.items()) for s in N}
    print(f'\n## {title}  投放 {plan}  总价值 ${sum(n*chest_val(c) for c,n in plan.items()):.1f}')
    for s in N:
        uniq = N[s] * (1 - (1 - 1 / N[s]) ** k[s]); dup = k[s] - uniq
        print(f'  {s}★ 期望抽到 {k[s]:5.1f} 张 | 不重复 {uniq:4.1f}/{N[s]} ({uniq/N[s]:.0%}) | 缺口 {N[s]-uniq:3.1f} 张(${(N[s]-uniq)*VAL[s]:.1f}) | 重复 {dup:4.1f}')
print('宝箱期望价值:', {c: round(chest_val(c), 3) for c in PROB})
# P2 科技节免费投放金字塔 105/80/30/10/5 白绿蓝紫金 → 按同比例映射到蓝紫橙红
evaluate({'蓝': 105, '紫': 80, '橙': 30, '红': 10}, 'A 照搬 P2 金字塔（白绿蓝紫→蓝紫橙红）')
evaluate({'蓝': 60, '紫': 50, '橙': 40, '红': 10}, 'B 加厚高档')
