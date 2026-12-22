"""12-10 用户定规则（按 Top Heroes Top-Up Check-In 框架做 10 天）：「当天只有做完累计才会清0，如果没做完可以一直累计」。
口径：按天回放白名单充值；进度桶 bucket 跨天累计，某天 bucket ≥ $X 则点亮 1 格并清 0（一天最多 1 格）。
A=点亮当天溢出清零（用户原话「做完才清 0」）；B=溢出结转到第二天（对照，看差多少）；C=旧对照「当天单日 ≥$X」。→ route_sim2_output.txt"""
import os, collections
import route_sim as R   # 复用取数（会重跑 route_sim 的查询并覆盖其输出，结果不变）
U, tot, old = R.U, R.tot, R.old
def nodes(d, X, mode):
    b = 0; n = 0
    for day in sorted(d):
        a = d[day]
        if mode == "C": n += a >= X; continue
        b += a
        if b >= X: n += 1; b = 0 if mode == "A" else b - X
    return n
L = [f"黑五回放 · 白名单付费 {len(U)} 人 · 旧规则 $800 达成 {len(old)} 人"]
for X in (30, 50):
    for mode, name in (("C", "单日≥X（之前方案）"), ("A", "跨天累计·点亮清0（用户规则）"), ("B", "跨天累计·溢出结转")):
        k = {u: nodes(d, X, mode) for u, d in U.items()}
        dist = collections.Counter(min(v, 10) for v in k.values() if v > 0)
        r10 = {u for u, v in k.items() if v >= 10}
        L.append(f"${X} · {name}：10 格达成 {len(r10)} 人（旧 $800 也达成 {len(r10 & old)}）· 7-9 格 {sum(7<=v<10 for v in k.values())} · 5-6 格 {sum(5<=v<7 for v in k.values())} · 3-4 格 {sum(3<=v<5 for v in k.values())} · 1-2 格 {sum(1<=v<3 for v in k.values())}")
open(os.path.join(R.HERE, "route_sim2_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
