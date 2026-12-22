"""渲染审计：HTML 里的关键数 == gt.json（二期）/首期 gt.json；无 None/nan、无外链资源。Run: python -X utf8 audit.py"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
G = json.loads((ROOT / "gt.json").read_text(encoding="utf-8"))
G1 = json.loads((ROOT.parent / "X3_公会远航赛_首期回归_20261103" / "gt.json").read_text(encoding="utf-8"))
H = (ROOT / "远航赛二期回归_FINAL.html").read_text(encoding="utf-8")
text = re.sub(r"<style[\s\S]*?</style>|<script[\s\S]*?</script>", "", H)
fails = []
def must(s, why):
    if s not in text:
        fails.append(f"缺 {s!r}（{why}）")
for g, tag in [(G, "二期"), (G1, "首期")]:
    A = g["coverage"]["全体"]
    must(f"{A['done']:,}", tag + "参与人数")
    must((f"{g['score']['全体']['max_rate']:.1f}%" if g is G else f"{100 * g['score']['全体']['max'] / g['score']['全体']['players']:.2f}%"), tag + "满级率")
    must(f"${g['pay_check']['regatta_usd_total']:,.2f}", tag + "通行证收入")
    must(f"{g['engagement']['全体']['gems']:,}", tag + "买次数钻石")
    for t in ["超R", "大R", "中R", "小R", "非R"]:
        must(f"{g['engagement'][t]['rate_of_active']:.1f}%", tag + t + " 参与率")
        must(f"{g['pay'][t]['buy_rate_payers']:.1f}%", tag + t + " 付费玩家购买率")
    for k in ["join", "enter", "accept"]:
        if k in A and k in G["coverage"]["全体"]:
            must(f"{A[k]:,}", tag + "漏斗 " + k)
must(f"{G['settle_check']['personal_mail_users']:,}", "组榜邮件领取")
assert G1["pay_check"]["regatta_usd_total"] == 1129.57 and G1["pay_check"]["orders"] == 43, "首期对账值变了"
assert G["pay_check"]["buyers_not_participant"] == 0
assert G["cap_fingerprint"]["over_cap"] == 0 and G["cap_fingerprint"]["gem_rows_gt_max"] == 0, "次数上限口径与线上不符"
assert G["settle_check"]["union_mail_users"] == 0
assert sum(G["level_dist"].values()) == G["meta"]["participants"]
assert sum(x["guilds"] for x in G["groups"]) == G["guild"]["guilds"]
for bad in ["None", "nan", "NaN", "undefined"]:
    if re.search(r"\b%s\b" % bad, text):
        fails.append("出现 " + bad)
if re.search(r'<(img|link|script)[^>]+(src|href)="(?!data:|#)', H):
    fails.append("有外链资源")
print("AUDIT", "PASS" if not fails else "FAIL", *fails, sep="\n")
