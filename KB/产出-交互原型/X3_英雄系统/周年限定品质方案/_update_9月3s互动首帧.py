#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Replace 9月 HTML interaction lock previews with exact 3.0s video frames."""
from __future__ import annotations

import base64
import os
import re
from pathlib import Path

ROOT = Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\至尊_凌霜_鎏金纪年夜宴\三层互动")
HTML = Path(r"C:\ADHD_agent\KB\产出-交互原型\X3_英雄系统\周年限定品质方案\X3_9月皮肤品质提升方案.html")

REPLACEMENTS = {
    "凌霜至尊第二层互动首帧锁定预览": ROOT / "凌霜至尊_互动二层_脱外套亲屏_v5_3s首帧.png",
    "凌霜至尊第三层近距互动首帧锁定预览": ROOT / "凌霜至尊_互动三层_先褪外衣再贴近_v3_3s首帧.png",
}


def png_uri(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(path)
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def main() -> None:
    page = HTML.read_text(encoding="utf-8")
    for label, path in REPLACEMENTS.items():
        pattern = rf'(<img[^>]*aria-label="{re.escape(label)}"[^>]*src=")data:image/[^;]+;base64,[^"]+("[^>]*>)'
        page, count = re.subn(pattern, lambda m: m.group(1) + png_uri(path) + m.group(2), page, count=1)
        if count != 1:
            raise RuntimeError(f"Expected exactly one image for {label}, got {count}")

    copy_updates = {
        "第二层首帧 · 锁定预览": "第二层 3 秒吸引力首帧 · 锁定预览",
        "首帧构图不改；正式动作调整为脱下外套、保留完整内衬衣服，最后靠近亲吻屏幕。": "精确截取 5B 正式视频 3.0 秒画面，突出脱外套后的近距吸引力；解锁后衔接同一段视频。",
        "第三层首帧 · 锁定预览": "第三层 3 秒吸引力首帧 · 锁定预览",
        "直接使用第三层视频首帧加锁，保留当前距离与构图": "精确截取 6B 正式视频 3.0 秒画面，使用本层吸引力最强的近距状态加锁",
    }
    for old, new in copy_updates.items():
        count = page.count(old)
        if count != 1:
            raise RuntimeError(f"Expected exactly one copy match, got {count}: {old}")
        page = page.replace(old, new, 1)

    tmp = HTML.with_suffix(HTML.suffix + ".tmp")
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, HTML)
    print(f"OK {HTML} ({HTML.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    main()
