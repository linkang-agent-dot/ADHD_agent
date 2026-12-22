# -*- coding: utf-8 -*-
p = r"C:/Users/linkang/AppData/Local/Temp/claude/C--Users-linkang/e8a77ce2-b352-480f-88f3-6ed3d4e973cd/scratchpad/gen_report.py"
s = open(p, encoding="utf-8").read()

old_half = '''def half_table():
    tr = []
    for h, lbl, win_c, win_d in (("H1", "前半周 D0–D3", "07-31~08-03", "07-03~07-06"),
                                 ("H2", "后半周 D4–D6", "08-04~08-06", "07-07~07-09")):
        x = HALF[h]
        chg = x["c_total"] / x["d_total"] - 1
        cls = "up" if chg > 0.05 else ("down" if chg < -0.05 else "flat")
        top = sorted(x["rows"], key=lambda r: r["delta"])[:1][0]
        tr.append(f"<tr><td class='nm'>{lbl}</td><td class='n'>{money(x['c_total'])}</td>"
                  f"<td class='n dim'>{money(x['d_total'])}</td>"
                  f"<td class='n {cls}'><b>{chg:+.1%}</b></td>"
                  f"<td class='dim sm'>最大失血：{esc(top['fam'])} {top['delta']:+.2f}</td></tr>")
    return "".join(tr)'''

new_half = '''def half_table():
    tr = []
    for h, lbl, win_c, win_d in (("H1", "前半周 D0–D3", "07-31~08-03", "07-03~07-06"),
                                 ("H2", "后半周 D4–D6", "08-04~08-06", "07-07~07-09")):
        x = HALF[h]
        chg = x["c_total"] / x["d_total"] - 1
        cls = "up" if chg > 0.05 else ("down" if chg < -0.05 else "flat")
        neg = sorted([r for r in x["rows"] if r["delta"] < 0], key=lambda r: r["delta"])[:2]
        note = " · ".join(f"{esc(r['fam'])} {r['delta']:+.2f}" for r in neg)
        tr.append(f"<tr><td class='nm'>{lbl}<div class='sub2'>马 {win_c} ｜ 深 {win_d}</div></td>"
                  f"<td class='n'>{money(x['c_total'])}</td>"
                  f"<td class='n dim'>{money(x['d_total'])}</td>"
                  f"<td class='n {cls}'><b>{chg:+.1%}</b></td>"
                  f"<td class='n sm'>{x['c_payers']:,} / <span class='dim'>{x['d_payers']:,}</span></td>"
                  f"<td class='dim sm'>失血前二：{note}</td></tr>")
    return "".join(tr)'''
assert old_half in s, "half_table not found"
s = s.replace(old_half, new_half)

old_th = '<thead><tr><th class="l">窗口</th><th>马戏节日ARPU</th><th>深海节日ARPU</th><th>Δ%</th><th class="l">备注</th></tr></thead>'
new_th = ('<thead><tr><th class="l">窗口</th><th>马戏节日ARPU</th><th>深海节日ARPU</th><th>Δ%</th>'
          '<th>付费人数 马/深</th><th class="l">备注</th></tr></thead>')
assert old_th in s, "thead not found"
s = s.replace(old_th, new_th)

# 半周表前插入分母警示 lead
marker = '<div class="tblwrap"><table>\n<thead><tr><th class="l">窗口</th>'
lead = ('<p class="lead"><b>⚠️ 本表分母与 §② 不同。</b>这里每行用的是<b>该半周自身</b>的去重付费人数'
        '（马戏 {HALF["H1"]["c_payers"]:,} / {HALF["H2"]["c_payers"]:,}，'
        '深海 {HALF["H1"]["d_payers"]:,} / {HALF["H2"]["d_payers"]:,}），不是全周的 {cp:,} / {dp:,}。'
        '因此<b>前半周 + 后半周 ≠ 全周</b>（{money(HALF["H1"]["c_total"])} + {money(HALF["H2"]["c_total"])} ≠ {money(C_ARPU)}），'
        '两段只在各自内部做横向比较。</p>\n')
assert marker in s, "half table marker not found"
s = s.replace(marker, lead + marker)

open(p, "w", encoding="utf-8").write(s)
print("patch1 ok")
