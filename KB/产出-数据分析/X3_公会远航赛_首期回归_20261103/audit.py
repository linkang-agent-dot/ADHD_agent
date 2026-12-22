"""渲染审计：HTML 里的关键数 == gt.json；无 None/nan、无外链资源。Run: python -X utf8 audit.py"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
G = json.loads((ROOT / "gt.json").read_text(encoding="utf-8"))
H = (ROOT / "远航赛首期回归_FINAL.html").read_text(encoding="utf-8")
text = re.sub(r"<style[\s\S]*?</style>|<script[\s\S]*?</script>", "", H)
fails = []
def must(s, why):
    if s not in text:
        fails.append(f"缺 {s!r}（{why}）")
A = G["coverage"]["全体"]
must(f"{A['done']:,}", "参与人数")
must(f"{A['active']:,}", "登录人数")
must(f"{G['score']['全体']['max_rate']:.1f}%", "满级率")
must(f"${G['pay_check']['regatta_usd_total']:,.2f}", "通行证收入")
must(f"{G['engagement']['全体']['gems']:,}", "买次数钻石")
must(f"{G['groups_summary']['med_of_mean']:,}", "各组平均分中位")
for t in ["超R", "大R", "中R", "小R", "非R"]:
    must(f"{G['engagement'][t]['rate_of_active']:.1f}%", t + " 参与率")
    must(f"{G['pay'][t]['buy_rate_payers']:.1f}%", t + " 付费玩家购买率")
for k in ["join", "enter", "accept"]:
    if k in A:
        must(f"{A[k]:,}", "漏斗 " + k)
assert G["pay_check"]["regatta_usd_total"] == 1129.57 and G["pay_check"]["orders"] == 43, "与持续监控 01_付费监控 对账不一致"
assert sum(G["level_dist"].values()) == G["meta"]["participants"]
assert sum(x["guilds"] for x in G["groups"]) == G["guild"]["guilds"]
for bad in ["None", "nan", "NaN", "undefined"]:
    if re.search(r"\b%s\b" % bad, text):
        fails.append("出现 " + bad)
if re.search(r'<(img|link|script)[^>]+(src|href)="(?!data:|#)', H):
    fails.append("有外链资源")
print("AUDIT", "PASS" if not fails else "FAIL", *fails, sep="\n")
