# -*- coding: utf-8 -*-
r"""X3 DK 全量体检：给一批 DK（或一个关键词），一次性查清「图 / 注册 / 白名单」三层。

## 为什么要这个工具
「界面显示成别的活动的图」这个症状，根因永远在这三层之一，而三层**分别住在三个地方**：
| 层 | 位置 | 缺了会怎样 |
|---|---|---|
| 图文件 | `client/Assets/Res/UI/Spirits/**/*.png` | 注册再全也没东西可显示 |
| 注册   | `client/Assets/Editor/Config/DisplayKey/Display_*.asset`（`- key:` **不带 DK_ 前缀**） | 解析不到 |
| 白名单 | `client/Assets/Editor/Config/tableResInfo.txt`（导表产物，需 `copy_numeric_files.py` 刷） | `ToDisplayKeyAssetPath` 返回 "" |

任一层缺 ⇒ `ToDisplayKeyAssetPath` 返回 ""，控件**保留上一次加载的贴图**（**不是白图**）⇒ 串成别的活动的画面。
且这道闸 **Edit 模式不生效**，必须 Play 模式才复现。

## ⚠️ 两个把我坑过的路径/前缀陷阱（本工具已固化）
1. **X3 的 DK 目录是 `Assets/Editor/Config/DisplayKey/`**，不是 X2 的 `Assets/P2/Editor/DisplayKey/`。
   用错路径 → grep 全空 → 会得出「全部未注册」的假结论（我真的报过一次）。
2. **`Display_*.asset` 里的 key 不带 `DK_` 前缀**，而配置表里带。
   拿带前缀的串去比对不带前缀的库 → 同样全 miss。

## 用法
    python x3_dk_audit.py --grep anniv          # 按关键词扫配置表里出现的 DK
    python x3_dk_audit.py --keys DK_a DK_b      # 指定若干 DK
    python x3_dk_audit.py --grep anniv --only-bad

## 路径（2026-09-23 默认已切 x3-project）
    X3_CLIENT 默认 C:\x3-project\client；X3_TSV 默认 C:\x3-project\gdconfig\tsv（读磁盘=新仓，安全）。
    老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许），X3_TSV 指过去会直接拒绝。
"""
import argparse
import glob
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

CLIENT = os.environ.get("X3_CLIENT", r"C:\x3-project\client")
# 读磁盘 tsv：默认 x3-project 真源；X3_TSV 可指到自己 worktree 的 gdconfig\tsv，老仓一律拒绝
TSV = os.environ.get("X3_TSV") or os.path.join(RR.gdconfig_dir(RR.DEFAULT_REPO), "tsv")
if RR.is_banned(TSV):
    RR._die("X3_TSV=%s 指向已禁用的老仓，请改成 x3-project 的 gdconfig\\tsv" % TSV)
SPR = os.path.join(CLIENT, "Assets", "Res", "UI", "Spirits")
DKDIR = os.path.join(CLIENT, "Assets", "Editor", "Config", "DisplayKey")
WL = os.path.join(CLIENT, "Assets", "Editor", "Config", "tableResInfo.txt")
# 非 Sprite 类：图不在 Spirits 下，别按缺图判
NON_SPRITE = ("DK_Furniture_", "DK_Homeland_", "DK_Ship_", "DK_Fx_", "DK_Role_Spine_", "DK_Video")


def sprites():
    d = {}
    for p in glob.glob(os.path.join(SPR, "**", "*.png"), recursive=True):
        d.setdefault(os.path.basename(p)[:-4].lower(), p)
    return d


def registered():
    """Display_*.asset 里的 key（不带 DK_ 前缀）→ 所在文件。顺带带回 guid 是否为空。"""
    d = {}
    for p in glob.glob(os.path.join(DKDIR, "Display_*.asset")):
        cur = None
        for line in io.open(p, encoding="utf-8", errors="replace"):
            s = line.strip()
            if s.startswith("- key: "):
                cur = s[len("- key: "):].strip()
                d[cur.lower()] = [os.path.basename(p), ""]
            elif cur and s.startswith("guid: "):
                d[cur.lower()][1] = s[len("guid: "):].strip()
                cur = None
    return d


def whitelist():
    if not os.path.exists(WL):
        return None
    return set(l.strip().lower() for l in io.open(WL, encoding="utf-8", errors="replace") if l.strip())


def collect(pat):
    """从配置表里扫出所有含关键词的 DK，并记来源表。"""
    out = {}
    for t in glob.glob(os.path.join(TSV, "*.tsv")) + glob.glob(os.path.join(TSV, "i18n", "*.tsv")):
        try:
            txt = io.open(t, encoding="utf-8", newline="").read()
        except Exception:
            continue
        for m in re.finditer(r"DK_[A-Za-z0-9_']+", txt):
            k = m.group(0)
            if pat.lower() in k.lower():
                out.setdefault(k, set()).add(os.path.basename(t))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grep")
    ap.add_argument("--keys", nargs="*")
    ap.add_argument("--only-bad", action="store_true")
    a = ap.parse_args()

    src = collect(a.grep) if a.grep else {k: {"(手动指定)"} for k in (a.keys or [])}
    assert src, "没扫到任何 DK"

    sp, reg, wl = sprites(), registered(), whitelist()
    if wl is None:
        print("⚠️ 白名单 tableResInfo.txt 不存在 —— 先跑 copy_numeric_files.py")
    wltxt = " ".join(wl) if wl else ""

    rows, bad = [], 0
    for k in sorted(src):
        base = k[3:].lower() if k.startswith("DK_") else k.lower()
        non_sprite = k.startswith(NON_SPRITE)
        has_png = base in sp
        r = reg.get(base)
        in_wl = base in wltxt
        # 非 Sprite 类不按缺图判定
        ok = (non_sprite or has_png) and r and r[1] and in_wl
        if not ok:
            bad += 1
        rows.append((k, has_png, non_sprite, r, in_wl, ok, sorted(src[k])))

    print("扫到 %d 个 DK，其中 %d 个有问题\n" % (len(rows), bad))
    print("  %-52s %-6s %-7s %-6s %s" % ("DK", "图", "注册", "白名单", "来源表"))
    for k, has_png, non_sprite, r, in_wl, ok, s in rows:
        if a.only_bad and ok:
            continue
        png = "—非图" if non_sprite else ("✅" if has_png else "🔴无")
        rg = ("✅" + r[0].replace("Display_", "").replace(".asset", "")[:12]) if (r and r[1]) else \
             ("⚠️无guid" if r else "🔴未注册")
        print("  %-52s %-6s %-7s %-6s %s" % (k[:52], png, rg, "✅" if in_wl else "🔴",
                                             ",".join(x[:20] for x in s[:2])))
    print("\n三层任一缺 ⇒ 解析成空 ⇒ 控件沿用上一张贴图（不是白图）。Play 模式才复现。")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
