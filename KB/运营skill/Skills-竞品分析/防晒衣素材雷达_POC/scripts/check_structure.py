import json
from pathlib import Path


root = Path(__file__).resolve().parents[1]
records = json.loads((root / "_references" / "selected_10.json").read_text(encoding="utf-8"))

assert len(records) == 10, len(records)
assert len({row["id"] for row in records}) == 10
assert len({row["url"] for row in records}) == 10
assert all(row["duration"].endswith("s") for row in records)
assert all(15 <= float(row["duration"][:-1]) <= 60 for row in records)
assert all(row.get("timeline") for row in records)
assert all(row.get("what") and row.get("why") and row.get("focus") for row in records)
assert all(row.get("video_class") and row.get("hook_family") for row in records)
assert all(len(row.get("hook_analysis", {}).get("first15", [])) == 3 for row in records)
assert all(all(beat.get("time") and beat.get("line") and beat.get("job") and beat.get("visual")
               for beat in row["hook_analysis"]["first15"]) for row in records)
assert all(all(row["hook_analysis"].get(key) for key in (
    "target_user", "core_conflict", "core_logic", "formula",
    "why_it_stops", "weakness", "reusable_template",
)) for row in records)
assert all(row.get("eligibility") == {
    "real_person": True,
    "product_talk": True,
    "pure_montage": False,
    "ai_avatar": False,
    "long_review": False,
} for row in records)
assert all((root / row["cover"]).exists() for row in records)
assert all((root / "_references" / "media_authorized" / f"{row['id']}.mp4").exists() for row in records)
assert all((root / "_references" / "video_evidence" / row["id"] / "transcript.json").exists() for row in records)

html_path = root / "07_抖音素材雷达看板_FINAL.html"
page = html_path.read_text(encoding="utf-8")
assert page.count('<article class="card"') == 10
assert page.count('class="beat"') == 30
assert "前15秒" in page and "钩子公式" in page and "核心矛盾" in page
assert "待接入" in page and "天镜消耗" in page
assert "data:image/" in page
assert "file:///" not in page

print("STRUCTURE_OK selected=10 unique=10 hook_class=10 first15_beats=30 timeline=10 transcript=10 media=10 embedded_images=yes")
