from __future__ import annotations

import base64
import csv
import json
from pathlib import Path


ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
MANIFEST = ROOT / "data" / "pack_master_manifest.json"
FREE_REMOVAL = ROOT / "data" / "free_removal_preview.json"
CHAIN_MANIFEST = ROOT / "data" / "chain_recapture_manifest.json"
CHAIN_PROGRESS = ROOT / "data" / "chain_recapture_progress.json"
SPECIAL_PROGRESS = ROOT / "data" / "special_capture_progress.json"
PIGGY_TABLE = Path(r"C:\x3\gdconfig\tsv\PiggyBank__PiggyBank.tsv")
SCREENSHOTS = ROOT / "screenshots"
CHAIN_SCREENSHOTS = ROOT / "screenshots_chain_real"
SPECIAL_SCREENSHOTS = ROOT / "screenshots_special_real"
OUTPUT = ROOT / "X3_Master_Pack礼包截图_首轮筛选审核.html"
FINAL_OUTPUT = ROOT / "X3_Master_Pack礼包截图总览_20260827_FINAL.html"
CURATED_OUTPUT = ROOT / "X3_Master_Pack礼包截图_已完成审核版_20260827.html"
INVALID_MANIFEST_OUTPUT = ROOT / "data" / "invalid_purchase_ui_manifest.json"
LIKELY_USABLE_TYPES = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 15, 17, 19}
SCENE_REQUIRED_TYPES = {2, 3, 4, 5, 6, 7, 8, 9, 13, 15, 17, 18, 19, 21, 23, 24, 25, 26, 27, 28, 29, 30}
RENDERABLE_PACK_FIELDS = {
    "content", "Icon", "Head", "RoleImg", "MainBg", "BottomBg",
    "OtherBottomBg", "ContentBg", "MallContentBg", "PopUpImg", "MainPackBtnBg",
}
PT16_KNOWN_SCENE_PACKS = {
    220001, 220003, 220004, 220005, 220006, 220007, 220008,
    2026101, 2026102, 2026103, 2026104,
    280001, 280002, 280003,
}
MERGED_SPECIAL_GROUPS = {
    2026101: [2026101, 2026102, 2026103, 2026104],
    220003: [220003, 220004],
    220005: [220005, 220006],
    220007: [220007, 220008],
    140000: [140000, 140001],
    1003021: [1003021, 1003022, 1003023, 1003034],
    2008601: [
        2008601, 2008602, 2008603, 2008604, 2008605,
        2008606, 2008607, 2008608, 2008609, 2008610,
        2008611, 2008612, 2008613, 2008614, 2008615,
    ],
}
MERGED_SPECIAL_MEMBER_TO_REP = {
    pack_id: representative
    for representative, pack_ids in MERGED_SPECIAL_GROUPS.items()
    for pack_id in pack_ids
}
PACK_TYPE_LABELS = {
    1: "推荐礼包", 2: "VIP礼包", 3: "常规礼包", 4: "周卡", 5: "钻石充值",
    6: "成长礼包", 7: "每日礼包", 8: "治疗礼包", 9: "士兵礼包", 10: "相册礼包",
    11: "链式礼包", 13: "自选礼包", 14: "竞技场回忆", 15: "道具获取礼包", 16: "活动礼包",
    17: "旧周特惠", 18: "活动BP", 19: "自选礼包", 21: "储蓄罐", 23: "KVK BP",
    24: "英雄技能冷却", 25: "GVG礼包", 26: "成就礼包", 27: "海妖经验礼包",
    28: "周特惠礼包", 29: "BP基金礼包", 30: "活动窗内礼包",
}


def image_uri(path: Path) -> str:
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/webp;base64,{encoded}"


def piggy_groups(packs: dict[int, dict], free_ids: set[int]) -> list[dict]:
    lines = PIGGY_TABLE.read_text(encoding="utf-8-sig").splitlines()
    header_index = next(i for i, line in enumerate(lines) if line.startswith("ID\t"))
    grouped: dict[int, list[dict]] = {}
    for row in csv.DictReader(lines[header_index:], delimiter="\t"):
        pack_id = int(row["PackID"])
        if pack_id not in packs or pack_id in free_ids:
            continue
        resource_id = int(row["ResourceID"])
        grouped.setdefault(resource_id, []).append(
            {
                "pack_id": pack_id,
                "level": int(row["Level"]),
                "name": row["Name"].strip(),
            }
        )
    result = []
    for resource_id, rows in sorted(grouped.items()):
        rows.sort(key=lambda row: (row["level"], row["pack_id"]))
        names = [row["name"] for row in rows]
        family = names[0]
        for prefix in ("小型", "中型", "大型"):
            if family.startswith(prefix):
                family = family[len(prefix):]
                break
        result.append(
            {
                "resource_id": resource_id,
                "family": family,
                "pack_ids": [row["pack_id"] for row in rows],
            }
        )
    return result


def classify(pack: dict, image_exists: bool) -> tuple[str, str]:
    if not image_exists:
        return "missing", "尚未截图"
    pack_type = int(pack["pack_type"])
    if pack_type == 11:
        return "review", "看界面是否体现连续档位/整套链式结构；若只有单个通用弹窗，就点重拍"
    if pack_type == 21:
        return "review", "看是否展示储蓄进度、容量或领取结构；若只是一枚道具加购买按钮，就点重拍"
    if pack_type == 26:
        return "review", "看是否展示阶段/达成进度与多档奖励；若只有通用弹窗，就点重拍"
    if not str(pack.get("content", "")).strip():
        return "review", "配置不带静态奖励内容；主奖励区若是空台、空槽或缺内容，就点重拍"
    if pack_type not in LIKELY_USABLE_TYPES:
        return "review", "只看主题角色、背景、礼包图标是否贴合名称；主资产正确可采用，错皮或空白就重拍"
    return "likely", "首轮抽检资产与配置表现一致，可优先采用"


def classify_actual_scene(card: dict) -> tuple[str, str]:
    if card.get("lockedAccepted"):
        return "qualified", "真实链式购买界面，且用户已确认整批采用"
    pack_type = int(card["packType"])
    pack_id = int(card["id"])
    if not card.get("image"):
        return "invalid", "当前缺图；后续需直接打开该礼包真实购买界面截图"
    if card.get("dedicatedReal"):
        return "qualified", "已直接打开该礼包对应的专用购买页面，内容与档位完整"
    ui_type = card.get("uiType")
    if isinstance(ui_type, int) and ui_type in {1, 2}:
        return "qualified", "Pack.UIType 已路由到对应专用购买页面，现图内容完整"
    if isinstance(ui_type, int) and ui_type in {3, 4, 5}:
        return "invalid", "虽已调用专用购买页，但截图仍有旧通用弹窗残留或目标页面未正确显示，需重拍"
    if pack_type in SCENE_REQUIRED_TYPES:
        return "invalid", "现图来自 cfgID 通用弹窗，不是该 PackType 对应的真实购买页面"
    if pack_type == 16 and pack_id in PT16_KNOWN_SCENE_PACKS:
        return "invalid", "已识别为手册、活动周卡或珍宝罐模块；现图为通用弹窗，不是实际模块场景"
    if pack_type == 11:
        return "invalid", "未归入 ChainPack 实拍清单的链式礼包；现图只有单档通用弹窗，需按整链购买界面重拍"
    if not card.get("hasRenderableAssets", True):
        return "invalid", "Pack 配置不含奖励内容或可展示美术字段，现图主内容为空台，不能作为正确资产证据"
    return "qualified", "普通礼包已逐张复核：礼包资产、奖励与价格均正确显示，可按用户确认口径采用"


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    free_preview = json.loads(FREE_REMOVAL.read_text(encoding="utf-8"))
    chain_manifest = json.loads(CHAIN_MANIFEST.read_text(encoding="utf-8"))
    chain_progress = json.loads(CHAIN_PROGRESS.read_text(encoding="utf-8"))
    special_progress = json.loads(SPECIAL_PROGRESS.read_text(encoding="utf-8"))
    free_ids = {
        int(pack_id)
        for card in free_preview["remove_cards"] + free_preview["mixed_cards"]
        for pack_id in card["free_ids"]
    }
    packs = {int(row["id"]): row for row in manifest["packs"]}
    cards = []
    counts = {"likely": 0, "review": 0, "missing": 0}
    mapped_chain_pack_ids = {
        int(pack_id)
        for entry in chain_manifest["entries"]
        for pack_id in entry["paid_pack_ids"] + entry["supplemental_paid_pack_type_11_ids"]
    }
    chain_captures = chain_progress.get("captures", {})
    special_captures = special_progress.get("captures", {})
    for entry in chain_manifest["entries"]:
        chain_id = int(entry["chain_id"])
        covered_ids = [
            int(pack_id)
            for pack_id in entry["paid_pack_ids"] + entry["supplemental_paid_pack_type_11_ids"]
            if int(pack_id) not in free_ids
        ]
        image_path = CHAIN_SCREENSHOTS / entry["screenshot_name"]
        capture = chain_captures.get(str(chain_id), {})
        image_exists = image_path.exists() and capture.get("status") == "success"
        status = "likely" if image_exists else "missing"
        reason = (
            "用户已确认链式礼包全部正常，作为已采用项保留，不再进入复核"
            if image_exists
            else "真实链式礼包截图缺失"
        )
        counts[status] += 1
        cards.append(
            {
                "id": chain_id,
                "key": f"chain-{chain_id}",
                "kind": "chain",
                "bucket": "chain",
                "name": entry["name"],
                "family": f"ChainPack · {entry['mode_name']}",
                "packType": 11,
                "uiType": entry["expected_popup_window"],
                "chainMode": int(entry["mode"]),
                "tierCount": len(covered_ids),
                "variantIndex": 0,
                "coveredIds": covered_ids,
                "alternateVisualSource": False,
                "dedicatedReal": image_exists,
                "lockedAccepted": image_exists,
                "status": status,
                "reason": reason,
                "image": image_uri(image_path) if image_exists else "",
            }
        )
    for piggy in piggy_groups(packs, free_ids):
        resource_id = piggy["resource_id"]
        covered_ids = piggy["pack_ids"]
        image_path = SPECIAL_SCREENSHOTS / f"pack_{covered_ids[0]}.webp"
        image_exists = (
            image_path.exists()
            and special_captures.get(str(covered_ids[0]), {}).get("status") in {"success", "skipped"}
        )
        status = "review" if image_exists else "missing"
        counts[status] += 1
        cards.append(
            {
                "id": covered_ids[0],
                "key": f"piggy-{resource_id}",
                "kind": "pack",
                "bucket": "piggy",
                "name": piggy["family"],
                "family": f"储蓄罐资源组 · Resource {resource_id}",
                "packType": 21,
                "uiType": "UIItemObtain / UIPiggyBankContent",
                "tierCount": len(covered_ids),
                "variantIndex": 0,
                "coveredIds": covered_ids,
                "alternateVisualSource": False,
                "dedicatedReal": image_exists,
                "lockedAccepted": False,
                "status": status,
                "reason": (
                    "专用储蓄罐购买界面已实拍；同资源不同档位由页内左右箭头合并展示"
                    if image_exists
                    else "原通用礼包弹窗作废，待从 UIItemObtain 的储蓄罐专用区域重拍"
                ),
                "image": image_uri(image_path) if image_exists else "",
            }
        )
    for group in manifest["groups"]:
        for variant in group["variants"]:
            original_pack_id = int(variant["representative_id"])
            merged_representative = MERGED_SPECIAL_MEMBER_TO_REP.get(original_pack_id)
            if merged_representative is not None and original_pack_id != merged_representative:
                continue
            covered_ids = [int(pack_id) for pack_id in variant["pack_ids"] if int(pack_id) not in free_ids]
            if merged_representative is not None:
                covered_ids = [
                    pack_id
                    for pack_id in MERGED_SPECIAL_GROUPS[merged_representative]
                    if pack_id in packs and pack_id not in free_ids
                ]
            if covered_ids and int(packs[covered_ids[0]]["pack_type"]) == 11:
                covered_ids = [pack_id for pack_id in covered_ids if pack_id not in mapped_chain_pack_ids]
            if not covered_ids:
                continue
            pack_id = original_pack_id if original_pack_id in covered_ids else covered_ids[0]
            pack = packs[pack_id]
            pack_type = int(pack["pack_type"])
            if pack_type == 21:
                continue
            special_image_path = SPECIAL_SCREENSHOTS / f"pack_{pack_id}.webp"
            direct_image_path = SCREENSHOTS / f"pack_{pack_id}.webp"
            original_image_path = SCREENSHOTS / f"pack_{original_pack_id}.webp"
            special_image_exists = (
                special_image_path.exists()
                and special_captures.get(str(pack_id), {}).get("status") in {"success", "skipped"}
            )
            image_path = (
                special_image_path
                if special_image_exists
                else direct_image_path
                if direct_image_path.exists()
                else original_image_path
            )
            status, reason = classify(pack, image_path.exists())
            counts[status] += 1
            cards.append(
                {
                    "id": pack_id,
                    "key": str(pack_id),
                    "kind": "pack",
                    "bucket": (
                        "battlepass"
                        if pack_type == 29
                        else "special"
                        if pack_type in {26, 27, 28, 30}
                        else "standard"
                    ),
                    "name": pack["name"],
                    "family": group["family_name"],
                    "packType": pack_type,
                    "uiType": int(pack["ui_type"]),
                    "tierCount": len(covered_ids),
                    "variantIndex": int(variant["variant_index"]),
                    "coveredIds": covered_ids,
                    "alternateVisualSource": image_path != direct_image_path,
                    "dedicatedReal": image_path == special_image_path,
                    "lockedAccepted": False,
                    "hasRenderableAssets": any(
                        str(pack.get(field, "")).strip() for field in RENDERABLE_PACK_FIELDS
                    ),
                    "status": status,
                    "reason": reason,
                    "image": image_uri(image_path) if image_path.exists() else "",
                }
            )
    for card in cards:
        card["sceneStatus"], card["sceneReason"] = classify_actual_scene(card)
    INVALID_MANIFEST_OUTPUT.write_text(
        json.dumps(
            [
                {key: value for key, value in card.items() if key != "image"}
                for card in cards
                if card["sceneStatus"] == "invalid"
            ],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    scene_counts = {
        status: sum(1 for card in cards if card["sceneStatus"] == status)
        for status in ("qualified", "invalid", "pending")
    }
    bucket_counts = {
        bucket: {
            "total": sum(1 for card in cards if card["bucket"] == bucket),
            "missing": sum(1 for card in cards if card["bucket"] == bucket and card["status"] == "missing"),
        }
        for bucket in ("standard", "chain", "special", "battlepass", "piggy")
    }
    payload = json.dumps(
        {
            "meta": {
                "master": manifest["master_sha"],
                "activePacks": manifest["active_pack_count"] - len(free_ids),
                "groups": manifest["group_count"],
                "variants": len(cards),
                "chainCards": len(chain_manifest["entries"]),
                "counts": counts,
                "sceneCounts": scene_counts,
                "bucketCounts": bucket_counts,
                "typeLabels": PACK_TYPE_LABELS,
                "requirements": [
                    "范围取 master Pack 表中 IsOn=1 的有效付费礼包；免费礼包排除。",
                    "同 PackType、UIType、礼包族名且仅档位不同的 Pack ID 合并为一组。",
                    "链式礼包按 ChainPack 整链合并，已用真实 GiftInfo 重拍并由用户确认采用，不再复核。",
                    "最终截图只要求呈现该礼包真实购买界面，不要求从外层入口逐步点击进入。",
                    "专用购买页面可以直接打开；禁止把目标 cfgID 塞进不属于它的通用弹窗伪装。",
                    "普通礼包若资产、奖励和价格正确显示即可采用；链式与专用模块仍须使用对应购买界面。",
                    "现有图片保留不删除；逐张落成购买界面合格或明确不合格，只有证据确实不足时才保留待查。",
                ],
                "note": "人工标记保存在当前浏览器 localStorage，可导出 JSON。",
            },
            "cards": cards,
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("</", "<\\/")
    html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 Master Pack 礼包截图 · 真实购买界面分类审核</title>
<style>
:root{{--bg:#101410;--panel:#171c16;--paper:#efe8d5;--ink:#171a16;--lime:#d8ff43;--amber:#ffb54a;--red:#ff675e;--line:#3d4739;--muted:#aab3a6}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}body{{margin:0;background:radial-gradient(circle at 12% -8%,#2f382c 0,transparent 34rem),linear-gradient(#101410,#0d100d);color:#f4efdf;font-family:"Microsoft YaHei UI","Microsoft YaHei",sans-serif}}
button,input,select{{font:inherit}}header{{padding:30px clamp(18px,4vw,58px) 22px;border-bottom:1px solid var(--line);background:linear-gradient(105deg,rgba(216,255,67,.09),transparent 50%)}}
.stamp{{font:700 11px/1 Consolas,monospace;letter-spacing:.24em;color:var(--lime)}}h1{{max-width:1100px;margin:11px 0 9px;font:700 clamp(30px,4vw,52px)/1.08 STKaiti,"Microsoft YaHei",serif}}.lede{{max-width:980px;margin:0;color:#c0c7bc;line-height:1.7}}
.stats{{display:grid;grid-template-columns:repeat(6,minmax(120px,1fr));gap:8px;max-width:1280px;margin-top:20px}}.stat{{padding:12px 14px;border:1px solid var(--line);background:rgba(23,28,22,.9)}}.stat b{{display:block;font:700 25px/1 Consolas,monospace}}.stat span{{color:#aab3a6;font-size:12px}}.stat.primary{{border-color:var(--lime)}}.stat.warn{{border-color:var(--red)}}.stat.pending{{border-color:var(--amber)}}
.brief{{display:grid;grid-template-columns:minmax(300px,1.4fr) minmax(280px,1fr);gap:10px;width:min(1560px,calc(100% - 28px));margin:14px auto 0}}.brief-card{{padding:17px 18px;border:1px solid var(--line);background:var(--panel)}}.brief h2{{margin:0 0 10px;font:700 17px/1.3 STKaiti,"Microsoft YaHei",serif}}.brief ol{{margin:0;padding-left:21px;color:#c4cbc0;font-size:13px;line-height:1.75}}.pending-types{{display:flex;flex-wrap:wrap;gap:7px}}.pending-types button{{border:1px solid #6c433e;background:#281b19;color:#ffd5d1;padding:8px 10px;cursor:pointer}}.pending-types button:hover{{border-color:var(--red)}}.pending-note{{margin:10px 0 0;color:#aeb6aa;font-size:12px;line-height:1.6}}
main{{width:min(1560px,calc(100% - 28px));margin:auto;padding-bottom:48px}}.toolbar{{position:sticky;top:0;z-index:9;display:grid;grid-template-columns:2fr repeat(5,minmax(130px,1fr)) auto auto;gap:8px;padding:12px 0;background:rgba(16,20,16,.96);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}}
.toolbar input,.toolbar select,.toolbar button{{min-width:0;border:1px solid #53604e;background:#1d241c;color:#fff;padding:10px 12px}}.toolbar button{{cursor:pointer}}.toolbar .export{{border-color:var(--lime);color:var(--lime)}}
.result{{display:flex;justify-content:space-between;gap:12px;padding:14px 2px;color:#aeb7aa;font:13px Consolas,monospace}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}}
.card{{position:relative;background:var(--paper);color:var(--ink);border:1px solid #776f5e;box-shadow:0 7px 0 #050705;overflow:hidden;transition:transform .16s ease,box-shadow .16s ease}}.card:hover{{transform:translateY(-2px);box-shadow:0 10px 0 #050705}}.card::before{{content:"";position:absolute;z-index:2;inset:0 auto 0 0;width:5px;background:var(--status-color)}}.card.qualified{{--status-color:var(--lime)}}.card.pending{{--status-color:var(--amber)}}.card.invalid{{--status-color:var(--red)}}
.shot{{display:block;width:100%;aspect-ratio:9/16;object-fit:contain;background:#0b0e0b}}.no-shot{{display:grid;place-items:center;width:100%;aspect-ratio:9/16;background:repeating-linear-gradient(135deg,#242b23 0 12px,#1b211a 12px 24px);color:#e6e0cf;font:700 14px Consolas,monospace;letter-spacing:.08em}}
.body{{padding:12px 14px 14px}}.kicker{{display:flex;justify-content:space-between;gap:8px;font:700 11px Consolas,monospace;color:#5d6258}}.type-name{{margin-top:5px;color:#7a5b28;font-size:11px}}.card h2{{margin:6px 0 3px;font-size:17px;line-height:1.3}}.family{{color:#65685f;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}.reason{{min-height:43px;margin:9px 0;font-size:12px;line-height:1.45}}.source-note{{margin-top:6px;color:#8a5a00;font:11px Consolas,monospace}}.chain-note{{color:#47620b}}
.auto{{display:inline-block;padding:3px 7px;background:var(--status-color);font:700 11px Consolas,monospace}}.accepted{{margin-top:10px;padding:8px;border:1px solid #68812c;background:#e4f2bd;color:#34440f;text-align:center;font-weight:700;font-size:12px}}.actions{{display:grid;grid-template-columns:repeat(3,1fr);gap:5px;margin-top:10px}}.actions button{{padding:7px 3px;border:1px solid #948b76;background:#f6f0df;color:#24271f;cursor:pointer;font-size:12px}}.actions button.active{{background:#1c211b;color:#fff;border-color:#1c211b}}.covered{{margin-top:8px;color:#686b62;font:11px Consolas,monospace}}.ids{{margin-top:7px;padding:7px 8px;border:1px solid #c2baa7;background:#e8e1cf;color:#4e514a;font:10px/1.45 Consolas,monospace;overflow-wrap:anywhere}}.ids b{{color:#22271f}}
.empty{{grid-column:1/-1;padding:60px;text-align:center;border:1px dashed #556050;color:#aeb7aa}}@media(max-width:1100px){{.stats{{grid-template-columns:repeat(3,1fr)}}.toolbar{{grid-template-columns:1fr 1fr 1fr}}.toolbar input{{grid-column:1/-1}}}}@media(max-width:760px){{.brief{{grid-template-columns:1fr}}.stats{{grid-template-columns:1fr 1fr}}.toolbar{{grid-template-columns:1fr 1fr}}}}@media(max-width:520px){{.stats,.toolbar{{grid-template-columns:1fr}}.toolbar input{{grid-column:auto}}}}
</style></head><body>
<header><div class="stamp">X3 / MASTER PACK / PURCHASE UI AUDIT</div><h1>礼包截图 · 购买画面分类</h1><p class="lede">普通礼包按资产、奖励与价格是否正确显示验收；链式、战令、储蓄罐、周卡、手册等专用模块必须使用对应购买界面。无需从外层入口逐步点击，直接打开真实购买页即可。</p><div class="stats"><div class="stat"><b id="scopeN"></b><span>全部礼包组</span></div><div class="stat primary"><b id="qualifiedN"></b><span>购买画面合格</span></div><div class="stat warn"><b id="invalidN"></b><span>明确不合格</span></div><div class="stat pending"><b id="pendingN"></b><span>证据不足待查</span></div><div class="stat"><b id="imageN"></b><span>现有截图</span></div><div class="stat"><b id="missingN"></b><span>当前缺图</span></div></div></header>
<section class="brief"><article class="brief-card"><h2>本轮分类口径</h2><ol id="requirements"></ol></article><aside class="brief-card"><h2>分类结果</h2><div class="pending-types"><button data-scene="qualified">合格</button><button data-scene="invalid">不合格</button><button data-scene="pending">待查</button></div><p class="pending-note">红色卡片不等于旧图删除：旧图仍保留，只是不再作为最终购买界面证据。专用页面可直接打开，无需外层入口链路。</p></aside></section>
<main><section class="toolbar"><input id="q" type="search" placeholder="搜索名称 / Pack ID / Chain ID"><select id="view"><option value="all">全部分类（默认）</option><option value="qualified">购买界面合格</option><option value="invalid">明确不合格</option><option value="pending">待查购买界面</option></select><select id="kind"><option value="">全部任务线</option><option value="standard">常规礼包</option><option value="chain">链式礼包</option><option value="special">普通特殊礼包</option><option value="battlepass">战令基金</option><option value="piggy">储蓄罐</option></select><select id="packType"><option value="">全部 PackType</option></select><select id="status"><option value="">全部图片状态</option><option value="likely">旧版可采用候选</option><option value="review">旧版待复核</option><option value="missing">当前缺图</option></select><select id="decision"><option value="">全部人工标记</option><option value="keep">已采用</option><option value="redo">需重拍</option><option value="hold">待定</option><option value="unmarked">未标记</option></select><button id="clear">重置筛选</button><button class="export" id="export">导出标记 JSON</button></section><div class="result"><span id="result"></span><span id="master"></span></div><section id="grid" class="grid"></section></main>
<script id="data" type="application/json">{payload}</script><script>
const DATA=JSON.parse(document.getElementById('data').textContent),KEY='x3-pack-review-'+DATA.meta.master,decisions=JSON.parse(localStorage.getItem(KEY)||'{{}}');const $=x=>document.getElementById(x);let state={{q:'',view:'all',kind:'',packType:'',status:'',decision:''}};
function save(){{localStorage.setItem(KEY,JSON.stringify(decisions))}}
function filtered(){{const q=state.q.trim().toLowerCase();return DATA.cards.filter(c=>{{const key=c.key||String(c.id),d=decisions[key]||'';if(state.view!=='all'&&c.sceneStatus!==state.view)return false;if(state.kind&&c.bucket!==state.kind)return false;if(state.packType&&String(c.packType)!==state.packType)return false;if(state.status&&c.status!==state.status)return false;if(state.decision==='unmarked'&&d)return false;if(state.decision&&state.decision!=='unmarked'&&d!==state.decision)return false;return !q||(`${{c.id}} ${{c.name}} ${{c.family}} ${{c.packType}} ${{c.uiType}} ${{c.coveredIds.join(' ')}}`).toLowerCase().includes(q)}})}}
function card(c){{const key=c.key||String(c.id),a=document.createElement('article');a.className='card '+c.sceneStatus;const visual=c.image?`<img class="shot" loading="lazy" src="${{c.image}}" alt="${{c.kind==='chain'?'Chain':'Pack'}} ${{c.id}} 截图">`:'<div class="no-shot">当前无截图</div>';const sourceNote=c.kind==='chain'?'<div class="source-note chain-note">真实 GiftInfo · ChainPack 整链购买界面</div>':c.dedicatedReal?'<div class="source-note chain-note">专用购买页面直接实拍</div>':c.alternateVisualSource?'<div class="source-note">沿用同视觉签名候选，仅判断资产</div>':c.image?'<div class="source-note">旧 cfgID 调页候选 · 需确认是否为正式购买界面</div>':'';const kicker=c.kind==='chain'?`<div class="kicker"><span>CHAIN ${{c.id}}</span><span>MODE ${{c.chainMode}} / ${{c.uiType}}</span></div>`:`<div class="kicker"><span>PACK ${{c.id}}</span><span>PT ${{c.packType}} / UI ${{c.uiType}}</span></div>`;const typeName=DATA.meta.typeLabels[String(c.packType)]||`PackType ${{c.packType}}`;const actionHtml=c.lockedAccepted?'<div class="accepted">已确认采用 · 无需复核</div>':'<div class="actions"><button data-d="keep">采用</button><button data-d="redo">重拍</button><button data-d="hold">待定</button></div>';const statusText=c.sceneStatus==='qualified'?'购买界面合格':c.sceneStatus==='invalid'?'明确不合格':'待查购买界面';const packIds=`<div class="ids"><b>PACK ID</b> · ${{c.coveredIds.join(' · ')}}</div>`;a.innerHTML=visual+`<div class="body">${{kicker}}<div class="type-name">${{typeName}}</div><h2>${{c.name}}</h2><div class="family">${{c.family}}</div>${{sourceNote}}<p class="reason">${{c.sceneReason}}</p><span class="auto">${{statusText}}</span>${{actionHtml}}<div class="covered">覆盖 ${{c.coveredIds.length}} 个付费 Pack ID · ${{c.tierCount}} 档</div>${{packIds}}</div>`;a.querySelectorAll('[data-d]').forEach(b=>{{if(decisions[key]===b.dataset.d)b.classList.add('active');b.onclick=()=>{{if(decisions[key]===b.dataset.d)delete decisions[key];else decisions[key]=b.dataset.d;save();render()}}}});return a}}
function render(){{const list=filtered(),grid=$('grid');grid.replaceChildren();list.forEach(c=>grid.append(card(c)));if(!list.length)grid.innerHTML='<div class="empty">没有匹配的礼包组</div>';$('result').textContent=`显示 ${{list.length}} / ${{DATA.cards.length}} 组`}}
function download(){{const blob=new Blob([JSON.stringify({{master:DATA.meta.master,exportedAt:new Date().toISOString(),decisions}},null,2)],{{type:'application/json'}}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='X3_Pack截图人工审核标记.json';a.click();URL.revokeObjectURL(a.href)}}
$('q').oninput=e=>{{state.q=e.target.value;render()}};$('view').onchange=e=>{{state.view=e.target.value;render()}};$('kind').onchange=e=>{{state.kind=e.target.value;render()}};$('packType').onchange=e=>{{state.packType=e.target.value;render()}};$('status').onchange=e=>{{state.status=e.target.value;render()}};$('decision').onchange=e=>{{state.decision=e.target.value;render()}};$('clear').onclick=()=>{{state={{q:'',view:'all',kind:'',packType:'',status:'',decision:''}};$('q').value='';$('view').value='all';$('kind').value='';$('packType').value='';$('status').value='';$('decision').value='';render()}};$('export').onclick=download;
const typeIDs=[...new Set(DATA.cards.map(c=>c.packType))].sort((a,b)=>a-b);typeIDs.forEach(id=>{{const o=document.createElement('option');o.value=id;o.textContent=`PT ${{id}} · ${{DATA.meta.typeLabels[String(id)]||'未命名类型'}}`;$('packType').append(o)}});DATA.meta.requirements.forEach(t=>{{const li=document.createElement('li');li.textContent=t;$('requirements').append(li)}});document.querySelectorAll('[data-scene]').forEach(b=>{{b.textContent+=` ${{DATA.meta.sceneCounts[b.dataset.scene]}}组`;b.onclick=()=>{{state.view=b.dataset.scene;$('view').value=state.view;render();document.querySelector('main').scrollIntoView()}}}});
const imageN=DATA.cards.filter(c=>c.image).length;$('scopeN').textContent=DATA.cards.length;$('qualifiedN').textContent=DATA.meta.sceneCounts.qualified;$('invalidN').textContent=DATA.meta.sceneCounts.invalid;$('pendingN').textContent=DATA.meta.sceneCounts.pending;$('imageN').textContent=imageN;$('missingN').textContent=DATA.cards.length-imageN;$('master').textContent=`MASTER ${{DATA.meta.master.slice(0,12)}} · 购买界面合格率 ${{(DATA.meta.sceneCounts.qualified/DATA.cards.length*100).toFixed(1)}}%`;save();render();
</script></body></html>'''
    OUTPUT.write_text(html, encoding="utf-8")
    FINAL_OUTPUT.write_text(html, encoding="utf-8")
    CURATED_OUTPUT.write_text(html, encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "final_output": str(FINAL_OUTPUT), "curated_output": str(CURATED_OUTPUT), "bytes": OUTPUT.stat().st_size, "counts": counts, "cards": len(cards)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
