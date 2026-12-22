# -*- coding: utf-8 -*-
"""3D 资产 DK 登记：只在 Display_<类别>.asset 末尾、Path_<类别>.asset 的 keys[] 与 values[] 末尾各追加一条（同数同序），
不碰既有条目；已存在的 key 跳过（可重复执行）。写法照 register_xmas_dk.py / register_creature_dk.py，过 displaykey_gate。

用法: python register_dk.py [--repo <Unity 所在工作区根>] [--dry-run]
         --entry "<类别>|<裸 key>|<资源路径(Assets/…)>|<desc>" [--entry …]
         [--duration "<特效 prefab 路径>|<秒>|<loop 0/1>"]
  类别 = Display_<类别>.asset / Path_<类别>.asset 的后缀：模型 Model（船皮由 UnitConfigTroop 表的 DK_Prefab 列引用；
  其它类型先查参照 prefab 的 DK 在哪一类、被哪张表引用）；航迹 / 命中特效 Effect；道具图标 Item。
  --duration 给航迹 / 命中这类独立特效 prefab 写 EffectDurationConfig（模型 prefab 里自带的常驻粒子不需要）。
  全部 exportCode 0：不加 DisplayKeyConfig 常量。登记完跑：
    py .agents/skills/displaykey/scripts/displaykey_gate.py --pre-commit
    py .agents/skills/displaykey/scripts/displaykey_gate.py --pre-save
"""
import argparse
import os
import re
from pathlib import Path


def read(p):
    raw = open(p, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    txt = raw[3:].decode("utf-8") if bom else raw.decode("utf-8")
    return txt, bom, ("\r\n" if "\r\n" in txt else "\n")


def write(p, txt, bom):
    open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + txt.encode("utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[5]))
    ap.add_argument("--entry", action="append", default=[])
    ap.add_argument("--duration", action="append", default=[])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if not a.entry and not a.duration:
        raise SystemExit("至少给一条 --entry 或 --duration")
    assets = os.path.join(a.repo, "client", "Assets")
    disp = os.path.join(assets, "Editor", "Config", "DisplayKey")
    path = os.path.join(assets, "Res", "Config", "DisplayKey")

    def guid_of(asset_rel):
        m = os.path.join(a.repo, "client", asset_rel) + ".meta"
        if not os.path.exists(m):
            raise SystemExit("资源还没有 .meta（先让 Unity 导入 / 装配）: " + m)
        return re.search(r"^guid: (\w+)", open(m, encoding="utf-8").read(), re.M).group(1)

    cats = set()
    for e in a.entry:
        cat, key, asset, desc = e.split("|", 3)
        cats.add(cat)
        guid = guid_of(asset)
        dp = os.path.join(disp, "Display_%s.asset" % cat)
        txt, bom, nl = read(dp)
        if re.search(r"^  - key: " + re.escape(key) + r"\s*$", txt, re.M):
            print("Display skip", key)
        else:
            txt = (txt if txt.endswith(nl) else txt + nl) + nl.join(
                ["  - key: " + key, "    type: " + cat, "    desc: " + desc, "    guid: " + guid, "    exportCode: 0"]) + nl
            if not a.dry_run:
                write(dp, txt, bom)
            print("Display +", cat, key, guid)
        pp = os.path.join(path, "Path_%s.asset" % cat)
        txt, bom, nl = read(pp)
        dk = "DK_" + key
        if re.search(r"^    - " + re.escape(dk) + r"\s*$", txt, re.M):
            print("Path skip", dk)
            continue
        i = txt.index(nl + "    values:" + nl)
        txt = txt[:i] + nl + "    - " + dk + txt[i:]
        txt = (txt if txt.endswith(nl) else txt + nl) + "    - key: %s%s      objPath: %s%s" % (dk, nl, asset, nl)
        if not a.dry_run:
            write(pp, txt, bom)
        print("Path +", dk)

    if a.duration:
        ep = os.path.join(assets, "Res", "Config", "EffectDurationConfig.asset")
        for d in a.duration:
            fx, dur, loop = d.split("|")
            txt, bom, nl = read(ep)
            if fx in txt:
                print("EffectDuration skip", fx)
                continue
            txt = (txt if txt.endswith(nl) else txt + nl) + nl.join(
                ["  - guid: " + guid_of(fx), "    assetPath: " + fx, "    duration: " + dur, "    loop: " + loop,
                 "    allowLoop: " + loop, "    category: 0", "    manualCategory: 0"]) + nl
            if not a.dry_run:
                write(ep, txt, bom)
            print("EffectDuration +", fx)

    for cat in sorted(cats):
        t = open(os.path.join(path, "Path_%s.asset" % cat), encoding="utf-8-sig").read()
        k = t[t.index("    keys:"):t.index("    values:")]
        v = t[t.index("    values:"):]
        nk, nv = len(re.findall(r"^    - DK_", k, re.M)), len(re.findall(r"^    - key: ", v, re.M))
        print("Path_%s: keys=%d values=%d %s" % (cat, nk, nv, "OK" if nk == nv else "MISMATCH"))


if __name__ == "__main__":
    main()
