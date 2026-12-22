"""远航赛下期改动明细：origin/master 原表 vs 临时 WT 新表 → changes.json（render.py 读它出「改动明细」页）。
用法：python -X utf8 changes_dump.py [WT 路径，默认 C:/x3p-wt-regatta-tier]"""
import csv, io, json, subprocess, sys, collections
from pathlib import Path
WT = Path(sys.argv[1] if len(sys.argv) > 1 else "C:/x3p-wt-regatta-tier")
T = "gdconfig/tsv/ActvGuildRegatta__ActvGuildRegatta{}.tsv"
def old(name):
    s = subprocess.run(["git", "-C", "C:/x3-project", "show", "origin/master:" + T.format(name)], capture_output=True).stdout.decode("utf-8")
    return list(csv.reader(io.StringIO(s), delimiter="\t"))[6:]
def new(name):
    return list(csv.reader(io.open(WT / T.format(name), encoding="utf-8"), delimiter="\t"))[6:]
out = {"base": subprocess.run(["git", "-C", "C:/x3-project", "rev-parse", "--short", "origin/master"], capture_output=True, text=True).stdout.strip()}
LN = {"930101": "青铜", "930102": "白银", "930103": "黄金", "930104": "史诗", "930105": "传说"}
o, n = {x[0]: x for x in old("League")}, {x[0]: x for x in new("League")}
out["league"] = [{"league": LN[k], "up": [o[k][16], n[k][16]], "down": [o[k][18], n[k][18]], "title": [o[k][23], n[k][23]]} for k in LN]
o, n = {x[0]: x for x in old("")}, {x[0]: x for x in new("")}
out["main"] = {"prices": [o["9301"][5], n["9301"][5]], "extra": [o["9301"][14], n["9301"][14]]}
def node(rows):
    d = collections.defaultdict(list)
    for x in rows:
        if x[2] == "2": d[x[1]].append(int(x[3]))
    return d
o, n = node(old("Node")), node(new("Node"))
out["node"] = {g: [sorted(o[g]), sorted(n[g])] for g in sorted(o)}
def pas(rows):
    d = collections.defaultdict(list)
    for x in rows: d[x[1]].append(int(x[3]))
    return d
o, n = pas(old("Pass")), pas(new("Pass"))
out["pass"] = {g: [o[g], n[g]] for g in sorted(o)}
def task(rows):
    d = collections.defaultdict(list)
    for x in rows:
        if x[1] in ("9311", "9312", "9313", "9314"):
            d[(x[2], x[3])].append((x[1], int(x[7]), int(x[5]), int(x[9]), x[12], x[14]))
    return d
o, n = task(old("Task")), task(new("Task"))
rows = []
for k in sorted(set(o) | set(n), key=lambda k: (k[0], k[1])):
    def tiers(lst, pool_set):
        return [(m, c, s) for p, m, c, s, _, _ in sorted(lst, key=lambda r: r[1]) if p in pool_set]
    name = (n.get(k) or o.get(k))[0][5]
    cls = [(o.get(k) or [("", 0, 0, 0, "", "")])[0][4], (n.get(k) or [("", 0, 0, 0, "", "")])[0][4]]
    rows.append({"type": k[0], "param": k[1], "name": name,
                 "low": [tiers(o.get(k, []), {"9311"}), tiers(n.get(k, []), {"9311"})],
                 "high": [tiers(o.get(k, []), {"9313"}), tiers(n.get(k, []), {"9313"})],
                 "union_only": not any(p in ("9311", "9313") for p, *_ in (n.get(k) or o.get(k))),
                 "union": [tiers(o.get(k, []), {"9312"}), tiers(n.get(k, []), {"9312"})],
                 "union_high": [tiers(o.get(k, []), {"9314"}), tiers(n.get(k, []), {"9314"})],
                 "cls": cls, "status": "新增" if k not in o else ("删除" if k not in n else "")})
out["task"] = rows
out["task_rows"] = [sum(len(v) for v in o.values()), sum(len(v) for v in n.values())]
Path(__file__).with_name("changes.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("changes.json", len(rows), "task types", out["task_rows"])
