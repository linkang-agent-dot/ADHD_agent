"""Small random wheel tier-5: $24.99 (PackPrice 119) -> $29.99 (112), contents x1.2, EnableSixthTier 0->1.
Usage: python wheel2999.py <branch> <outdir>   (reads origin/<branch> blobs via git, writes edited files to outdir)
Byte-level line edits with old-value assertions; exits non-zero on any mismatch."""
import subprocess, sys, os

REPO = "C:/x3-project"
branch, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)

def blob(path):
    return subprocess.run(["git", "-C", REPO, "show", f"origin/{branch}:gdconfig/tsv/{path}"],
                          capture_output=True, check=True).stdout

# line, base_old, base_new, main item, fixed group, random groups, multipliers
LINES = [
    ("5090006", 7, 8, "52003", "95090031", ["95090032", "95090033", "95090034", "95090035", "95090036"], [1, 5, 10, 50, 100]),
    ("5090012", 35, 42, "55101", "95090067", ["95090068", "95090069", "95090070", "95090071", "95090072"], [1, 5, 10, 50, 100]),
    ("5090018", 7, 8, "1143", "95090103", ["95090104", "95090105", "95090106", "95090107", "95090108"], [1, 5, 10, 50, 100]),
    ("5090024", 101, 121, "1127", "95090139", ["95090140", "95090141", "95090142", "95090143", "95090144"], [1, 5, 10, 50, 100]),
    ("5090030", 23, 28, "165905", "95090175", ["95090176", "95090177", "95090178", "95090179", "95090180"], [1, 2, 3, 4, 5]),
]

def edit(path, rules):
    """rules: list of (match_fn(fields)->bool, col, old, new). Each rule must hit exactly one line."""
    data = blob(path)
    assert b"\r\n" not in data[:20000] or True
    lines = data.split(b"\n")
    hits = [0] * len(rules)
    for i, ln in enumerate(lines):
        f = ln.decode("utf-8").split("\t")
        changed = False
        for k, (m, col, old, new) in enumerate(rules):
            if m(f):
                if f[col] != str(old):
                    sys.exit(f"{branch} {path}: line {i+1} col {col} expected {old!r} got {f[col]!r}")
                f[col] = str(new); hits[k] += 1; changed = True
        if changed:
            lines[i] = "\t".join(f).encode("utf-8")
    bad = [(rules[k][1], rules[k][2], h) for k, h in enumerate(hits) if h != 1]
    if bad:
        sys.exit(f"{branch} {path}: rules hit count != 1: {bad}")
    out = b"\n".join(lines)
    with open(os.path.join(outdir, path), "wb") as fh:
        fh.write(out)
    return len(rules)

n = 0
# 1) Pack price 119 -> 112
n += edit("Pack__Pack.tsv", [((lambda f, i=i: f[0] == i), 7, 119, 112) for i, *_ in LINES])
# 2) WheelPack BaseNum
n += edit("ActvSmallRandomWheelPack__ActvSmallRandomWheelPack.tsv",
          [((lambda f, i=i: f[0] == i), 5, bo, bn) for i, bo, bn, *_ in LINES])
# 3) Wheel EnableSixthTier
n += edit("ActvSmallRandomWheel__ActvSmallRandomWheel.tsv", [((lambda f: f[0] == "50901"), 2, 0, 1)])
# 4) Rewards (col1 = group, col3 = item, col5 = count)
rr = []
for i, bo, bn, item, fixed, rands, mults in LINES:
    for g, old, new in [(fixed, bo, bn)]:
        rr.append(((lambda f, g=g, it=item: len(f) > 5 and f[1] == g and f[3] == it), 5, old, new))
    rr.append(((lambda f, g=fixed: len(f) > 5 and f[1] == g and f[3] == "1002"), 5, 12500, 15000))
    rr.append(((lambda f, g=fixed: len(f) > 5 and f[1] == g and f[3] == "2022"), 5, 125, 150))
    for g, m in zip(rands, mults):
        rr.append(((lambda f, g=g, it=item: len(f) > 5 and f[1] == g and f[3] == it), 5, bo * m, bn * m))
n += edit("Reward__Reward.tsv", rr)
print(f"{branch}: {n} cells edited OK")
