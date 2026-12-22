# 按表头英文名定位列：只改 Reward 组里 ItemID=52003 的 MinNum，断言旧值，原字节写回（只替换那一格）
import sys, io, csv
csv.field_size_limit(10**9)
path = sys.argv[1]
PLAN = {"85027":(3,2),"85032":(3,2),"85037":(5,4),"85042":(7,5),"85047":(11,8),"85052":(9,7),"85057":(15,11),
"85062":(17,13),"85065":(5,4),"85067":(23,17),"85070":(6,5),"85073":(20,15),"85075":(8,6),"85077":(30,23),
"85080":(11,8),"85085":(4,3),"85090":(8,6),"85092":(30,23),"85095":(12,9),"85097":(47,36),"85100":(14,11),
"85102":(47,36),"85105":(12,9),"85106":(40,30),"85109":(48,37)}
raw = io.open(path, encoding="utf-8", newline="").read()
rows = list(csv.reader(io.StringIO(raw), delimiter="\t"))
names = next(r for r in rows if "RewardID" in r and "MinNum" in r)
cR, cI, cM = names.index("RewardID"), names.index("ItemID"), names.index("MinNum")
lines = raw.split("\n"); hit = {}
for n, l in enumerate(lines):
    f = l.split("\t")
    if len(f) > cM and f[cR] in PLAN and f[cI] == "52003":
        old, new = PLAN[f[cR]]
        assert f[cM] == str(old), (f[cR], f[cM], old)
        assert f[cR] not in hit, ("dup", f[cR])
        f[cM] = str(new); lines[n] = "\t".join(f); hit[f[cR]] = (old, new)
assert len(hit) == len(PLAN), (len(hit), set(PLAN) - set(hit))
io.open(path, "w", encoding="utf-8", newline="").write("\n".join(lines))
print("ok", len(hit), "rows; 52003 sum in plan", sum(o for o,_ in PLAN.values()), "->", sum(n for _,n in PLAN.values()))
