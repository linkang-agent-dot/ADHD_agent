# 节日套卡随机单抽模拟：N 抽集齐率 / 无回收满级率。改 CARDS 和 DRAWS 即可复用。
# 用法: python set_draw_sim.py
import random, statistics
CARDS = [('普通', .10, 4)]*6 + [('稀有', .075, 3)]*4 + [('传说', .05, 2)]*2  # (品质, 单张概率, 满级张数)
DRAWS = (20, 30, 40, 60); T = 20000
w = [c[1] for c in CARDS]; need = [c[2] for c in CARDS]; n = len(CARDS)
for k in DRAWS:
    full = allget = 0; got = []
    for _ in range(T):
        cnt = [0]*n
        for i in random.choices(range(n), weights=w, k=k): cnt[i] += 1
        allget += all(cnt); full += all(cnt[i] >= need[i] for i in range(n)); got.append(sum(1 for c in cnt if c))
    print(f"{k}抽 集齐率 {allget/T:.1%}  无回收满级率 {full/T:.1%}  平均集到 {statistics.mean(got):.1f}/{n}")
