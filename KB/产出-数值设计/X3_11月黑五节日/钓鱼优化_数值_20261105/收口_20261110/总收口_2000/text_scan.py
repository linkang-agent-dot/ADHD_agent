"""钓鱼3749 文案旧口径扫描（11-11，Claude）：列出 Text 表里含旧玩法说法的 FishingGame key，
并标出客户端映射表 FishingGameText.cs / 其他 .cs / 配置表是否还引用它、16 语言是否齐全。
用法：python -X utf8 text_scan.py [git ref]（默认 origin/feature/fishing-opt-df-20261105）
"""
import subprocess, sys, re, os, json
REPO = r"C:\x3p-wt-fishing-opt-20261105"
REF = sys.argv[1] if len(sys.argv) > 1 else "origin/feature/fishing-opt-df-20261105"
OLD = re.compile(r"订单|市集|集市|积分|kg|千克|公斤|交易|码头|渔村|额外|重量|克")
def show(path): return subprocess.run(["git", "-C", REPO, "show", f"{REF}:{path}"], capture_output=True).stdout.decode("utf-8", "replace")
T = show("gdconfig/tsv/i18n/Text__Text.tsv").split("\n")
LANG = T[0].split("\t")[3:19]
rows = {}
for l in T[3:]:
    c = l.split("\t")
    if len(c) > 4 and "FishingGame" in c[0]: rows[c[0]] = c
mapping = show("client/Assets/Scripts/UI/Actv/FishingGame/FishingGameText.cs")
lc_of = {v: k for k, v in re.findall(r'"(LC_[^"]+)",\s*"([^"]+)"', mapping)}
cs = subprocess.run(["git", "-C", REPO, "grep", "-h", "-o", r"LC_[A-Za-z0-9_]*", REF, "--", "client/Assets/Scripts/UI/Actv/FishingGame/*.cs", "client/Assets/Scripts/Entity/Player/Activity/*FishingGame*.cs"], capture_output=True).stdout.decode()
used_lc = {x.split(":")[-1] for x in cs.split()}
out = []
for k, c in rows.items():
    cn = c[3]
    if not OLD.search(cn): continue
    keys = k.split("|")
    lc = next((lc_of[x] for x in keys if x in lc_of), "")
    refs = sum(1 for x in used_lc if x == lc) if lc else 0
    cfg = subprocess.run(["git", "-C", REPO, "grep", "-l", keys[0], REF, "--", "gdconfig/tsv/*.tsv", ":!gdconfig/tsv/i18n/*"], capture_output=True).stdout.decode().strip()
    missing = [LANG[i] for i in range(16) if not (c[4 + i] if 4 + i < len(c) else "").strip()]
    out.append({"key": k, "cn": cn, "lc": lc, "client_ref": bool(lc and lc in used_lc), "cfg_ref": [x.split(":", 1)[-1] for x in cfg.split("\n") if x],
                "missing_lang": missing})
for o in out:
    print(f"{o['key'][:70]} | client={'Y' if o['client_ref'] else '-'} cfg={len(o['cfg_ref'])} miss={len(o['missing_lang'])} | {o['cn'][:70]}")
json.dump({"ref": REF, "lang": LANG, "rows": out}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "text_scan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
