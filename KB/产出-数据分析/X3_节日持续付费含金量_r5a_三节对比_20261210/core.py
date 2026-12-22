"""核心指标：持续付费分 CPS = Σ S_B ÷ 同窗全游戏付费人数 = 付费率 × ARPPU × 含金量 × 7.5（读 gt2.json）。
一个数看好坏，三因子只用来解释涨跌。"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); g = json.load(open(os.path.join(HERE, "gt2.json"), encoding="utf-8"))
cps = lambda e: e["payrate"] * e["arppu"] * e["Q"] * 7.5
def row(name, e, pw, py):
    c = cps(e); f = lambda a, b: "—" if b is None else f"{(a/b-1)*100:+.0f}%"
    return f"| {name} | **{c:.1f}** | {f(c, pw and cps(pw))} | {f(c, py and cps(py))} | {e['payrate']*100:.1f}% | ${e['arppu']:.0f} | {e['Q']:.3f} |"
L = ["| 周 | 持续付费分 | 环比 | 同比 | 付费率 | ARPPU | 含金量 |", "|---|---|---|---|---|---|---|"]
FE = ["周年", "万圣", "黑五"]; NW = {"周年": 4, "万圣": 3, "黑五": 3}
for fn in FE:
    for i in range(1, NW[fn] + 1):
        e = g["week"][f"{fn} {i}"]["全部"]; pw = g["week"].get(f"{fn} {i-1}", {}).get("全部")
        pf = FE[FE.index(fn) - 1] if fn != "周年" else None; py = g["week"].get(f"{pf} {i}", {}).get("全部") if pf else None
        L.append(row(f"{fn} W{i}", e, pw, py))
L += ["", "| 大富翁期 | 持续付费分 | 环比 | 同比 | 付费率 | ARPPU | 含金量 |", "|---|---|---|---|---|---|---|"]
for fn in FE:
    phs = [k.split()[1] for k in g["mono_phase"] if k.startswith(fn)]
    for j, ph in enumerate(phs):
        e = g["mono_phase"][f"{fn} {ph}"]["全部"]; pw = g["mono_phase"][f"{fn} {phs[j-1]}"]["全部"] if j else None
        pf = FE[FE.index(fn) - 1] if fn != "周年" else None; py = g["mono_phase"].get(f"{pf} {ph}", {}).get("全部") if pf else None
        L.append(row(f"{fn} {ph}", e, pw, py))
L += ["", "| 节日·玩法 | 持续付费分 | | | 付费率 | ARPPU | 含金量 |", "|---|---|---|---|---|---|---|"]
for e in g["acts"]: L.append(row(f"{e['f']} {e['act']}（{e['N']}天）", e, None, None))
open(os.path.join(HERE, "核心指标.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))
