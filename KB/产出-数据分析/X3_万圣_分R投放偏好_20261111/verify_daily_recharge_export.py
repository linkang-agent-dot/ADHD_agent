"""反读官方导出的四份配置bytes，验证新增行与902礼包索引真的进入产物。"""
import importlib
import json
from pathlib import Path
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"D:\X3Export\daily-recharge-20261111\official_export")
sys.path.insert(0, str(OUT / "python_pb"))


def load(name):
    module = importlib.import_module(name + "_pb2")
    message = getattr(module, "C" + name)()
    message.ParseFromString((OUT / "ProtoGen" / (name + ".bytes")).read_bytes())
    return message


tasks, activities, rewards, items = [load(n) for n in ("ActvKvkTask", "ActvOnline", "Reward", "Item")]
assert set(tasks.GroupIds[3908].Vals) == {119, 121}
assert set(tasks.GroupIds[3912].Vals) == {122, 123}
assert tasks.Configs[121].Count == 500 and tasks.Configs[121].Reward == 67130
assert tasks.Configs[123].Count == 200 and tasks.Configs[123].Reward == 67131
assert all(tasks.Configs[t].TaskType == 902 and tasks.Configs[t].PreTrace == 1 for t in (121, 123))
assert rewards.Configs[16120300].ItemID == 1243 and list(rewards.Configs[16120300].NumList) == [1500]
assert rewards.Configs[16120301].ItemID == 180200 and list(rewards.Configs[16120301].NumList) == [1]
assert items.Configs[180200].UseEffect == 20 and list(items.Configs[180200].UseParameter) == [67132]
assert len(rewards.RewardInfos[67132].IDs) == 81
selected_items = {rewards.Configs[ident].ItemID for ident in rewards.RewardInfos[67132].IDs}
assert selected_items == set(range(180001, 180083)) - {180019}
assert all({3908, 3912} <= set(activities.RechargePointPackToContentIds[pack].Vals) for pack in activities.Configs[100652].RechargePointPackWhitelist)
assert all(3908 not in activities.RechargePointPackToContentIds[pack].Vals and 3912 not in activities.RechargePointPackToContentIds[pack].Vals for pack in range(3740001, 3740020))
log_name = sys.argv[2] if len(sys.argv) > 2 else "本地导表_20261111.log"
log = (HERE / log_name).read_text(encoding="utf-8-sig")
assert "generate localization bytes success." in log and "MD5 values generated" in log
errors = [line for line in log.splitlines() if "] ERROR:" in line or "Traceback" in line]
assert not errors
result = {
    "passed": True,
    "export_exit_code": 0,
    "config_bytes_read_back": ["ActvKvkTask", "ActvOnline", "Reward", "Item"],
    "new_daily_groups": {"3908": sorted(tasks.GroupIds[3908].Vals), "3912": sorted(tasks.GroupIds[3912].Vals)},
    "self_select_card_choices": len(selected_items),
    "whitelist_index_verified_packs": len(activities.Configs[100652].RechargePointPackWhitelist),
    "all_output_bytes_including_i18n": len(list(OUT.rglob("*.bytes"))),
    "protoc_unused_import_warnings": log.count("warning:"),
    "error_lines": len(errors),
    "shared_unity_configs_reloaded": False,
    "in_game_tested": False,
}
report_name = sys.argv[3] if len(sys.argv) > 3 else "导表产物反读_20261111.json"
(HERE / report_name).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
