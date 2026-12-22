# -*- coding: utf-8 -*-
"""X3 道具资源体检：从**配置表**出发追到**磁盘文件**（配置 → DK → objPath → 真实文件）

和同目录 `x3_dk_registry_check.py` 是互补关系，别搞混：
  - `x3_dk_registry_check.py`：给一批 **DK 名**，查它在 Display / Path 两处**注册没有**
  - 本工具：给一批 **道具 ID**（或直接吃 git diff），把 `Item` 表的 4 个 DK 列全展开，
    逐个查注册 + **文件是否真在磁盘上 + 大小是否像 LFS 指针 + 是不是源节日占位图**

## 它能抓到、上面那个抓不到的三类问题
1. **DK 注册了、文件却不在**（有人删了 png 或路径写错）
2. **文件是 Git LFS 指针**（~130B 的文本），真图没下载 → 运行时空白
3. **objPath 指向源节日的图**（路径或 DK 名里带 circus/deepsea/summer…）= 换皮漏改的占位

## ⚠️ 一个必须知道的假阳性：objPath 可以是**目录**
`Path_Role.asset` 这类走**目录式查找**（objPath = `Assets/Res/UI/Spirits/Role/Character`，
运行时再按 DK 名拼文件名）。拿它当文件去 `os.path.exists` 会报"文件缺失"。
2026-08-24 周年庆实踩：`DK_Img_C_H_43_Skin02`（鎏金纪年·凌霜头像）被误报成缺件，
实际图在 `Role/Character Portraits/Img_C_H_43_Skin02.png`（目录名还带空格，跟 objPath 也不一样）。
⇒ 本工具遇到目录型 objPath 会标 `目录式` 并**尝试按 DK 名去目录里找同名 png** 再判。

## 它抓不到的（必须人眼补）
**图片内容错但规格/大小都正常**。实例：`DK_icon_card_image_84` 注册在、86KB、路径干净，
但图里画的还是马戏「鎏金魅影」紫发魔术师（大卡面早换成周年「月下定心」了，小图标没跟着换）。
⇒ 换皮收口时**必须把小图标平铺出来目视一遍**，别只信脚本全绿。

用法:
    python x3_item_resource_audit.py --ids 1226,1227,180085            # 默认 --repo C:/x3-project
    python x3_item_resource_audit.py --repo <x3-project worktree> --from-diff          # 吃工作区 diff 里出现的道具
    python x3_item_resource_audit.py --repo ... --ids ... --legacy circus,deepsea     # 自定占位关键词
"""
import argparse, io, os, re, glob, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

sys.stdout.reconfigure(encoding="utf-8")
CLIENT = os.environ.get("X3_CLIENT_REPO", r"C:\x3-project") + os.sep + "client"
DK_COLS = {20: "DK_Icon", 21: "DK_MiniIcon", 22: "DK_Prefab", 23: "DK_Background"}


def load_registry():
    """扫全部 Path_*.asset → {DK: (asset文件名, objPath)}"""
    reg = {}
    pat = os.path.join(CLIENT, "Assets", "Res", "Config", "DisplayKey", "Path_*.asset")
    files = glob.glob(pat)
    if not files:
        sys.exit("[错误] 找不到任何 Path_*.asset，检查 X3_CLIENT_REPO：%s" % CLIENT)
    for f in files:
        txt = io.open(f, encoding="utf-8", errors="ignore").read()
        b = os.path.basename(f)
        for m in re.finditer(r"key: (DK_\S+)\n\s*objPath: (\S+)", txt):
            reg[m.group(1)] = (b, m.group(2))
    return reg


def probe(dk, reg, legacy):
    """返回 (状态, objPath)"""
    if dk not in reg:
        return "DK未注册", ""
    _, p = reg[dk]
    full = os.path.join(CLIENT, p.replace("/", os.sep))
    if os.path.isdir(full):
        # 目录式：按 DK 名去目录里找同名 png（含相邻同前缀目录，名字可能带空格）
        stem = dk[3:] if dk.startswith("DK_") else dk
        parent = os.path.dirname(full)
        cands = glob.glob(os.path.join(parent, "*", stem + ".png")) + \
                glob.glob(os.path.join(full, stem + ".png"))
        if cands:
            return "OK 目录式 %.0fKB" % (os.path.getsize(cands[0]) / 1024), cands[0].replace(CLIENT + os.sep, "")
        return "目录式·未找到同名文件", p
    if not os.path.exists(full):
        return "文件缺失", p
    sz = os.path.getsize(full)
    if sz < 2000:
        return "疑似LFS指针(%dB)" % sz, p
    low = (p + "|" + dk).lower()
    for w in legacy:
        if w in low:
            return "源节日占位(%s) %.0fKB" % (w, sz / 1024), p
    if "MemorialCardUpgrade" in p and sz > 400 * 1024:
        return "大卡面当小图标 %.1fMB" % (sz / 1e6), p
    return "OK %.0fKB" % (sz / 1024), p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=RR.DEFAULT_REPO, help="x3-project 仓根/worktree（默认 %(default)s）；（2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）")
    ap.add_argument("--ids", default="", help="逗号分隔的道具 ID")
    ap.add_argument("--from-diff", action="store_true", help="额外吃工作区 git diff 里出现的道具 ID")
    ap.add_argument("--legacy", default="circus,deepsea,summer,egypt,nile,worldcup,wc_",
                    help="判定源节日占位的关键词")
    args = ap.parse_args()
    legacy = [w.strip().lower() for w in args.legacy.split(",") if w.strip()]

    args.repo = RR.resolve(args.repo)   # 拒老仓；git diff 必须在仓根跑（嵌套老仓 checkout 坑）
    itempath = os.path.join(RR.tsv_dir(args.repo), "Item__Item.tsv")
    ITEM = {}
    for ln in io.open(itempath, encoding="utf-8", newline="").read().split("\n"):
        f = ln.split("\t")
        if f and f[0].strip().isdigit():
            ITEM[f[0]] = f

    ids = {x.strip() for x in args.ids.split(",") if x.strip()}
    if args.from_diff:
        d = subprocess.run(["git", "diff", "--unified=0", "--", RR.TSV], cwd=args.repo,   # 只吃配置 tsv 的 diff
                           capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        for ln in d.split("\n"):
            if not ln.startswith("+") or ln.startswith("+++"):
                continue
            f = ln[1:].split("\t")
            for c in (0, 3, 6):
                if len(f) > c and f[c].strip().isdigit() and f[c] in ITEM:
                    ids.add(f[c])
    ids = {i for i in ids if i in ITEM}
    if not ids:
        sys.exit("[错误] 没有可查的道具 ID（--ids 为空且 --from-diff 没命中）")

    reg = load_registry()
    bad, ok = [], 0
    for i in sorted(ids, key=int):
        r = ITEM[i]
        for c, cname in DK_COLS.items():
            dk = r[c].strip() if len(r) > c else ""
            if not dk:
                continue
            st, p = probe(dk, reg, legacy)
            if st.startswith("OK"):
                ok += 1
            else:
                bad.append((i, r[1][:20], cname, dk, st, p))

    print("查了 %d 个道具 / %d 个 DK 引用，其中 %d 个正常" % (len(ids), ok + len(bad), ok))
    if bad:
        print("\n%-8s %-20s %-13s %-44s %-26s %s" % ("ItemID", "名字", "字段", "DK", "问题", "objPath"))
        for x in bad:
            print("%-8s %-20s %-13s %-44s %-26s %s" % x)
    print("\n有问题的条目: %d" % len(bad))
    print("⚠️ 脚本查不出「图片内容错但规格正常」——收口时务必把小图标平铺出来目视一遍。")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
