from __future__ import annotations

import argparse
import importlib.util
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from PIL import Image


ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
PROJECT = Path(r"C:\x3-project\client")
CLIENT_PATH = PROJECT / "Library" / "PackageCache" / "com.tfw.unity-editor-debug-mcp@139fa9cd2e" / "Skill" / "client.py"
BASE_URL = "http://127.0.0.1:21891"
TEMP_DIR = PROJECT / "Temp" / "CodexSpecial"
OUTPUT_DIR = ROOT / "screenshots_special_real"
PROGRESS_PATH = ROOT / "data" / "special_capture_progress.json"
INVALID_MANIFEST_PATH = ROOT / "data" / "invalid_purchase_ui_manifest.json"


ACTV_WINDOW_GROUPS = [
    (18020, "与她同游", [18020, 18025, 18021, 18026, 18022, 18027, 18023, 18028, 18024, 18029]),
    (208126, "珊瑚币礼包", [208126, 208131, 208121, 208132, 208122, 208133, 208123, 208134, 208125, 208127, 208136, 208137, 208124, 208135]),
    (208140, "幸运币礼包", [208140, 208141, 208142, 208143, 208145, 208144]),
    (208150, "竞拍徽记礼包", [208150, 208151, 208152, 208154, 208153]),
    (231021, "荣耀征召礼包", [231021, 231022, 231023, 231025, 231024]),
    (2014001, "渊海秘币", [2014001, 2014002, 2014003, 2014005, 2014004]),
    (2026006, "高级夺宝币礼包", [2026006, 2026007, 2026008, 2026010, 2026009]),
]

WEEK_SPECIAL_GROUPS = [
    (2810002, "传奇信物礼包", [2810002]),
    (2810009, "传奇技能书礼包", [2810009]),
    (2810016, "英雄美酒礼包", [2810016]),
    (2810022, "英雄装备礼包", [2810022]),
    (2810025, "船只材料礼包", [2810025]),
    (2810030, "船只养成礼包", [2810030]),
    (2810037, "海妖驯养礼包", [2810037]),
    (2810042, "通用加速礼包", [2810042]),
    (2810047, "金币礼包", [2810047]),
    (2810072, "船只技能碎片礼包", [2810072]),
]

PIGGY_GROUPS = [
    (500000, "金币储蓄罐", 1001, [500000, 500001, 500002]),
    (500011, "经验储蓄罐", 1008, [500011, 500012, 500013]),
    (500021, "演练储蓄罐", 1025, [500021, 500022, 500023]),
    (500051, "金海凭证储蓄罐", 1117, [500051, 500052, 500053]),
    (501009, "回声锚储蓄罐", 1501, [501009, 501010, 501011, 502009, 502010, 502011]),
    (500031, "异国美酒储蓄罐", 7002, [500031, 500032]),
    (501000, "共鸣矿石储蓄罐", 56001, [501000, 501001, 501002, 502000, 502001, 502002]),
    (501003, "战斗残响储蓄罐", 56002, [501003, 501004, 501005, 502003, 502004, 502005]),
    (501006, "破碎回声储蓄罐", 56003, [501006, 501007, 501008, 502006, 502007, 502008]),
    (501012, "科技核心储蓄罐", 56005, [501012, 501013, 501014, 502012, 502013, 502014]),
    (501015, "纯净回声储蓄罐", 56006, [501015, 501016, 501017, 502015, 502016, 502017]),
    (500041, "冠军之路行动次数", 57003, [500041]),
]

BATTLE_PASS_GROUPS = [
    (820011, "贵宾票", [820011]),
    (820012, "至尊包厢票", [820012]),
]

MEMORY_CARD_HISTORICAL_PACKS = [210922, 210923, 210924, 210925, 210926, 210927, 210928]
HISTORICAL_CHAIN_GROUPS = [
    (rep, "回忆卡阶梯礼包", MEMORY_CARD_HISTORICAL_PACKS, 7)
    for rep in (210922, 210923, 210924, 210925, 210926, 210928)
] + [
    (208102, "活动豪礼", list(range(208101, 208112)), 0),
    (231002, "荣耀征召链式礼包", list(range(231001, 231014)), 0),
    (13029, "抽卡券链式礼包", [13029, 13030], 0),
]

# representative id, display name, AchievePack.ID, route, scroll index, covered Pack IDs
ACHIEVEMENT_GROUPS = [
    (2017001, "海鳐成就礼包", 101, "mecha", 0, [2017001, 2017002, 2017003, 2017004, 2017005, 2017006, 2017007, 2017008, 2017009, 2017010, 2017011, 2017012, 2017013, 2017014, 2017015]),
    (2008001, "提亚马特成就礼包", 102, "mecha", 0, [2008001, 2008002, 2008003, 2008004, 2008005, 2008006, 2008007, 2008008, 2008009, 2008010, 2008011, 2008012, 2008013, 2008014, 2008015]),
    (2008101, "阿斯忒里亚成就礼包", 103, "mecha", 0, [2008101, 2008102, 2008103, 2008104, 2008105, 2008106, 2008107, 2008108, 2008109, 2008110, 2008111, 2008112, 2008113, 2008114, 2008115]),
    (2801001, "深海寻宝礼包", 104, "voyage", 0, [2801001, 2801002, 2801003, 2801004]),
    (2801005, "深海珍藏礼包", 104, "voyage", 4, [2801005]),
    (2801006, "深渊至宝礼包", 104, "voyage", 5, [2801006, 2801007, 2801008, 2801009, 2801010, 2801011]),
    (2804001, "航海寻宝礼包", 105, "voyage", 0, [2804001, 2804002, 2804003, 2804004]),
    (2804005, "航海珍藏礼包", 105, "voyage", 4, [2804005]),
    (2804006, "航海秘宝礼包", 105, "voyage", 5, [2804006, 2804007, 2804008, 2804009, 2804010, 2804011]),
    (2801012, "马戏寻宝礼包", 106, "voyage", 0, [2801012, 2801013, 2801014, 2801015]),
    (2801016, "马戏珍藏礼包", 106, "voyage", 4, [2801016]),
    (2801017, "庆典至宝礼包", 106, "voyage", 5, [2801017, 2801018, 2801019, 2801020, 2801021, 2801022]),
    (2808012, "尼罗寻宝礼包", 110, "voyage", 0, [2808012, 2808013, 2808014, 2808015]),
    (2808016, "尼罗珍藏礼包", 110, "voyage", 4, [2808016]),
    (2808017, "尼罗至宝礼包", 110, "voyage", 5, [2808017, 2808018, 2808019, 2808020, 2808021, 2808022]),
]

GIFT_DESTINATION_PACK_TYPES = {3, 4, 5, 6, 7, 8, 9, 17}


def load_gift_destination_groups() -> list[tuple[int, str, list[int]]]:
    rows = json.loads(INVALID_MANIFEST_PATH.read_text(encoding="utf-8"))
    return [
        (int(row["id"]), str(row["name"]), [int(value) for value in row["coveredIds"]])
        for row in rows
        if int(row["packType"]) in GIFT_DESTINATION_PACK_TYPES
    ]


def load_item_obtain_groups() -> list[tuple[int, str, list[int]]]:
    rows = json.loads(INVALID_MANIFEST_PATH.read_text(encoding="utf-8"))
    return [
        (int(row["id"]), str(row["name"]), [int(value) for value in row["coveredIds"]])
        for row in rows
        if int(row["packType"]) == 15 and int(row["uiType"]) not in {3, 4}
    ]


def load_pack_dedicated_groups() -> list[tuple[int, str, list[int]]]:
    rows = json.loads(INVALID_MANIFEST_PATH.read_text(encoding="utf-8"))
    return [
        (int(row["id"]), str(row["name"]), [int(value) for value in row["coveredIds"]])
        for row in rows
        if int(row["uiType"]) in {3, 4}
    ]


def load_vip_groups() -> list[tuple[int, str, list[int]]]:
    rows = json.loads(INVALID_MANIFEST_PATH.read_text(encoding="utf-8"))
    return [
        (int(row["id"]), str(row["name"]), [int(value) for value in row["coveredIds"]])
        for row in rows
        if int(row["packType"]) == 2
    ]


def load_manifest_groups(pack_type: int) -> list[tuple[int, str, list[int]]]:
    rows = json.loads(INVALID_MANIFEST_PATH.read_text(encoding="utf-8"))
    return [
        (int(row["id"]), str(row["name"]), [int(value) for value in row["coveredIds"]])
        for row in rows
        if int(row["packType"]) == pack_type
    ]


def load_client() -> Any:
    spec = importlib.util.spec_from_file_location("editor_debug_client", CLIENT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load client: {CLIENT_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CLIENT = load_client()


def post(route: str, payload: dict[str, Any], timeout: float = 30.0) -> Any:
    response = CLIENT.http_post(f"{BASE_URL}/{route}", payload, timeout=timeout)
    if not response.get("ok"):
        raise RuntimeError(json.dumps(response.get("error"), ensure_ascii=False))
    return response.get("result")


def invoke(type_name: str, member: str, args: list[Any] | None = None, arg_types: list[str] | None = None) -> Any:
    payload: dict[str, Any] = {"type": type_name, "member": member, "kind": "call"}
    if args is not None:
        payload["args"] = args
    if arg_types is not None:
        payload["argTypes"] = arg_types
    return post("invoke", payload)


def hide_special_preview_windows() -> None:
    """Clear every real-entry preview window without recompiling the Unity client."""
    invoke("UI.MealOrderFixProbe", "HideSpecialPackWindows")
    for window_name in (
        "UIActvWeeklyCardSelect",
        "UIActvLogin",
        "UIActvLoginChoice",
        "UIMonopolyPigBanck",
        "UIExpdBattlePassPop",
        "UIActvGuildStrongerPack",
        "UIHeroSkillColdDown",
    ):
        invoke(
            "UI.WndMgr",
            "Hide",
            args=[window_name, True],
            arg_types=["System.String", "System.Boolean"],
        )


def evaluate(code: str) -> Any:
    return post("eval", {"code": code})


def assert_runtime_ready() -> None:
    checks = {
        "is_playing": bool(evaluate("UnityEditor.EditorApplication.isPlaying")),
        "is_compiling": bool(evaluate("UnityEditor.EditorApplication.isCompiling")),
        "player_id": int(evaluate("Logic.G.PlayerID")),
        "server_id": int(evaluate("Logic.G.ServerID")),
    }
    if not checks["is_playing"] or checks["is_compiling"] or checks["player_id"] != 29002 or checks["server_id"] != 3080:
        raise RuntimeError(f"runtime not ready: {checks}")


def wait_for_png(path: Path, previous_mtime_ns: int = -1, timeout: float = 12.0) -> None:
    deadline = time.time() + timeout
    previous_size = -1
    stable_count = 0
    while time.time() < deadline:
        if path.exists():
            stat = path.stat()
            if stat.st_mtime_ns != previous_mtime_ns and stat.st_size > 0 and stat.st_size == previous_size:
                stable_count += 1
                if stable_count >= 2:
                    return
            else:
                stable_count = 0
            previous_size = stat.st_size
        time.sleep(0.15)
    raise TimeoutError(f"screenshot did not stabilize: {path}")


def load_progress() -> dict[str, Any]:
    if PROGRESS_PATH.exists():
        return json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    return {"captures": {}}


def save_progress(progress: dict[str, Any]) -> None:
    progress["updated_at"] = datetime.now().astimezone().isoformat()
    PROGRESS_PATH.write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")


def capture_actv_window(pack_id: int, name: str, pack_ids: list[int], force: bool) -> dict[str, Any]:
    output = OUTPUT_DIR / f"pack_{pack_id}.webp"
    if output.exists() and not force:
        return {"status": "skipped", "pack_id": pack_id, "name": name, "output": str(output)}

    assert_runtime_ready()
    hide_special_preview_windows()
    route = invoke(
        "UI.MealOrderFixProbe",
        "OpenActvWindowPackPreview",
        args=[",".join(str(value) for value in pack_ids)],
        arg_types=["System.String"],
    )
    time.sleep(1.8)
    assert_runtime_ready()

    relative_png = Path("Temp") / "CodexSpecial" / f"pt30_{pack_id}.png"
    png = PROJECT / relative_png
    previous_mtime_ns = png.stat().st_mtime_ns if png.exists() else -1
    invoke(
        "UI.MealOrderFixProbe",
        "Screenshot",
        args=[relative_png.as_posix()],
        arg_types=["System.String"],
    )
    wait_for_png(png, previous_mtime_ns)
    with Image.open(png) as image:
        image.convert("RGB").save(output, "WEBP", quality=86, method=6)
    return {
        "status": "success",
        "pack_id": pack_id,
        "name": name,
        "covered_pack_ids": pack_ids,
        "route": route,
        "output": str(output),
        "bytes": output.stat().st_size,
    }


def capture_week_special(pack_id: int, name: str, force: bool) -> dict[str, Any]:
    output = OUTPUT_DIR / f"pack_{pack_id}.webp"
    if output.exists() and not force:
        return {"status": "skipped", "pack_id": pack_id, "name": name, "output": str(output)}

    assert_runtime_ready()
    hide_special_preview_windows()
    route = invoke(
        "UI.MealOrderFixProbe",
        "PrepareWeekSpecialPackPreview",
        args=[pack_id],
        arg_types=["System.Int32"],
    )
    time.sleep(1.5)
    focus = invoke(
        "UI.MealOrderFixProbe",
        "FocusWeekSpecialPack",
        args=[pack_id],
        arg_types=["System.Int32"],
    )
    if not str(focus).startswith("ok:"):
        raise RuntimeError(f"week-special focus failed: {focus}")
    time.sleep(0.8)
    assert_runtime_ready()

    relative_png = Path("Temp") / "CodexSpecial" / f"pt28_{pack_id}.png"
    png = PROJECT / relative_png
    previous_mtime_ns = png.stat().st_mtime_ns if png.exists() else -1
    invoke(
        "UI.MealOrderFixProbe",
        "Screenshot",
        args=[relative_png.as_posix()],
        arg_types=["System.String"],
    )
    wait_for_png(png, previous_mtime_ns)
    with Image.open(png) as image:
        image.convert("RGB").save(output, "WEBP", quality=86, method=6)
    return {
        "status": "success",
        "pack_id": pack_id,
        "name": name,
        "route": route,
        "focus": focus,
        "output": str(output),
        "bytes": output.stat().st_size,
    }


def capture_item_obtain(pack_id: int, name: str, pack_ids: list[int], force: bool) -> dict[str, Any]:
    output = OUTPUT_DIR / f"pack_{pack_id}.webp"
    if output.exists() and not force:
        return {"status": "skipped", "pack_id": pack_id, "name": name, "output": str(output)}

    assert_runtime_ready()
    hide_special_preview_windows()
    route = invoke(
        "UI.MealOrderFixProbe",
        "OpenItemObtainPackPreview",
        args=[",".join(str(value) for value in pack_ids)],
        arg_types=["System.String"],
    )
    if not str(route).startswith("ok:"):
        raise RuntimeError(f"item-obtain route failed: {route}")
    time.sleep(1.8)
    focus = invoke(
        "UI.MealOrderFixProbe",
        "FocusItemObtainPackPreview",
        args=[pack_id],
        arg_types=["System.Int32"],
    )
    if not str(focus).startswith("ok:"):
        raise RuntimeError(f"item-obtain focus failed: {focus}")
    time.sleep(0.8)
    assert_runtime_ready()

    relative_png = Path("Temp") / "CodexSpecial" / f"pt15_{pack_id}.png"
    png = PROJECT / relative_png
    previous_mtime_ns = png.stat().st_mtime_ns if png.exists() else -1
    invoke(
        "UI.MealOrderFixProbe",
        "Screenshot",
        args=[relative_png.as_posix()],
        arg_types=["System.String"],
    )
    wait_for_png(png, previous_mtime_ns)
    with Image.open(png) as image:
        image.convert("RGB").save(output, "WEBP", quality=86, method=6)
    return {
        "status": "success",
        "kind": "item_obtain",
        "pack_id": pack_id,
        "name": name,
        "covered_pack_ids": pack_ids,
        "route": route,
        "focus": focus,
        "output": str(output),
        "bytes": output.stat().st_size,
    }


def capture_historical_chain(
    pack_id: int,
    name: str,
    pack_ids: list[int],
    mode: int,
    force: bool,
) -> dict[str, Any]:
    output = OUTPUT_DIR / f"pack_{pack_id}.webp"
    if output.exists() and not force:
        return {"status": "skipped", "pack_id": pack_id, "name": name, "output": str(output)}

    assert_runtime_ready()
    hide_special_preview_windows()
    route = invoke(
        "UI.MealOrderFixProbe",
        "OpenHistoricalChainPackPreview",
        args=[",".join(str(value) for value in pack_ids), mode],
        arg_types=["System.String", "System.Int32"],
    )
    if not str(route).startswith("ok:"):
        raise RuntimeError(f"historical-chain route failed: {route}")
    time.sleep(3.4 if mode == 7 else 1.8)
    focus = invoke(
        "UI.MealOrderFixProbe",
        "FocusHistoricalChainPackPreview",
        args=[mode],
        arg_types=["System.Int32"],
    )
    if not str(focus).startswith("ok:"):
        raise RuntimeError(f"historical-chain focus failed: {focus}")
    time.sleep(1.0)
    assert_runtime_ready()

    relative_png = Path("Temp") / "CodexSpecial" / f"historical_chain_{pack_id}.png"
    png = PROJECT / relative_png
    previous_mtime_ns = png.stat().st_mtime_ns if png.exists() else -1
    invoke(
        "UI.MealOrderFixProbe",
        "Screenshot",
        args=[relative_png.as_posix()],
        arg_types=["System.String"],
    )
    wait_for_png(png, previous_mtime_ns)
    with Image.open(png) as image:
        image.convert("RGB").save(output, "WEBP", quality=86, method=6)
    return {
        "status": "success",
        "kind": "historical_chain",
        "pack_id": pack_id,
        "name": name,
        "covered_pack_ids": pack_ids,
        "route": route,
        "focus": focus,
        "output": str(output),
        "bytes": output.stat().st_size,
    }


def capture_direct_route(
    kind: str,
    pack_id: int,
    name: str,
    covered_pack_ids: list[int],
    member: str,
    member_arg: int | str,
    force: bool,
    scroll_index: int | None = None,
) -> dict[str, Any]:
    output = OUTPUT_DIR / f"pack_{pack_id}.webp"
    if output.exists() and not force:
        return {"status": "skipped", "pack_id": pack_id, "name": name, "output": str(output)}

    assert_runtime_ready()
    hide_special_preview_windows()
    if kind.startswith("achievement"):
        invoke("UI.MealOrderFixProbe", "ClearAchievementPreviews")
    route = invoke(
        "UI.MealOrderFixProbe",
        member,
        args=[member_arg],
        arg_types=["System.String" if isinstance(member_arg, str) else "System.Int32"],
    )
    if not str(route).startswith("ok:"):
        raise RuntimeError(f"{kind} route failed: {route}")
    time.sleep(3.4 if kind in {
        "pack_dedicated", "legacy_battle_pass", "battle_pass_score", "weekly_card",
        "login_handbook", "voyage_piggy", "kvk_battle_pass", "gvg", "skill_cd", "achievement_pack",
    } else 1.8)

    focus = None
    if kind == "vip":
        focus = invoke(
            "UI.MealOrderFixProbe",
            "FocusVipPackPreview",
            args=[pack_id],
            arg_types=["System.Int32"],
        )
        if not str(focus).startswith("ok:"):
            raise RuntimeError(f"{kind} focus failed: {focus}")
        time.sleep(0.8)
    if kind == "weekly_card":
        focus = invoke(
            "UI.MealOrderFixProbe",
            "FocusWeeklyCardPackPreview",
            args=[pack_id],
            arg_types=["System.Int32"],
        )
        if not str(focus).startswith("ok:"):
            raise RuntimeError(f"{kind} focus failed: {focus}")
        time.sleep(0.8)
    if kind == "voyage_piggy":
        focus = invoke(
            "UI.MealOrderFixProbe",
            "FocusVoyagePiggyPackPreview",
            args=[pack_id],
            arg_types=["System.Int32"],
        )
        if not str(focus).startswith("ok:"):
            raise RuntimeError(f"{kind} focus failed: {focus}")
        time.sleep(0.8)
    if kind == "legacy_service":
        focus = invoke(
            "UI.MealOrderFixProbe",
            "FocusLegacyServicePackPreview",
            args=[pack_id],
            arg_types=["System.Int32"],
        )
        if not str(focus).startswith("ok:"):
            raise RuntimeError(f"{kind} focus failed: {focus}")
        time.sleep(0.8)
    if scroll_index is not None:
        focus = invoke(
            "UI.MealOrderFixProbe",
            "ScrollVoyageAchievementPreview",
            args=[scroll_index],
            arg_types=["System.Int32"],
        )
        if not str(focus).startswith("ok:"):
            raise RuntimeError(f"{kind} focus failed: {focus}")
        time.sleep(0.8)
    assert_runtime_ready()

    relative_png = Path("Temp") / "CodexSpecial" / f"{kind}_{pack_id}.png"
    png = PROJECT / relative_png
    previous_mtime_ns = png.stat().st_mtime_ns if png.exists() else -1
    invoke(
        "UI.MealOrderFixProbe",
        "Screenshot",
        args=[relative_png.as_posix()],
        arg_types=["System.String"],
    )
    wait_for_png(png, previous_mtime_ns)
    with Image.open(png) as image:
        image.convert("RGB").save(output, "WEBP", quality=86, method=6)
    return {
        "status": "success",
        "kind": kind,
        "pack_id": pack_id,
        "name": name,
        "covered_pack_ids": covered_pack_ids,
        "route": route,
        "focus": focus,
        "output": str(output),
        "bytes": output.stat().st_size,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack-id", type=int)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--invalid-only", action="store_true")
    parser.add_argument("--continue-on-error", action="store_true")
    args = parser.parse_args()
    gift_destination_groups = load_gift_destination_groups()
    item_obtain_groups = load_item_obtain_groups()
    pack_dedicated_groups = load_pack_dedicated_groups()
    vip_groups = load_vip_groups()
    legacy_battle_pass_groups = load_manifest_groups(13)
    pack_type_16_groups = load_manifest_groups(16)
    battle_pass_score_groups = load_manifest_groups(18)
    kvk_battle_pass_groups = load_manifest_groups(23)
    skill_cd_groups = load_manifest_groups(24)
    gvg_groups = load_manifest_groups(25)
    achievement_pack_groups = load_manifest_groups(26)
    mecha_exp_groups = load_manifest_groups(27)
    weekly_card_groups = [entry for entry in pack_type_16_groups if 2026101 <= entry[0] <= 2026104]
    login_handbook_groups = [entry for entry in pack_type_16_groups if 220001 <= entry[0] <= 220008]
    voyage_piggy_groups = [entry for entry in pack_type_16_groups if 280001 <= entry[0] <= 280003]

    if args.list:
        print(json.dumps({
            "actv_window": ACTV_WINDOW_GROUPS,
            "week_special": WEEK_SPECIAL_GROUPS,
            "piggy": PIGGY_GROUPS,
            "battle_pass": BATTLE_PASS_GROUPS,
            "achievement": ACHIEVEMENT_GROUPS,
            "gift_destination": gift_destination_groups,
            "item_obtain": item_obtain_groups,
            "pack_dedicated": pack_dedicated_groups,
            "vip": vip_groups,
            "legacy_battle_pass": legacy_battle_pass_groups,
            "battle_pass_score": battle_pass_score_groups,
            "weekly_card": weekly_card_groups,
            "login_handbook": login_handbook_groups,
            "voyage_piggy": voyage_piggy_groups,
            "kvk_battle_pass": kvk_battle_pass_groups,
            "skill_cd": skill_cd_groups,
            "gvg": gvg_groups,
            "achievement_pack": achievement_pack_groups,
            "mecha_exp": mecha_exp_groups,
            "historical_chain": HISTORICAL_CHAIN_GROUPS,
        }, ensure_ascii=False, indent=2))
        return

    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    all_groups = (
        [("actv_window", *entry) for entry in ACTV_WINDOW_GROUPS]
        + [("week_special", *entry) for entry in WEEK_SPECIAL_GROUPS]
        + [("piggy", rep, name, covered, resource_id) for rep, name, resource_id, covered in PIGGY_GROUPS]
        + [("battle_pass", rep, name, covered, rep) for rep, name, covered in BATTLE_PASS_GROUPS]
        + [(f"achievement_{route}", rep, name, covered, group_id, scroll_index)
           for rep, name, group_id, route, scroll_index, covered in ACHIEVEMENT_GROUPS]
        + [("gift_destination", rep, name, covered, rep) for rep, name, covered in gift_destination_groups]
        + [("item_obtain", rep, name, covered) for rep, name, covered in item_obtain_groups]
        + [("pack_dedicated", rep, name, covered, rep) for rep, name, covered in pack_dedicated_groups]
        + [("vip", rep, name, covered, rep) for rep, name, covered in vip_groups]
        + [("legacy_battle_pass", rep, name, covered, rep) for rep, name, covered in legacy_battle_pass_groups]
        + [("battle_pass_score", rep, name, covered, rep) for rep, name, covered in battle_pass_score_groups]
        + [("weekly_card", rep, name, covered, rep) for rep, name, covered in weekly_card_groups]
        + [("login_handbook", rep, name, covered, rep) for rep, name, covered in login_handbook_groups]
        + [("voyage_piggy", rep, name, covered, rep) for rep, name, covered in voyage_piggy_groups]
        + [("kvk_battle_pass", rep, name, covered, rep) for rep, name, covered in kvk_battle_pass_groups]
        + [("skill_cd", rep, name, covered, rep) for rep, name, covered in skill_cd_groups]
        + [("gvg", rep, name, covered, ",".join(str(value) for value in covered)) for rep, name, covered in gvg_groups]
        + [("achievement_pack", rep, name, covered, rep) for rep, name, covered in achievement_pack_groups]
        + [("mecha_exp", rep, name, covered, rep) for rep, name, covered in mecha_exp_groups]
        + [("historical_chain", rep, name, covered, mode) for rep, name, covered, mode in HISTORICAL_CHAIN_GROUPS]
        + [("legacy_service", rep, name, covered, rep) for rep, name, covered in pack_type_16_groups if rep != 820099]
        + [("bp_fund_server", rep, name, covered, rep) for rep, name, covered in pack_type_16_groups if rep == 820099]
    )
    selected = [entry for entry in all_groups if args.pack_id in (None, entry[1])]
    if args.invalid_only:
        invalid_ids = {int(row["id"]) for row in json.loads(INVALID_MANIFEST_PATH.read_text(encoding="utf-8"))}
        selected = [entry for entry in selected if entry[1] in invalid_ids]
    if not selected:
        raise SystemExit(f"unknown pack id: {args.pack_id}")

    progress = load_progress()
    for entry in selected:
        kind, pack_id, name, pack_ids, *extra = entry
        try:
            if kind == "actv_window":
                result = capture_actv_window(pack_id, name, pack_ids, args.force)
            elif kind == "week_special":
                result = capture_week_special(pack_id, name, args.force)
            elif kind == "piggy":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenPiggyPreview", extra[0], args.force)
            elif kind == "battle_pass":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenBattlePassPackPreview", extra[0], args.force)
            elif kind == "achievement_mecha":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenMechaAchievementPreview", extra[0], args.force)
            elif kind == "gift_destination":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenGiftDestinationPreview", extra[0], args.force)
            elif kind == "item_obtain":
                result = capture_item_obtain(pack_id, name, pack_ids, args.force)
            elif kind == "pack_dedicated":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenPackDedicatedPreview", extra[0], args.force)
            elif kind == "vip":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenVipPackPreview", extra[0], args.force)
            elif kind == "legacy_battle_pass":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenLegacyBattlePassPackPreview", extra[0], args.force)
            elif kind == "battle_pass_score":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenBattlePassScorePackPreview", extra[0], args.force)
            elif kind == "weekly_card":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenWeeklyCardPackPreview", extra[0], args.force)
            elif kind == "login_handbook":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenLoginHandbookPackPreview", extra[0], args.force)
            elif kind == "voyage_piggy":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenVoyagePiggyPackPreview", extra[0], args.force)
            elif kind == "kvk_battle_pass":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenKvkBattlePassPackPreview", extra[0], args.force)
            elif kind == "skill_cd":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenHeroSkillCdPackPreview", extra[0], args.force)
            elif kind == "gvg":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenGvgPackPreview", extra[0], args.force)
            elif kind == "achievement_pack":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenAchievementPackPreview", extra[0], args.force)
            elif kind == "mecha_exp":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenMechaExpPackPreview", extra[0], args.force)
            elif kind == "historical_chain":
                result = capture_historical_chain(pack_id, name, pack_ids, extra[0], args.force)
            elif kind == "legacy_service":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenLegacyServicePackPreview", extra[0], args.force)
            elif kind == "bp_fund_server":
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenBpFundServerPackPreview", extra[0], args.force)
            else:
                result = capture_direct_route(kind, pack_id, name, pack_ids, "OpenVoyageAchievementPreview", extra[0], args.force, extra[1])
        except Exception as exc:
            result = {"status": "failed", "pack_id": pack_id, "name": name, "error": str(exc)}
        progress.setdefault("captures", {})[str(pack_id)] = result
        save_progress(progress)
        print(json.dumps(result, ensure_ascii=False))
        if result["status"] == "failed" and not args.continue_on_error:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
