"""Apply the same copy corrections as the generator, retaining queried data."""
import os
from pathlib import Path

root = Path(__file__).parent.parent
changes = [
    ("(14日均值)", "(基线窗口日均值)"),
    ("万圣节按时开场", "万圣节实际开场"),
    ("集卡册、黑金至尊直购、私密皮累充等 DLC 后才开，老虎机 W3 才开；这些模块已预先挂好，没开之前为 $0。",
     "集卡册、黑金至尊直购等模块按实际成交计入；尚未开放或没有成交的模块为 $0。"),
]
for name in ("X3黑五日报_latest.html", "X3黑五日报_D3_2026-11-16.html"):
    path = root / name
    html = path.read_text(encoding="utf-8")
    for old, new in changes:
        assert html.count(old) == 1, (name, old, html.count(old))
        html = html.replace(old, new)
    temporary = path.with_suffix(".copy.tmp")
    temporary.write_text(html, encoding="utf-8", newline="")
    os.replace(temporary, path)
