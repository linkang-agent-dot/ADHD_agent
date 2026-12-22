# -*- coding: utf-8 -*-
r"""按 P2 活动 ID 列出它挂的配置组件（类型 → ID 聚合），读本机 P2 客户端最新配置。

用法:
  python -X utf8 p2_actv_components.py 21129552 21129576 ...  [--cfg E:\P2\client\client\Assets\P2\Config\fo\config]
来源：activity_config.tsv 的 A_ARR_activity_components 列。2026-11 起 P2 配置在客户端主仓库里（不再是 p2/gdconfig 子模块），
先 `git -C E:\P2\client pull` 拿最新版。活动 ID 和中文名从 p2/gs 的 gdconf/def_activity_base.go 查（见 memory reference_p2_gs_repo）。
"""
import argparse, collections, csv, json, os

ap = argparse.ArgumentParser()
ap.add_argument("ids", nargs="+")
ap.add_argument("--cfg", default=r"E:\P2\client\client\Assets\P2\Config\fo\config")
a = ap.parse_args()
csv.field_size_limit(10 ** 9)
rows = list(csv.reader(open(os.path.join(a.cfg, "activity_config.tsv"), encoding="utf-8"), delimiter="\t"))
ci = rows[0].index("A_ARR_activity_components")
by = {r[0]: r for r in rows[1:] if r}
for i in a.ids:
    r = by.get(i)
    if not r:
        print(f"{i}: 最新配置里没有")
        continue
    comps = json.loads(r[ci] or "[]")
    agg = collections.OrderedDict()
    for c in comps:
        agg.setdefault(c["typ"], []).append(str(c["id"]))
    print(f"### {i} {r[1]}（组件 {len(comps)} 个）")
    for t, v in agg.items():
        print(f"- `{t}` ×{len(v)}：{', '.join(v)}")
    print()
