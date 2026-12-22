# -*- coding: utf-8 -*-
"""混元高模 → GRFal remesh_3d_model 重拓扑并把高精贴图烘到低模（面数预算按资产类型卡；船皮 ≤ 1.5 万三角面）。

用法: python remesh.py <记录目录> <大文件目录> <前缀> [<前缀> ...] [-v auto,tri12k,h3d12k] [--dry-run]
  -v 的档名除 auto 外都按「h3d<N>k / tri<N>k」解析：h3d = Hyper3D Low Poly、tri = tripo 三角面，face_limit = N × 1000。
     面数预算不是 1.5 万的类型按预算点档（例：参照 8600 三角 → h3d8k）；h3d12k、tri12k 就是这个规则下的两档。
  --dry-run：只打印各档参数，不提交（GRFal 任务提交后撤不回）。
  高模地址取 <记录目录>/<前缀>_result.json（run3d.py 的返回）里的 .glb；
  产物落 <大文件目录>/<前缀>/RM_<档>.*（第一个文件不带序号，其余 _1/_2…；auto 档常见 RM_auto.glb + RM_auto_1.fbx），
  参数与返回存 <记录目录>/RM_<前缀>_<档>_params.txt / _result.json。各前缀 × 各档并发。
**默认只跑 h3d12k 一档**（2026-12-04 用户：「后面都用 hyper3d，不浪费额度了」）；另两档要对照时用 -v 显式点名。
三档实测（输入约 95~99 万面）：
  auto   : tripo 四边面、自适应（face_limit=0）→ 1.28~1.48 万三角，真四边面，直接出 FBX；鮟鱇 / 海象最好，但发条船丢了钥匙轴、天鹅翅膀羽毛切碎
  tri12k : tripo 三角面、face_limit=12000 → 1.6~1.8 万三角，超标（face_limit 不是硬上限）
  h3d12k : Hyper3D Low Poly、face_limit=12000 → 0.9~1.0 万三角，更封闭、细件 / 细长独立件 / 薄羽保得最好，只出 GLB —— 默认
"""
import concurrent.futures as cf
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _grfal import call, download, ext_of, urls  # noqa: E402

VARIANTS = {
    "auto": {"model": "tripo", "quad": True, "face_limit": 0},
}
KIND = {"h3d": {"model": "hyper3d_lowpoly", "quad": False}, "tri": {"model": "tripo", "quad": False}}


def variant(v):
    """auto 固定；其余 h3d<N>k / tri<N>k → face_limit = N × 1000。"""
    if v in VARIANTS:
        return VARIANTS[v]
    m = re.fullmatch(r"(h3d|tri)(\d+)k", v)
    if not m:
        raise SystemExit("档名不认识: %s（可用 auto、h3d<N>k、tri<N>k）" % v)
    return {**KIND[m.group(1)], "face_limit": int(m.group(2)) * 1000}


def run(log, big, prefix, v, dry=False):
    j0 = json.load(open(os.path.join(log, prefix + "_result.json"), encoding="utf-8"))
    src = next((u for u in urls(j0) if u.split("?")[0].endswith(".glb")), None)
    if not src:
        return "%s %s FAIL 高模返回里没有 .glb" % (prefix, v)
    params = {"model_file": src, "bake": True, **variant(v)}
    if dry:
        return "%s %s DRY %s" % (prefix, v, json.dumps({k: x for k, x in params.items() if k != "model_file"}))
    tag = "RM_%s_%s" % (prefix, v)
    with open(os.path.join(log, tag + "_params.txt"), "w", encoding="utf-8") as f:
        f.write(json.dumps(params) + "\n")
    j = call("remesh_3d_model", params, [], timeout=3600)
    with open(os.path.join(log, tag + "_result.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(j, ensure_ascii=False, indent=1))
    d = os.path.join(big, prefix)
    got = [download(u, os.path.join(d, "RM_%s%s%s" % (v, "" if i == 0 else "_%d" % i, ext_of(u)))) for i, u in enumerate(urls(j))]
    return tag + (" OK " + " ".join(got) if got else " FAIL " + json.dumps(j, ensure_ascii=False)[:600])


def main():
    args = sys.argv[1:]
    vs = ["h3d12k"]          # 默认只跑 Hyper3D（用户 12-04 定，省额度）
    dry = "--dry-run" in args
    args = [x for x in args if x != "--dry-run"]
    if "-v" in args:
        i = args.index("-v")
        vs = args[i + 1].split(",")
        args = args[:i] + args[i + 2:]
    if len(args) < 3:
        raise SystemExit(__doc__)
    log, big, prefixes = os.path.abspath(args[0]), os.path.abspath(args[1]), args[2:]
    for v in vs:
        variant(v)           # 档名先全部校验，免得并发提交了一半才报错
    jobs = [(p, v) for p in prefixes for v in vs]
    failed = 0
    with cf.ThreadPoolExecutor(len(jobs)) as ex:
        for r in ex.map(lambda pv: run(log, big, *pv, dry=dry), jobs):
            print(r, flush=True)
            failed += " FAIL " in r
    if failed:
        sys.exit(1)   # 任一档失败即非 0 退出，免得后台跑时把 FAIL 当成功


if __name__ == "__main__":
    main()
