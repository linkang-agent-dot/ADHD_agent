# -*- coding: utf-8 -*-
"""3D 资产概念效果图批量生成（GRFal generate_image，默认 seedream）。

用法: python gen_concepts.py <spec.json> <输出目录> [key ...]
  spec.json：
    {
      "model": "seedream", "aspect_ratio": "square_hd",
      "style": "画风段（锁画风 / 材质 / 光照，写明只锁这些、造型必须不同，并列出禁止出现的参考资产造型元素）",
      "rules": "规则段（结构约束、节日元素怎么长进造型、MODEL ONLY 不画特效、机位 / 背景 / 构图）",
      "refs": ["参考图绝对路径（锁画风用，通常是同类现网资产的图标 / 截图）", ...],
      "items": {
        "AN_angler": {"desc": "这一款的结构描述（一个结构概念 + 一个视觉焦点）", "extra_refs": ["可选：改良某款时传它作基底"]},
        ...
      }
    }
  旧 spec 的款式表键名叫 "ships"，照样认（两个都写时用 "items"）。
  prompt = style + desc + " " + rules。每款落 <输出目录>/<key>.png 与 <key>_prompt.txt（提交原文 + 参考图清单）。
  已存在的 <key>.png 跳过（不覆盖已出过的图：换一批就换输出目录 v<N+1>）。各款并发提交。
"""
import concurrent.futures as cf
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _grfal import call, download, urls  # noqa: E402


def items(spec):
    return spec["items"] if "items" in spec else spec["ships"]


def run(spec, out, key):
    ship = items(spec)[key]
    png = os.path.join(out, key + ".png")
    if os.path.exists(png):
        return key, "SKIP 已存在 " + png
    refs = list(spec.get("refs", [])) + list(ship.get("extra_refs", []))
    for r in refs:
        if not os.path.isfile(r):
            return key, "FAIL 参考图不存在 " + r
    params = {"prompt": spec["style"] + ship["desc"] + " " + spec["rules"], "model": spec.get("model", "seedream"),
              "num_images": 1, "aspect_ratio": spec.get("aspect_ratio", "square_hd")}
    if refs:
        params["reference_images"] = []
    with open(os.path.join(out, key + "_prompt.txt"), "w", encoding="utf-8") as f:
        f.write(json.dumps({k: v for k, v in params.items() if k != "reference_images"}, ensure_ascii=False, indent=1)
                + "\nrefs: " + " | ".join(refs) + "\n")
    j = call("generate_image", params, [("reference_images", r) for r in refs], timeout=900)
    u = urls(j)
    if not u:
        return key, "FAIL " + json.dumps(j, ensure_ascii=False)[:600]
    download(u[0], png)
    return key, "OK " + png


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    out = os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    keys = sys.argv[3:] or list(items(spec))
    failed = 0
    with cf.ThreadPoolExecutor(len(keys)) as ex:
        for k, r in ex.map(lambda k: run(spec, out, k), keys):
            print(k, r, flush=True)
            failed += r.startswith("FAIL")
    if failed:
        sys.exit(1)   # 任一张失败即非 0 退出，免得后台跑时把 FAIL 当成功


if __name__ == "__main__":
    main()
