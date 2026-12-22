from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
HTML = ROOT / "纪念卡版本效果回归_D7_20260831.html"


def rows(name: str) -> list[dict[str, str]]:
    with (ROOT / name).open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def close(actual: float, expected: float, tolerance: float = 0.02) -> None:
    if not math.isclose(actual, expected, abs_tol=tolerance):
        raise AssertionError(f"数值不一致: actual={actual}, expected={expected}")


checks: list[str] = []

manifest = json.loads((ROOT / "查询清单.json").read_text(encoding="utf-8"))
assert len(manifest["queries"]) == 13
assert manifest["post_window"] == ["2026-08-21", "2026-08-27"]
for item in manifest["queries"].values():
    assert (ROOT / item["output"]).exists()
checks.append("查询清单覆盖 13 项查询，结果文件齐全")

freshness = rows("数据新鲜度.csv")
assert len(freshness) == 5
assert all(row["max_partition"] == "2026-08-31" for row in freshness)
checks.append("5 张源表分区均新鲜至 2026-08-31")

daily = rows("自然日收入.csv")
pay = rows("付费三指标_D7.csv")
post_daily = [row for row in daily if "2026-08-21" <= row["natural_date"] <= "2026-08-27"]
for activity, expected in (("航海之路", 1083.93), ("尼罗整模块", 4663.59)):
    total = sum(float(row["revenue_usd"]) for row in post_daily if row["activity"] == activity)
    close(total, expected)
    cumulative = next(row for row in pay if row["activity"] == activity and "累计" in row["window"])
    close(float(cumulative["revenue_usd"]), expected)
    close(float(cumulative["pay_rate_pct"]), 100 * int(cumulative["activity_payers"]) / int(cumulative["activity_participants"]))
    close(float(cumulative["paid_player_arpu_usd"]), expected / int(cumulative["all_game_payers"]))
    close(float(cumulative["arppu_usd"]), expected / int(cumulative["activity_payers"]))
checks.append("D7 自然日收入与累计收入、付费率、ARPU、ARPPU 交叉一致")

nile_core = sum(float(row["revenue_usd"]) for row in post_daily if row["activity"] == "尼罗整模块" and row["module_part"] == "原有主模块")
nile_child = sum(float(row["revenue_usd"]) for row in post_daily if row["activity"] == "尼罗整模块" and row["module_part"] == "航海纪念卡子模块")
close(nile_core, 2769.30)
close(nile_child, 1894.29)
close(nile_core + nile_child, 4663.59)
checks.append("尼罗原模块 + 纪念卡子模块 = 尼罗整模块 D7 收入")

overlap = rows("尼罗D7付费重合.csv")
close(sum(float(row["total_revenue_usd"]) for row in overlap), 4663.59)
assert sum(int(row["payers"]) for row in overlap) == 139
checks.append("尼罗买家重合分组与整模块收入、去重付费人数一致")

cards = rows("卡片生命周期_D7.csv")
assert max(int(row["lifecycle_day"][1:]) for row in cards if row["activity"] == "航海之路") == 5
assert max(int(row["lifecycle_day"][1:]) for row in cards if row["activity"] == "尼罗航海") == 7
checks.append("生命周期窗口符合航海 D5、尼罗 D7 的完整数据边界")

depth7 = rows("玩家7天总深度.csv")
assert len(depth7) == 4
for row in depth7:
    participant_players = int(row["participant_players"])
    owner_players = int(row["owner_players"])
    bucket_total = sum(
        int(row[key])
        for key in ("depth_0_players", "depth_1_players", "depth_2_3_players", "depth_4_9_players", "depth_10_plus_players")
    )
    assert participant_players >= owner_players
    assert bucket_total == participant_players
voyage_new_depth = next(row for row in depth7 if row["activity"] == "航海之路" and row["version_cohort"] == "新服有新卡")
nile_new_depth = next(row for row in depth7 if row["activity"] == "尼罗航海" and row["version_cohort"] == "新服有新卡")
close(float(voyage_new_depth["avg_copies_per_participant"]), 0.431, 0.001)
close(float(nile_new_depth["avg_copies_per_participant"]), 0.395, 0.001)
checks.append("固定7天玩家深度4组齐全，分层人数闭合且关键人均值一致")

sensitive = {"user_id", "open_udid", "udid", "ip", "device_id", "device", "attribute"}
for csv_path in ROOT.glob("*.csv"):
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        header = next(csv.reader(handle), [])
    assert not ({column.lower() for column in header} & sensitive), f"敏感字段残留: {csv_path.name}"
checks.append("交付 CSV 不含玩家 ID、设备、IP 或原始 attribute 字段")

html_text = HTML.read_text(encoding="utf-8")
assert len(html_text) > 20_000
assert "<img" not in html_text.lower()
assert "http://" not in html_text.lower() and "https://" not in html_text.lower()
assert not re.search(r"\$[A-Za-z_]", html_text)
for snippet in ("+14.4%", "-12.7%", "65.9%", "七个完整自然日", "首个实例", "固定 7 天 · 玩家累计获取总深度", "0.431"):
    assert snippet in html_text, f"报告缺少关键内容: {snippet}"
checks.append("HTML 自包含、无外链、无未替换占位符，关键结论完整")

result = {
    "status": "PASS",
    "validated_at": "2026-08-31",
    "checks": checks,
}
(ROOT / "验证结果.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
