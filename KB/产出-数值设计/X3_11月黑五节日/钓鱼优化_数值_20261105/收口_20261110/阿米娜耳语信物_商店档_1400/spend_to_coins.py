"""花多少钱一期能攒多少鱼币（钓鱼本身产出），用于给阿米娜耳语信物定价。

鱼饵来源：登录 14 + BP（按实际能到的等级领）+ 补给包 + 拼图 39（有 ≥$4.99 购买时；免费按 34 计，付费格拿不到）+ 首次返饵（随耗饵量）。
BP 积分 = 常规任务积分（情景假设）+ 20 × 耗饵；等级门槛 2000×15 + 1500×4（Lv20=36000）。
鱼币 = 普通鱼 Point × 竿倍率 + 三目标（按等级分档后的正式值），取自 tiered_rewards.json 的新号逐条模拟累计值，饵数之间线性插值。
不含：排行榜、存钱罐、每日礼包、图鉴里程碑、礼包直加币（都另账）。
"""
import json, itertools, os
HERE = os.path.dirname(os.path.abspath(__file__))
tr = json.load(open(os.path.join(HERE, "..", "等级返还曲线_1130", "tiered_rewards.json"), encoding="utf-8"))
bp = json.load(open(os.path.join(HERE, "..", "BP三轨奖励_照抄万圣_1300", "bp_rewards.json"), encoding="utf-8"))
CUM = sorted((int(n), v) for n, v in tr["cumulative"].items())
CUM = [(0, [0.0, 0.0, 0.0])] + CUM

def at(n):
    for (n0, v0), (n1, v1) in zip(CUM, CUM[1:]):
        if n <= n1:
            t = (n - n0) / (n1 - n0)
            return [a + (b - a) * t for a, b in zip(v0, v1)]
    (n0, v0), (n1, v1) = CUM[-2], CUM[-1]
    t = (n - n1) / (n1 - n0)
    return [b + (b - a) * t for a, b in zip(v0, v1)]

# BP 每级累计鱼饵（三条线）
BAIT_BY_LV = {"免费": [], "高级": [], "至尊": []}
rows = {r["Level"]: r for r in bp["bp"]}
def bait_of(note):
    return int(note.split("鱼饵×")[1]) if "鱼饵×" in note else 0
for k in BAIT_BY_LV:
    acc = 0
    for lv in range(1, 21):
        acc += bait_of(rows[lv][k + "说明"]); BAIT_BY_LV[k].append(acc)
THRESH = [0] + [2000 * i for i in range(1, 16)] + [30000 + 1500 * i for i in range(1, 5)]  # Lv1..Lv20 门槛

def bp_level(score):
    return max(i + 1 for i, t in enumerate(THRESH) if score >= t)

ROD_MULT = {"免费竿": 1.0, "$4.99竿": 1.2, "$19.99竿": 1.6, "$49.99全购": 2.0}

def season(regular_score, rod, bp_adv, bp_super, bait_packs, paid_any):
    """不动点迭代：耗饵量 ↔ BP 等级 ↔ 首次返饵。"""
    n = 100.0
    for _ in range(60):
        fc = at(n)[2]
        lv = bp_level(regular_score + 20 * n)
        b = 14 + BAIT_BY_LV["免费"][lv - 1] + (BAIT_BY_LV["高级"][lv - 1] if bp_adv else 0) \
            + (BAIT_BY_LV["至尊"][lv - 1] if bp_super else 0) + bait_packs + (39 if paid_any else 34) + fc
        n = 0.5 * n + 0.5 * b
    p, t, fc = at(n)
    return {"bait": n, "bp_lv": bp_level(regular_score + 20 * n), "coins": p * ROD_MULT[rod] + t, "first_bait": fc}

# 补给包：$4.99/25、$9.99/50、$19.99/100、$49.99/250、$99.99/500（每档限 1，按基础收益表 4903077~4903081）
PACKS = [(4.99, 25), (9.99, 50), (19.99, 100), (49.99, 250), (99.99, 500)]
RODS = [("免费竿", 0), ("$4.99竿", 4.99), ("$19.99竿", 4.99 + 19.99), ("$49.99全购", 49.99)]
REG = {"一般活跃": 16870, "低活跃": 8960}  # 7 日常规 BP 积分，沿 BP常规积分_1038 小额 / 免费情景

def enumerate_all(reg):
    out = []
    for rod, rc in RODS:
        for adv in (0, 1):
            for sup in (0, 1):
                for k in range(len(PACKS) + 1):
                    for combo in itertools.combinations(PACKS, k):
                        cost = rc + adv * 9.99 + sup * 19.99 + sum(c for c, _ in combo)
                        r = season(reg, rod, adv, sup, sum(b for _, b in combo), cost > 0)
                        out.append({"cost": round(cost, 2), "rod": rod, "bp_adv": adv, "bp_super": sup,
                                    "packs": [c for c, _ in combo], **r})
    return out

if __name__ == "__main__":
    res = {}
    for name, reg in REG.items():
        allc = enumerate_all(reg)
        res[name] = allc
        free = next(x for x in allc if x["cost"] == 0)
        print(f"== {name}（常规BP {reg} 分）免费：耗饵 {free['bait']:.0f}，BP Lv{free['bp_lv']}，鱼币 {free['coins']:.0f}")
        gen = next(x for x in allc if x["rod"] == "$49.99全购" and x["bp_adv"] and x["bp_super"] and x["packs"] == [19.99, 99.99])
        print(f"  一般路径 ${gen['cost']}（全购+双BP+补给$19.99+$99.99）：耗饵 {gen['bait']:.0f}，BP Lv{gen['bp_lv']}，鱼币 {gen['coins']:.0f}")
        for target in (3000, 4000, 4200, 5000, 6000, 8000, 10000):
            best = min((x for x in allc if x["coins"] >= target), key=lambda x: x["cost"], default=None)
            if best:
                print(f"  攒到 {target}：最少 ${best['cost']} = {best['rod']} + {'高级BP ' if best['bp_adv'] else ''}{'至尊BP ' if best['bp_super'] else ''}补给{best['packs']}（耗饵 {best['bait']:.0f}，币 {best['coins']:.0f}）")
    json.dump(res, open(os.path.join(HERE, "spend_to_coins.json"), "w", encoding="utf-8"), ensure_ascii=False)
