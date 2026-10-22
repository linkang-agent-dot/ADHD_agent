#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Replace the September HTML Supreme Hero Info clip with the scaled-character v2."""
from __future__ import annotations

import base64
import os
import re
from pathlib import Path

HTML = Path(r"C:\ADHD_agent\KB\产出-交互原型\X3_英雄系统\周年限定品质方案\X3_9月皮肤品质提升方案.html")
VIDEO = Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\至尊_凌霜_鎏金纪年夜宴\凌霜至尊_英雄资讯静态UI一体生成_v2_人物放大.mp4")
LABEL = "凌霜至尊英雄资讯静态UI一体生成动图"


def main() -> None:
    if not VIDEO.is_file():
        raise FileNotFoundError(VIDEO)
    page = HTML.read_text(encoding="utf-8")
    uri = "data:video/mp4;base64," + base64.b64encode(VIDEO.read_bytes()).decode("ascii")
    pattern = rf'(<video[^>]*aria-label="{re.escape(LABEL)}"[^>]*src=")data:video/mp4;base64,[^"]+("[^>]*></video>)'
    page, count = re.subn(pattern, lambda m: m.group(1) + uri + m.group(2), page, count=1)
    if count != 1:
        raise RuntimeError(f"Expected exactly one target video, got {count}")

    copy_updates = {
        "英雄静态 UI 动图": "英雄静态 UI 动图 · 人物放大版",
        "背景＋人物＋英雄资讯 UI 三参考，一次性生成": "人物放大约 25%，脸与上半身成为主视觉；UI 保持固定",
    }
    for old, new in copy_updates.items():
        count = page.count(old)
        if count != 1:
            raise RuntimeError(f"Expected one copy match, got {count}: {old}")
        page = page.replace(old, new, 1)

    tmp = HTML.with_suffix(HTML.suffix + ".tmp")
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, HTML)
    print(f"OK {HTML} ({HTML.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    main()
