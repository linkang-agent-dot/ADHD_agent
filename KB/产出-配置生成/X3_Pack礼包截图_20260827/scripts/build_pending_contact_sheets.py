from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
HTML = ROOT / "X3_Master_Pack礼包截图_已完成审核版_20260827.html"
SCREENSHOTS = ROOT / "screenshots"
OUT = ROOT / "review" / "pending_full"


def load_payload() -> dict:
    source = HTML.read_text(encoding="utf-8")
    marker = '<script id="data" type="application/json">'
    start = source.index(marker) + len(marker)
    end = source.index("</script>", start)
    return json.loads(source[start:end])


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    payload = load_payload()
    cards = [card for card in payload["cards"] if card["sceneStatus"] == "pending"]
    thumb_w, thumb_h, label_h = 180, 320, 44
    cols, per_page = 5, 20
    font = ImageFont.load_default()
    pages = []
    for page_index in range(math.ceil(len(cards) / per_page)):
        batch = cards[page_index * per_page : (page_index + 1) * per_page]
        rows = math.ceil(len(batch) / cols)
        sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + label_h)), "#20242b")
        draw = ImageDraw.Draw(sheet)
        for index, card in enumerate(batch):
            x = (index % cols) * thumb_w
            y = (index // cols) * (thumb_h + label_h)
            image_path = SCREENSHOTS / f"pack_{card['id']}.webp"
            with Image.open(image_path) as source:
                source = source.convert("RGB")
                source.thumbnail((thumb_w, thumb_h))
                sheet.paste(source, (x + (thumb_w - source.width) // 2, y))
            draw.text((x + 4, y + thumb_h + 4), f"{card['id']}  PT{card['packType']}", fill="white", font=font)
            safe_name = card["name"].encode("ascii", errors="replace").decode("ascii")
            draw.text((x + 4, y + thumb_h + 19), safe_name[:25], fill="#c8d2df", font=font)
            draw.text((x + 4, y + thumb_h + 32), f"tiers={card['tierCount']}", fill="#93a4b8", font=font)
        page_path = OUT / f"pending_{page_index + 1:02d}.jpg"
        sheet.save(page_path, quality=92)
        pages.append(str(page_path))
    print(json.dumps({"pending": len(cards), "pages": pages}, ensure_ascii=False))


if __name__ == "__main__":
    main()
