#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys; sys.exit(3)  # LOCAL-TEMP-SKIP-ASTC 本地临时跳过ASTC推荐(10-22),测完删除
"""单张贴图 → ASTC 推荐压缩档（Unity 导入期实时调用，无表、不查缓存）。

两种用法：
  常驻（主路径，由 C# AstcRecommendBridge 拉起）：
      python recommend.py --serve
      启动后立即向 stdout 打印一行 {"ready":true,...}（import 失败则进程非 0 退出，
      C# 据此触发 pip 自愈）。此后逐行读 stdin 请求，逐行写 stdout 应答：
        -> {"path":"<png绝对路径>", "max_edge":<int，0=不限制>}
        <- {"ok":true,"tier":"6x6"|"8x8"|"10x10","elapsed":<秒>}
        <- {"ok":false,"reason":"...","elapsed":<秒>}
      {"cmd":"quit"} 或 stdin EOF 退出。
  单次（手工验证）：
      python recommend.py --path <图> [--max-edge 2048]

档位映射（对齐 astc_perceptual_judge.judge_tiers 语义）：
  safe_tier == "ASTC_10x10" → 10x10；"ASTC_8x8" → 8x8；None → 6x6（保持现状不降）。
判定口径：
  - base = 原图自压 6x6 的产物 —— T_JND=0.70 / T_RAW_DE=3.50 是在「6x6→候选档」的
    增量口径上标定的（354 样本），换成"原图→候选"绝对口径会错判，勿改 base。
  - 自压用 astc-encoder-py（astcenc 官方绑定），不依赖 Unity 导入管线。
  - 12x12 不参与推荐：无任何人工标注，首轮 8 样本上算法判出的 12x12 被 100% 否决
    （见 astc_perceptual_judge.py 的 judge_tiers 注释）。
  - max_edge 对应 Unity 侧 TextureFormatPolicy.GetLongestEdge（= min(源尺寸, 生效
    maxTextureSize)）：Unity 实压的是 clamp 后的纹理，判定必须用同一尺度。
"""
import argparse
import concurrent.futures as cf
import json
import os
import shutil
import sys
import tempfile
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from PIL import Image

import astc_encoder as ae
import astc_perceptual_judge as J

# 候选档 → (块宽, 块高)。6x6 恒为 base，不进候选。
CANDIDATE_TIERS = {"ASTC_8x8": (8, 8), "ASTC_10x10": (10, 10)}


def roundtrip(rgba_u8, bx, by):
    """内存自压 ASTC 再解回 RGBA（LDR_SRGB）。压法搬自标定脚本 E:/tmp/trial_v2.py:34。

    threads：ASTC 各块编码相互独立，多线程与单线程产物逐位一致（实测 2048² 三档
    np.array_equal==True，13.05s→1.49s@16线程）——纯提速，不动判定口径。
    """
    h, w = rgba_u8.shape[:2]
    cfg = ae.ASTCConfig(ae.ASTCProfile.LDR_SRGB, bx, by, 1, 60)
    ctx = ae.ASTCContext(cfg, max(1, (os.cpu_count() or 4)))
    sw = ae.ASTCSwizzle.from_str("RGBA")
    blob = ctx.compress(ae.ASTCImage(ae.ASTCType.U8, w, h, 1, data=rgba_u8.tobytes()), sw)
    out = ae.ASTCImage(ae.ASTCType.U8, w, h, 1)
    ctx.decompress(blob, out, sw)
    return np.frombuffer(out.data, dtype=np.uint8).reshape(h, w, 4).copy()


def clamp_max_edge(rgba_u8, max_edge):
    """按 Unity 生效尺寸等比缩小（Mitchell≈LANCZOS，抽样交叉校验可接受其差异）。"""
    h, w = rgba_u8.shape[:2]
    if not max_edge or max(w, h) <= max_edge:
        return rgba_u8
    scale = max_edge / max(w, h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    return np.asarray(Image.fromarray(rgba_u8).resize((nw, nh), Image.LANCZOS), dtype=np.uint8)


def recommend(path, max_edge=0):
    """一张图进 → ("6x6"|"8x8"|"10x10", 耗时秒)。异常上抛，由调用方转成 ok=false。

    性能口径（16 核机实测）：ASTC 各块编码独立 → ctx 多线程产物逐位一致；
    三档 roundtrip 相互独立 → 线程池并发；evaluate 的底色轮/档位对亦独立
    （pair_workers/bg_workers 见 astc_perceptual_judge 文档）。全部为纯提速，
    判定结果与串行一致。
    """
    t0 = time.time()
    src = np.asarray(Image.open(path).convert("RGBA"), dtype=np.uint8)
    src = clamp_max_edge(src, max_edge)
    tmpdir = tempfile.mkdtemp(prefix="astc_rec_")
    try:
        def _rt_save(name, bx, by):
            p = os.path.join(tmpdir, name + ".png")
            Image.fromarray(roundtrip(src, bx, by)).save(p)
            return name, p

        with cf.ThreadPoolExecutor(max_workers=3) as ex:
            results = dict(ex.map(lambda a: _rt_save(*a),
                                  [("ASTC_6x6", 6, 6)] + [(n, bx, by)
                                                          for n, (bx, by) in CANDIDATE_TIERS.items()]))
        base_png = results.pop("ASTC_6x6")
        verdict = J.judge_tiers(base_png, results, J.ViewingCondition(),
                                pair_workers=2, bg_workers=3)
        tier = (verdict["safe_tier"] or "ASTC_6x6").replace("ASTC_", "")
        return tier, time.time() - t0
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def _respond(payload):
    # ensure_ascii=True：路径含中文时输出 \uXXXX，C# ReadLine 无编码歧义。
    sys.stdout.write(json.dumps(payload) + "\n")
    sys.stdout.flush()


def serve():
    _respond({"ready": True, "python": sys.version.split()[0]})
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        t0 = time.time()
        try:
            req = json.loads(line)
        except ValueError as ex:
            _respond({"ok": False, "reason": "bad json: %s" % ex, "elapsed": 0.0})
            continue
        # 合法 JSON 但非对象（"abc"/123/null）同样要挡：str.get 之类会抛
        # AttributeError 且不在下方 try 内 —— 常驻进程不能因单条坏请求退出。
        if not isinstance(req, dict):
            _respond({"ok": False, "reason": "request must be a JSON object", "elapsed": 0.0})
            continue
        if req.get("cmd") == "quit":
            break
        try:
            tier, elapsed = recommend(req["path"], int(req.get("max_edge") or 0))
            _respond({"ok": True, "tier": tier, "elapsed": elapsed})
        except Exception as ex:
            _respond({"ok": False, "reason": "%s: %s" % (type(ex).__name__, ex),
                      "elapsed": time.time() - t0})


def main(argv=None):
    ap = argparse.ArgumentParser(description="单张贴图的 ASTC 推荐档（常驻 --serve / 单次 --path）")
    ap.add_argument("--serve", action="store_true", help="常驻模式：逐行读 stdin JSON")
    ap.add_argument("--path", default=None, help="单次模式：贴图源文件绝对路径")
    ap.add_argument("--max-edge", type=int, default=0, help="Unity 生效最长边（0=按源尺寸）")
    args = ap.parse_args(argv)

    if args.serve:
        serve()
        return 0
    if not args.path:
        ap.error("--serve 与 --path 至少给一个")
    tier, elapsed = recommend(args.path, args.max_edge)
    print(json.dumps({"ok": True, "tier": tier, "elapsed": round(elapsed, 3)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
