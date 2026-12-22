import subprocess, re, sys
REPO = r"C:\x3-project"
SRC = "76821224313"
DF = "origin/dev_festival_11"
paths = [l.strip() for l in open(r"D:\tmp_whale\paths.txt", encoding="utf-8") if l.strip()]

def batch(specs):
    p = subprocess.run(["git", "-C", REPO, "cat-file", "--batch"], input="\n".join(specs).encode() + b"\n", capture_output=True)
    out, res, i = p.stdout, [], 0
    for _ in specs:
        nl = out.index(b"\n", i); hdr = out[i:nl].decode(); i = nl + 1
        if hdr.endswith("missing"): res.append(None); continue
        sz = int(hdr.split()[2]); res.append(out[i:i+sz]); i += sz + 1
    return res

metas = [p for p in paths if p.endswith(".meta")]
ours = {}
for p, b in zip(metas, batch([f"{SRC}:{p}" for p in metas])):
    m = re.search(rb"^guid: (\w+)", b, re.M)
    if m: ours[m.group(1).decode()] = p

# df11 meta guid index
ls = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", DF, "--", "client/Assets"], capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
dfmetas = [l.split("\t", 1)[1] for l in ls if l.endswith(".meta")]
hits = []
B = 5000
for k in range(0, len(dfmetas), B):
    chunk = dfmetas[k:k+B]
    for p, b in zip(chunk, batch([f"{DF}:{p}" for p in chunk])):
        if not b: continue
        m = re.search(rb"^guid: (\w+)", b, re.M)
        if m and m.group(1).decode() in ours: hits.append((m.group(1).decode(), ours[m.group(1).decode()], p))
for g, o, d in hits:
    ob, db = batch([f"{SRC}:{o[:-5]}", f"{DF}:{d[:-5]}"])
    om, dm = batch([f"{SRC}:{o}", f"{DF}:{d}"])
    print(g, "| ours:", o, "| df11:", d, "| asset_same:", ob == db, "| meta_same:", om == dm)
print("total", len(hits), "of", len(ours))
