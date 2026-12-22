# -*- coding: utf-8 -*-
"""3D 资产落工程：导出目录里的 FBX + 烘焙图集 + 发光遮罩 + 粒子面片贴图 → <资源根>/<RootName>/{Fbx,Texture,Material,Anim,Fx}/。

用法: python stage_model.py --src <导出目录> --prefix <Prefix> --root <RootName> [--repo <Unity 所在工作区根>]
                          [--dest-dir <资源根，相对仓库根>] [--tpl-dir <贴图 .meta 模板目录，相对仓库根>]
                          [--tex <图集 png，缺省 <src>/<Prefix>_tex.png>] [--only fbx,tex,fxmask,particles] [--dry-run]
  --dest-dir：缺省 client/Assets/Res/Unit/WorldMap/Ship（船皮）；其它类型填参照 prefab 所在的分类目录，
              例 client/Assets/Res/Unit/WorldMap/Monster。
  --tpl-dir：缺省铜羽战扇贴图目录（船皮已上线的导入设置：图集 2048 sRGB ASTC、遮罩 1024 线性、面片线性不回绕）。
              目录里要有 CopperPlumeShipFx_tex / _fxmask0 / _fxdisc 三个 .png.meta；换类型时别处的导入设置
              不一样就把参照资产的 .meta 按这三个文件名复制进一个模板目录再指过来。
  --tex：用另一张图集落成 <Prefix>_tex.png（例：brighten_atlas.py 提亮后的版本；源图不动）。
  --only：只落其中几类（例：只换图集 --only tex，遮罩不重新量化、FBX 不重拷）。
  <导出目录> 里按 <Prefix> 命名：<Prefix>.fbx、<Prefix>_tex.png（2048 烘焙图集）、<Prefix>_fxmask0/1.png（1024 线性遮罩）、
  <Prefix>_fx*.png（其余都按粒子面片处理：fxdisc / fxring / fxflake / fxstar4 …）。
  --repo 缺省 = 本技能所在仓库根；Unity 开在别的工作区（如 worktree 会话装配到主工作区）时必须显式传。
规矩（照金树星辉号 stage_xmas.py）：
  - 图集 / 遮罩先 pngquant --quality 75-98 再落（图片入工程必须压缩），打印前后 KB 与 PSNR；
  - .meta 克隆铜羽战扇同类贴图的导入设置（图集 2048 sRGB ASTC、遮罩 1024 线性、面片线性不回绕）并换新 guid；
    已有 .meta 一律保留 guid（重跑只覆盖文件内容，不断引用）；
  - 粒子面片不过 pngquant（预乘数据被它按直通 alpha 量化会坏）；
  - FBX 的 .meta 由 Unity 生成；船皮的导入设置由 FestivalHeroShipBuilder 写，其它类型照参照 prefab 的 FBX 导入设置配。
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import uuid
from pathlib import Path

import numpy as np
from PIL import Image

TPL_REL = "client/Assets/Res/Unit/WorldMap/Ship/Ship_CopperPlume2026/Texture"   # 缺省模板 = 铜羽已上线贴图的 .meta
DEST_REL = "client/Assets/Res/Unit/WorldMap/Ship"                                 # 缺省资源根 = 船皮


def meta_from(tpl_dir, tpl, dst, dry):
    md = dst + ".meta"
    if os.path.exists(md):
        return re.search(r"^guid: (\w+)", open(md, encoding="utf-8").read(), re.M).group(1) + "（保留）"
    if dry:
        return "（将新建）"
    t = open(os.path.join(tpl_dir, tpl), encoding="utf-8").read()
    g = uuid.uuid4().hex
    t = re.sub(r"^guid: \w+", "guid: " + g, t, count=1, flags=re.M)
    t = re.sub(r"spriteID: \w+", lambda m: "spriteID: " + uuid.uuid4().hex, t)
    open(md, "w", encoding="utf-8", newline="\n").write(t)
    return g


def quant(src, dst, dry):
    if dry:
        return os.path.getsize(src) // 1024, -1, 0.0
    q = dst[:-4] + "_q.png"
    subprocess.run(["pngquant", "--quality", "75-98", "--force", "--output", q, src], check=True)
    a = np.asarray(Image.open(src).convert("RGB"), np.float64)
    b = np.asarray(Image.open(q).convert("RGB"), np.float64)
    mse = ((a - b) ** 2).mean()
    psnr = 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)
    shutil.move(q, dst)
    return os.path.getsize(src) // 1024, os.path.getsize(dst) // 1024, psnr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", required=True)
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--root", required=True, help="资产目录 / prefab 名，如 Ship_Xmas26Angler")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[5]))
    ap.add_argument("--dest-dir", default=DEST_REL)
    ap.add_argument("--tpl-dir", default=TPL_REL)
    ap.add_argument("--tex")
    ap.add_argument("--only", default="fbx,tex,fxmask,particles")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    src, p, dry = os.path.abspath(a.src), a.prefix, a.dry_run
    only = set(a.only.split(","))
    assert only <= {"fbx", "tex", "fxmask", "particles"}, only
    if a.tex:
        # 显式指定的图集缺了 / 被 --only 排除，都不能当「缺（跳过）」静默成功：调用方以为换上了提亮版，工程里还是旧图
        if "tex" not in only:
            raise SystemExit("给了 --tex 但 --only 里没有 tex，图集不会落：去掉 --only 或加上 tex")
        if not os.path.isfile(a.tex):
            raise SystemExit("--tex 指定的图集不存在: " + a.tex)
    tpl_dir = os.path.join(a.repo, a.tpl_dir)
    dst = os.path.join(a.repo, a.dest_dir, a.root)
    if not os.path.isdir(os.path.join(a.repo, a.dest_dir)):
        raise SystemExit("资源根不存在（--dest-dir / --repo 指错了？）: " + os.path.join(a.repo, a.dest_dir))
    if not os.path.isdir(tpl_dir):
        raise SystemExit("找不到贴图 .meta 模板目录（--repo 指错了？）: " + tpl_dir)
    print("目标", dst, "（dry-run）" if dry else "")
    if not dry:
        for sub in ("Fbx", "Texture", "Material", "Anim", "Fx"):
            os.makedirs(os.path.join(dst, sub), exist_ok=True)
    if "fbx" in only:
        fbx = os.path.join(dst, "Fbx", p + ".fbx")
        if not dry:
            shutil.copyfile(os.path.join(src, p + ".fbx"), fbx)
        print("fbx", os.path.getsize(os.path.join(src, p + ".fbx")) // 1024, "KB ->", fbx)
    for k, tpl in (("tex", "CopperPlumeShipFx_tex.png.meta"), ("fxmask0", "CopperPlumeShipFx_fxmask0.png.meta"),
                   ("fxmask1", "CopperPlumeShipFx_fxmask0.png.meta")):
        if ("tex" if k == "tex" else "fxmask") not in only:
            continue
        s = os.path.abspath(a.tex) if (k == "tex" and a.tex) else os.path.join(src, "%s_%s.png" % (p, k))
        if not os.path.exists(s):
            print(k, "缺（跳过）", s)
            continue
        d = os.path.join(dst, "Texture", "%s_%s.png" % (p, k))
        kb0, kb1, psnr = quant(s, d, dry)
        print(k, "%d -> %s KB  PSNR %.1f dB  guid %s  <- %s" % (kb0, kb1 if kb1 >= 0 else "?", psnr, meta_from(tpl_dir, tpl, d, dry), s))
    for s in (sorted(glob.glob(os.path.join(src, p + "_fx*.png"))) if "particles" in only else []):
        name = os.path.basename(s)
        if name.startswith(p + "_fxmask"):
            continue
        d = os.path.join(dst, "Texture", name)
        if not dry:
            shutil.copyfile(s, d)
        print(name[len(p) + 1:-4], os.path.getsize(s) // 1024, "KB guid", meta_from(tpl_dir, "CopperPlumeShipFx_fxdisc.png.meta", d, dry))


if __name__ == "__main__":
    main()
