import subprocess
REPO = r"C:\x3-project"
BR = ["origin/dev", "origin/dev_festival", "origin/dev_festival_11", "origin/qa", "origin/master"]
def ids(br, t):
    out = subprocess.run(["git", "-C", REPO, "show", f"{br}:gdconfig/tsv/{t}.tsv"], capture_output=True).stdout.decode("utf-8", "replace")
    s = set()
    for l in out.splitlines()[7:]:
        c = l.split("\t")[0].strip()
        if c.isdigit(): s.add(int(c))
    return s
for t, rng in [("Ship__ShipSkin", range(25, 45)), ("UnitTroop__UnitConfigTroop", range(401020, 401040)),
               ("Ship__ShipSkinSuit", range(1001, 1006)), ("Item__Item", list(range(15160, 15200)) + list(range(81160, 81200)))]:
    used = set()
    for b in BR: used |= ids(b, t)
    print(t, "used:", sorted(x for x in rng if x in used))
    print("   free:", [x for x in rng if x not in used][:25])
