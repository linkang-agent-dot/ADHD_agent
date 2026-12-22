# -*- coding: utf-8 -*-
"""html_extract_assets.py — 单文件 HTML 内嵌 base64 资源反导出（html_inline_assets.py 的逆操作）

用法:
    python html_extract_assets.py <单文件.html> <输出目录> [--skip-existing <目录>]

- 提取所有 "文件名.ext": "data:image/...;base64,..." 形式的键（ASSETS 字典 / Object.assign 追加层通吃）
- 同键多次声明取最后一次（符合 Object.assign 运行时语义）
- --skip-existing: 递归扫描该目录已有文件名，跳过（用于往已有资源包补缺）
- 原子写盘（tmp + os.replace）

沉淀自 2026-08-18 X3 挖孔 demo 资源包补全（180 键 1:1 对齐实战）。
"""
import base64, os, re, sys


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    html_path, outdir = sys.argv[1], sys.argv[2]
    skip_dir = None
    if "--skip-existing" in sys.argv:
        skip_dir = sys.argv[sys.argv.index("--skip-existing") + 1]

    html = open(html_path, encoding="utf-8").read()
    assets = {}
    for m in re.finditer(
        r'"([A-Za-z0-9_.\-]+\.(?:png|webp|jpe?g|svg|gif))"\s*:\s*'
        r'"(data:[a-z]+/[a-z+.\-]+;base64,[A-Za-z0-9+/=]+)"', html):
        assets[m.group(1)] = m.group(2)  # 后声明覆盖先声明
    print("内嵌资源键:", len(assets))

    have = set()
    if skip_dir:
        for root, _, files in os.walk(skip_dir):
            have.update(files)
        print("跳过已有:", len(have & set(assets)))

    os.makedirs(outdir, exist_ok=True)
    n = 0
    for k, uri in sorted(assets.items()):
        if k in have:
            continue
        raw = base64.b64decode(uri.split(",", 1)[1])
        tmp = os.path.join(outdir, k + ".tmp")
        with open(tmp, "wb") as f:
            f.write(raw)
        os.replace(tmp, os.path.join(outdir, k))
        n += 1
    print("写盘:", n, "->", outdir)


if __name__ == "__main__":
    main()
