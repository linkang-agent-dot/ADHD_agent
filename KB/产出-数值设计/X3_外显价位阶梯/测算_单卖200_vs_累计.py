# B 方案按 $200 单卖重算：可买人群 = 本期没从 5000 次拿到传说的节日付费玩家；转化参照 $99.99 赛米拉 / $150 月影全套
fest = {"超R": 77, "大R": 157, "中R": 779}
got5000 = {"超R": 28, "大R": 10, "中R": 10}
ref99 = {"超R": 0.25, "大R": 0.08, "中R": 0.009}     # 赛米拉 $99.99 实际获取率（占该层节日付费玩家）
ref150 = {"超R": 0.30, "大R": 0.10, "中R": 0.012}    # 月影全套 $150
out=[]
for lab, k in [("保守(按$150全套的一半)", 0.5), ("乐观(按$150全套)", 1.0)]:
    buyers = {r: (fest[r]-got5000[r]) * ref150[r] * k for r in fest}
    n = sum(buyers.values())
    out.append(f"{lab}: " + " ".join(f"{r}{v:.1f}" for r, v in buyers.items()) + f" 合计{n:.1f}人 → ${n*199.99:,.0f}")
# 5000 次拉力被截流：刚过 5000 门槛（≤$800）的 16 人，若有 25–50% 改成买 $200 后不再冲，每人少约 $685-$385=$300
for p in (0.25, 0.5):
    out.append(f"截流 {p:.0%}: 16×{p}×$300 = -${16*p*300:,.0f}")
open(r"C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\eed42a68-d185-4b13-ac3a-730933a0e0a4\scratchpad\b200.txt","w",encoding="utf-8").write("\n".join(out))
