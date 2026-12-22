# -*- coding: utf-8 -*-
"""概念图 → 去背景 → 混元 3D 3.6 单图高精模型（GRFal generate_3d model=hunyuan）。

用法: python run3d.py <概念图 png> <前缀> <大文件目录> <记录目录> [face_limit=1000000]
  大文件（cut.png / glb / 贴图）落 <大文件目录>/<前缀>/，不入库；
  参数与返回原文存 <记录目录>/<前缀>_params.txt / <前缀>_result.json（入库留档，remesh.py 从这里取高模地址）。
实测：face_limit=1000000 出约 98~99 万三角、单 GLB 约 45~50 MB、3 张 4096² PBR 贴图（底色 / 金属粗糙 / 法线），提交到下载约 5 分钟。
⚠️ 服务端任务提交后撤不回：方向没被用户拍板前不要提交。
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _grfal import call, download, ext_of, urls  # noqa: E402


def main():
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    src, prefix, big, log = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3]), os.path.abspath(sys.argv[4])
    face = int(sys.argv[5]) if len(sys.argv) > 5 else 1000000
    d = os.path.join(big, prefix)
    os.makedirs(d, exist_ok=True)
    os.makedirs(log, exist_ok=True)

    cut = os.path.join(d, "cut.png")
    if not os.path.exists(cut):
        j = call("remove_background", {"image_paths": []}, [("image_paths", src)], timeout=900)
        u = urls(j)
        if not u:
            print("CUT FAIL", json.dumps(j, ensure_ascii=False)[:800], flush=True)
            sys.exit(1)
        download(u[0], cut)
        print("CUT OK", cut, flush=True)

    params = {"model": "hunyuan", "face_limit": face, "image_paths": []}
    with open(os.path.join(log, prefix + "_params.txt"), "w", encoding="utf-8") as f:
        f.write(json.dumps(params) + "\ninput: " + src + " -> " + cut + "\n")
    j = call("generate_3d", params, [("image_paths", cut)])
    with open(os.path.join(log, prefix + "_result.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(j, ensure_ascii=False, indent=1))
    got = [download(u, os.path.join(d, prefix + ("" if i == 0 else "_%d" % i) + ext_of(u))) for i, u in enumerate(urls(j))]
    print(("3D OK " + " ".join(got)) if got else ("3D FAIL " + json.dumps(j, ensure_ascii=False)[:800]), flush=True)
    if not got:
        sys.exit(1)   # 失败要非 0 退出：后台跑时只看退出码会把 FAIL 当成功


if __name__ == "__main__":
    main()
