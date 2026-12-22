"""描述性指标体检（12-10 用户定：含金量 / 效果分是描述效果的，不用来预测）：
稳定性 = 同一形式在不同周 / 不同节日的含金量波动；区分度 = 形式之间差异占总方差的比例（组间方差 / 总方差，类 ICC / η²）。
数据：validate.json 的 s3（P2 373 + X3 39 个模块周，含金量 B，周窗 N=7）。→ describe_check_output.txt"""
import json, os, collections, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); V = json.load(open(os.path.join(HERE, "validate.json"), encoding="utf-8"))
L = []
for proj in ("P2", "X3"):
    rows = V[proj]["s3"]
    if proj == "X3": key = lambda x: x["form"].replace("·锚点", "").replace("·连锁", "")
    else: key = lambda x: x["form"]
    g = collections.defaultdict(list)
    for x in rows: g[key(x)].append(x["Q"])
    allq = [x["Q"] for x in rows]; mu = st.mean(allq); tot = sum((q - mu) ** 2 for q in allq)
    between = sum(len(v) * (st.mean(v) - mu) ** 2 for v in g.values())
    multi = {k: v for k, v in g.items() if len(v) >= 3}
    within_sd = st.mean(st.pstdev(v) for v in multi.values()) if multi else None
    L.append(f"== {proj}：{len(rows)} 个模块周，{len(g)} 种形式 | 形式解释的方差 η² = {between/tot*100:.0f}% | 同形式周间波动（标准差，≥3 周的形式平均）{within_sd:.3f} vs 全体标准差 {st.pstdev(allq):.3f}")
    for k, v in sorted(g.items(), key=lambda kv: -st.mean(kv[1])):
        if len(v) >= 3 or proj == "X3":
            L.append(f"   {k:<22} 周数 {len(v):>3}  含金量均值 {st.mean(v):.3f}  波动 {st.pstdev(v):.3f}  区间 {min(v):.2f}~{max(v):.2f}")
open(os.path.join(HERE, "describe_check_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
