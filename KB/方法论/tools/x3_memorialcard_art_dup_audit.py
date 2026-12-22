# -*- coding: utf-8 -*-
r"""X3 纪念卡美术链路审计：DK -> Display注册 -> guid -> 实际文件 -> 内容指纹。
抓四类问题：
  A 撞图  两张不同卡的大图/图标指向内容相同的文件（本次 卡84 被 frost_t2_face1 覆盖 即此类）
  B 悬空  DK 注册了 guid，但没有任何 .meta 拥有该 guid
  C 缺文件 guid 有归属 .meta，但同名资源文件不在盘上
  D 未注册 MemorialCard/Item 表里引用了 DK，Display_*.asset 里查不到
用法: python x3_memorialcard_art_dup_audit.py [--repo C:\x3-project] [--cfg <x3-project 或其 worktree>]
  --cfg 默认=--repo（读 <repo>/gdconfig/tsv/）。（2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
"""
import os, sys, re, hashlib, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

def build_guid_index(assets):
    idx = {}
    for root, dirs, files in os.walk(assets):
        dirs[:] = [d for d in dirs if d not in ("Library","Temp","obj",".git")]
        for fn in files:
            if not fn.endswith(".meta"): continue
            p = os.path.join(root, fn)
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    for _ in range(4):
                        ln = f.readline()
                        if not ln: break
                        if ln.startswith("guid:"):
                            idx[ln[5:].strip()] = p[:-5]
                            break
            except OSError:
                pass
    return idx

def load_dk_registry(assets):
    reg = {}
    dkdir = os.path.join(assets, "Editor", "Config", "DisplayKey")
    for fn in os.listdir(dkdir) if os.path.isdir(dkdir) else []:
        if not (fn.startswith("Display_") and fn.endswith(".asset")): continue
        cur = None
        for ln in open(os.path.join(dkdir, fn), encoding="utf-8", errors="ignore"):
            s = ln.strip()
            m = re.match(r"^-\s*key:\s*(\S+)$", s)
            if m: cur = m.group(1); continue
            m = re.match(r"^guid:\s*([0-9a-f]{32})$", s)
            if m and cur: reg[cur] = (m.group(1), fn); cur = None
    return reg

def fingerprint(path):
    """LFS 指针 -> 用 oid 当指纹；真文件 -> md5。"""
    try:
        with open(path, "rb") as f: head = f.read(200)
    except OSError:
        return None, None
    if head.startswith(b"version https://git-lfs"):
        m = re.search(rb"sha256:([0-9a-f]+)", head)
        return (("lfs:" + m.group(1).decode()[:16]) if m else "lfs:?"), os.path.getsize(path)
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return "md5:" + h.hexdigest()[:16], os.path.getsize(path)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=r"C:\x3-project")
    ap.add_argument("--cfg",  default=None, help="配置来源（x3-project 仓根/worktree/其 gdconfig 目录），默认=--repo")
    a = ap.parse_args()
    a.cfg = RR.gdconfig_dir(a.cfg or a.repo)   # 拒老仓；返回含 tsv/ 的 gdconfig 目录
    assets = os.path.join(a.repo, "client", "Assets")

    # 1. 收集卡 -> DK
    cards = {}
    mc = os.path.join(a.cfg, "tsv", "MemorialCard__MemorialCard.tsv")
    for i, ln in enumerate(open(mc, encoding="utf-8", errors="ignore")):
        if i < 4: continue
        c = ln.rstrip("\n").split("\t")
        if not c or not c[0].strip().isdigit(): continue
        no, name = c[0].strip(), (c[2] if len(c) > 2 else "")
        dks = {v.strip() for v in c[3:8] if v.strip().startswith("DK_")}
        if dks: cards[no] = (name, sorted(dks))
    it = os.path.join(a.cfg, "tsv", "Item__Item.tsv")
    icons = {}
    for i, ln in enumerate(open(it, encoding="utf-8", errors="ignore")):
        if i < 4: continue
        c = ln.rstrip("\n").split("\t")
        if not c or not c[0].strip().isdigit(): continue
        n = int(c[0])
        if 180000 <= n <= 180200 and len(c) > 20 and c[20].strip().startswith("DK_"):
            icons[(c[8].strip() if len(c) > 8 else "?")] = (c[0].strip(), c[20].strip())

    sys.stderr.write("  建 guid 索引...\n"); sys.stderr.flush()
    gidx = build_guid_index(assets)
    reg = load_dk_registry(assets)
    sys.stderr.write("  guid=%d  DK注册=%d\n" % (len(gidx), len(reg))); sys.stderr.flush()

    rows, probD = [], []
    def resolve(owner, kind, dk):
        key = dk[3:] if dk.startswith("DK_") else dk
        if key not in reg:
            probD.append((owner, kind, dk)); return
        guid, src = reg[key]
        path = gidx.get(guid)
        fp, sz = (fingerprint(path) if path and os.path.isfile(path) else (None, None))
        rows.append(dict(owner=owner, kind=kind, dk=dk, guid=guid, path=path, fp=fp, sz=sz))

    for no, (name, dks) in sorted(cards.items(), key=lambda x: int(x[0])):
        for dk in dks: resolve("卡%s %s" % (no, name), "大图", dk)
    for no, (iid, dk) in sorted(icons.items(), key=lambda x: (len(x[0]), x[0])):
        resolve("卡%s(道具%s)" % (no, iid), "图标", dk)

    probB = [r for r in rows if r["path"] is None]
    probC = [r for r in rows if r["path"] and r["fp"] is None]
    byfp = collections.defaultdict(list)
    for r in rows:
        if r["fp"]: byfp[(r["kind"], r["fp"])].append(r)
    probA = {k: v for k, v in byfp.items() if len({r["owner"] for r in v}) > 1}

    print("=" * 96)
    print("  X3 纪念卡美术链路审计   卡=%d  解析条目=%d" % (len(cards), len(rows)))
    print("=" * 96)
    print("\n【A 撞图】不同卡指向内容相同的图  —— %d 组" % len(probA))
    for (kind, fp), v in sorted(probA.items(), key=lambda x: -len(x[1])):
        print("  🔴 %s 指纹 %s  (%s B)" % (kind, fp, v[0]["sz"]))
        for r in v:
            print("       %-26s %s  ->  %s" % (r["owner"], r["dk"], (r["path"] or "").replace("\\", "/").split("Assets/")[-1]))
    if not probA: print("  ✅ 无")
    print("\n【B DK悬空】注册的 guid 没有归属文件 —— %d 条" % len(probB))
    for r in probB: print("  🔴 %-26s %-34s guid=%s" % (r["owner"], r["dk"], r["guid"]))
    if not probB: print("  ✅ 无")
    print("\n【C 文件缺失】—— %d 条" % len(probC))
    for r in probC: print("  🔴 %-26s %s -> %s" % (r["owner"], r["dk"], r["path"]))
    if not probC: print("  ✅ 无")
    print("\n【D DK未注册】表里引用但 Display_*.asset 无此 key —— %d 条" % len(probD))
    for o, k, dk in probD: print("  🔴 %-26s %s %s" % (o, k, dk))
    if not probD: print("  ✅ 无")
    print()
    return 1 if (probA or probB or probC or probD) else 0

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
