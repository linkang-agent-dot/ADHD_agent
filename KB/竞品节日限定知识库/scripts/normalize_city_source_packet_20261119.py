"""Read-only source verification; write an independent city candidate contract only.

This does not update source ledgers, gallery overlays, or HTML.  The first ledger
is deliberately used: round-two evidence belongs to its later producer.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\ADHD_agent\KB\竞品节日限定知识库")
ART = ROOT / "美术资产"
PACK = ART / "主城皮肤_批次_20261119"
OUTPUT = ART / "主城皮肤_候选合同_20261119.json"
FIELDS = ART / "主城皮肤_候选合同_字段说明_20261119.md"
MISSING = "未取到"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def safe_ids(value, key=""):
    if isinstance(value, dict):
        return {k: safe_ids(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [safe_ids(v, key) for v in value]
    if isinstance(value, int) and not isinstance(value, bool):
        if "path_id" in key.lower() or abs(value) > 2**53 - 1:
            return str(value)
    return value


class Sources:
    def __init__(self):
        self.items = {}
        self.errors = []

    def file(self, path, expected=None, role="source"):
        path = str(path)
        if path not in self.items:
            p = Path(path)
            self.items[path] = {
                "path": path, "role": role, "exists": p.is_file(),
                "sha256": sha(p) if p.is_file() else MISSING,
                "bytes": p.stat().st_size if p.is_file() else MISSING,
                "expected_sha256": [], "expected_sha256_matches": True,
            }
            if not p.is_file():
                self.errors.append(f"missing source: {path}")
        item = self.items[path]
        if expected and expected not in item["expected_sha256"]:
            item["expected_sha256"].append(expected)
            if item["sha256"] != expected:
                item["expected_sha256_matches"] = False
                self.errors.append(f"source SHA mismatch: {path}")
        return path

    def member(self, record):
        apk, member = record["apk"], record["member"]
        key = apk + "!" + member
        if key not in self.items:
            with zipfile.ZipFile(apk) as archive:
                data = archive.read(member)
            digest = hashlib.sha256(data).hexdigest()
            expected = record["member_sha256"]
            matched = digest == expected and len(data) == record["member_bytes"]
            self.items[key] = {
                "path": apk, "member": member, "role": "exact_cached_APK_member",
                "sha256": digest, "bytes": len(data), "exists": True,
                "expected_sha256": [expected], "expected_sha256_matches": matched,
                "apk_whole_sha256": MISSING,
                "scope": "仅核精确成员原字节；不重解包、不下载、不声称APK版本与配置逐文件匹配。",
            }
            if not matched:
                self.errors.append(f"APK member mismatch: {key}")
        return key


def build():
    sources = Sources()
    errors = []
    index_path = ART / "八款游戏皮肤索引.json"
    ledger_path = PACK / "主城判定总账.json"
    pns_path = PACK / "P&S" / "batch_reviewed.json"
    lz_path = PACK / "LastZ" / "batch.json"
    dw_path = PACK / "DarkWar" / "batch.json"
    la_path = PACK / "LA" / "batch.json"
    for path in [index_path, ledger_path, pns_path, lz_path, dw_path, la_path]:
        sources.file(path, role="source_manifest")
    ledger, pns, lz, dw, la = [load(p) for p in [ledger_path, pns_path, lz_path, dw_path, la_path]]
    for source in ledger["sources"]:
        sources.file(source["path"], source["sha256"], "ledger_producer_manifest")
    for source in pns["sources"]:
        sources.file(source["path"], source["sha256"], "P&S_original_evidence")
    sources.file(PACK / "P&S" / "batch.json", pns["source_batch_sha256"], "P&S_unreviewed_producer")
    index_records = load(index_path)["records"]
    index = {x["key"]: x for x in index_records}
    producers = {
        "P&S": (pns, pns_path), "Last Z": (lz, lz_path),
        "Dark War": (dw, dw_path),
    }
    producer_maps = {g: {x["key"]: x for x in d[0]["records"]} for g, d in producers.items()}
    pns_map = producer_maps["P&S"]
    csv_path = pns["sources"][0]["path"]
    with Path(csv_path).open(encoding="utf-8-sig", newline="") as stream:
        table = {x["id"]: x for x in csv.DictReader(stream)}
    sprite_index_path = pns["sources"][-1]["path"]
    sprite_rows = load(sprite_index_path)
    # These are content identifiers: distinct Sprite names/PathIDs can share an
    # id.  Keep every candidate and select the exact original resource tuple.
    sprite_index = {}
    for sprite in sprite_rows:
        if sprite.get("type") == "Sprite":
            sprite_index.setdefault(str(sprite["id"]), []).append(sprite)

    def binding(record, producer=None):
        native = index.get(record["key"])
        if native is None:
            errors.append(f"index missing key: {record['key']}")
            return {"verified": False, "gap": "未取到原索引key"}
        raw_id = str(native.get("skin_id", MISSING))
        city_id = raw_id.removeprefix("city-")
        checks = {
            "key": native["key"] == record["key"],
            "city_category": native.get("kind") == "主城外观",
            "name": native.get("name") == record["name"],
            "game": native.get("game") == record["game"],
            "version": native.get("version") == record["version"],
            "source_table": native.get("source") == record.get("source_table"),
            "source_rows": native.get("source_rows") == record.get("source_rows"),
            "resource_keys": native.get("resource_keys") == record.get("resource_keys"),
        }
        if producer:
            checks["producer_city_id"] = city_id == str(producer["id"])
            checks["producer_version"] = record["version"] == producer["version"]
        if not all(checks.values()):
            errors.append(f"index binding mismatch: {record['key']} {checks}")
        return {
            "source_ref": str(index_path), "skin_id": raw_id, "city_id": city_id,
            "version": native.get("version", MISSING),
            "resource_keys": native.get("resource_keys", {}),
            "source_table": native.get("source", MISSING),
            "source_rows": native.get("source_rows", []),
            "checks": checks, "verified": all(checks.values()),
        }

    audits = []
    for row in ledger["records"]:
        verdict = row["has_dynamic"]
        if verdict not in ("是", "否"):
            continue
        game = row["game"]
        producer = producer_maps.get(game, {}).get(row["key"])
        refs = [str(ledger_path), str(index_path)]
        table_ref = sources.file(row["source_table"], role="original_configuration_table")
        refs.append(table_ref)
        if producer:
            if producer["has_dynamic"] != verdict:
                errors.append(f"producer verdict mismatch: {row['key']}")
            refs.append(str(producers[game][1]))
        native_binding = binding(row, producer)
        positive, negative = [], []
        if game == "P&S":
            if table[str(producer["id"])] != producer["configuration"]:
                errors.append(f"P&S original CSV row mismatch: {row['key']}")
            refs.extend(x["path"] for x in pns["sources"])
            scope = producer["scope"]
            if verdict == "否":
                config = producer["configuration"]
                if config["mulFrame"] != "0" or config["gradeId"] != "0" or not config["icon"]:
                    errors.append(f"invalid P&S static branch: {row['key']}")
                negative = [{
                    "kind": "original_single_world_sprite_negative_chain",
                    "claims": producer["dynamic_review"].get("evidence", []),
                    "configuration": {k: config[k] for k in ["id", "mulFrame", "gradeId", "icon", "worldLamp"]},
                    "chain": ["CastleSurfaceConfig", "WMCastleTile.ChangeBuildSprite", "WorldMapManager.SetMulSprites", "WorldMapBaseSprite", "Sprites-Default"],
                    "source_refs": [x["path"] for x in pns["sources"]],
                    "source_review": producer["dynamic_review"],
                    "shared_component_path_ids": MISSING,
                    "scope_exclusions": ["独立castleAtmosphereBaseId商品/特效", "夜间worldLamp单Sprite层", "通用迁城TweenPosition，不当待机动态"],
                }]
            else:
                positive = [{"kind": "original_world_sequence_branch", "evidence": producer.get("dynamic_evidence", MISSING), "source_refs": refs.copy()}]
            native_detail = producer["dynamic_review"]
        elif game == "Last Z":
            scope = lz["scope"]
            refs.append(sources.member(producer["source_bundle"]))
            positive = [{"kind": "exact_original_world_root_components", "root_path_id": producer["root_path_id"], "components": producer["dynamic_evidence"], "source_bundle": producer["source_bundle"], "source_refs": refs.copy()}]
            native_detail = {k: producer.get(k, MISSING) for k in ["root_path_id", "component_counts", "unresolved_references", "source_bundle"]}
        elif game == "Dark War":
            scope = dw["scope"]
            for root in producer["roots"]:
                refs.append(sources.file(root["source"]["path"], root["source"]["sha256"], "original_world_split_bundle"))
            positive = [{"kind": "exact_original_world_split_root_components", "roots": producer["roots"], "components": producer["dynamic_evidence"], "source_refs": list(dict.fromkeys(refs))}]
            native_detail = {"roots": producer["roots"]}
        elif game == "Last Asylum":
            detail = row["dynamic_audit"]
            scope = detail["scope"]
            refs.append(sources.file(detail["source_audit"], role="native_world_component_audit"))
            refs.append(sources.file(detail["source"]["path"], detail["source"]["sha256"], "original_world_bundle"))
            positive = [{"kind": "exact_original_world_root_components", "root_path_id": detail["root_path_id"], "components": row["dynamic_evidence"], "source_refs": list(dict.fromkeys(refs))}]
            native_detail = detail
        else:
            raise ValueError(f"unexpected resolved game {game}")
        if not (positive if verdict == "是" else negative):
            errors.append(f"resolved verdict has empty evidence: {row['key']}")
        audits.append({
            "key": row["key"], "game": game, "category": "city", "city_id": native_binding.get("city_id", MISSING),
            "name": row["name"], "version": row["version"], "has_dynamic": verdict,
            "has_dynamic_bool": verdict == "是", "scope": scope,
            "source_refs": list(dict.fromkeys(refs)), "index_binding": native_binding,
            "positive_evidence": positive, "negative_evidence": negative,
            "native_source_detail": native_detail,
            "gap": row.get("gap") or ("原组件已证动态；完整原周期/材质/外部依赖未在本合同验证。" if verdict == "是" else MISSING),
            "new_complete_cycle_resource_gif": False,
            "patch_policy": "only_this_resolved_key_and_scope; preserve_other_evidence",
        })

    audit_map = {x["key"]: x for x in audits}
    statics, rejected = [], []
    for record in pns["records"]:
        if record["has_dynamic"] != "否":
            continue
        native = index[record["key"]]
        sprite = record["sprite"]
        sprite_candidates = sprite_index.get(str(sprite["id"]), [])
        exact_candidates = [x for x in sprite_candidates
                            if all(x.get(k) == sprite.get(k) for k in ["name", "file", "bundle", "path_id", "container"])]
        indexed_sprite = exact_candidates[0] if len(exact_candidates) == 1 else None
        sprite_checks = {k: indexed_sprite is not None and indexed_sprite.get(k) == sprite.get(k)
                         for k in ["id", "type", "name", "file", "w", "h", "bundle", "path_id", "container", "texture"]}
        image_ref = sources.file(record["image"], record["image_sha256"], "unmodified_delivery_PNG")
        source_ref = sources.file(record["source_image"]["path"], record["source_image"]["sha256"], "original_exported_PNG")
        with Image.open(record["image"]) as image:
            size, mode, format_name = list(image.size), image.mode, image.format
            image.verify()
        with Image.open(record["source_image"]["path"]) as image:
            source_size, source_mode = list(image.size), image.mode
            image.verify()
        preview = native.get("preview_image", {})
        checks = {
            "sprite_index_exact": all(sprite_checks.values()),
            "world_resource_name": record["configuration"]["icon"] == sprite["name"] == native["resource_keys"]["model"],
            "original_preview_path": preview.get("path") == record["source_image"]["path"],
            "byte_identical_original": sources.items[image_ref]["sha256"] == sources.items[source_ref]["sha256"] == record["image_sha256"],
            "dimensions": size == source_size == [sprite["w"], sprite["h"]] == [preview.get("width"), preview.get("height")],
            "original_RGBA_PNG": format_name == "PNG" and mode == source_mode == "RGBA",
            "original_table_row": table[record["id"]] == record["configuration"],
        }
        if not all(checks.values()):
            errors.append(f"static binding mismatch: {record['key']} {checks}")
        review = record["static_preview_review"]
        sources.file(review["contact_sheet"], role="existing_alpha_composited_review_sheet")
        card = {
            "key": record["key"], "game": record["game"], "city_id": record["id"], "name": record["name"], "version": record["version"],
            "approved": review["approved"], "ready": review["approved"] and all(checks.values()),
            "cover_eligible": review["approved"] and all(checks.values()),
            "media_origin": "original_exported_world_sprite", "presentation": "static",
            "has_dynamic": "否", "scope": record["scope"],
            "image": {"path": record["image"], "sha256": sources.items[image_ref]["sha256"], "width": size[0], "height": size[1], "mode": mode,
                      "source_path": record["source_image"]["path"], "source_sha256": sources.items[source_ref]["sha256"], "byte_identical": checks["byte_identical_original"], "edited": False},
            "world_sprite": sprite, "sprite_index_field_checks": sprite_checks,
            "sprite_index_binding": {"same_content_id_candidate_count": len(sprite_candidates), "exact_resource_tuple_matches": len(exact_candidates), "strategy": "id candidate list -> name/file/bundle/PathID/container exact tuple"},
            "source_table": csv_path, "source_row": record["configuration"],
            "resource_keys": native["resource_keys"], "index_binding": audit_map[record["key"]]["index_binding"],
            "source_refs": list(dict.fromkeys(audit_map[record["key"]]["source_refs"] + [image_ref, source_ref, review["contact_sheet"]])),
            "review": review, "review_reused": True, "new_full_manual_review": False,
            "checks": checks, "negative_evidence": audit_map[record["key"]]["negative_evidence"], "positive_evidence": [],
        }
        if review["approved"]:
            statics.append(card)
        else:
            card["reference_only"] = True
            card["gap"] = review["status"]
            rejected.append(card)

    references = []
    for row in la["records"]:
        refs = [str(la_path)]
        refs.append(sources.file(row["gif"], row["gif_sha256"], "client_video_transcode_reference_GIF"))
        refs.append(sources.file(row["source_video"], row["source_video_sha256"], "existing_original_client_video"))
        refs.append(sources.file(row["source_receipt"], role="existing_capture_receipt"))
        references.append({
            "key": row["key"], "city_id": row["id"], "name": row["name"],
            "reference_only": True, "cover_eligible": False, "native_resource_cycle_complete": False,
            "media_origin": "original_client_video_transcode", "integration_policy": "本轮不新增封面；仅详情附加参考，现有MP4优先保留。",
            "source_refs": refs, "capture_version": row["capture_version"],
            "resource_index_version": index[row["key"]]["version"],
            "original_receipt": row,
        })
    controls = [{"key": pns_map["puzzles_and_survival-skin-city-1001"]["key"],
                 "has_dynamic": "未确定", "patch": False, "cover_eligible": False,
                 "gap": pns_map["puzzles_and_survival-skin-city-1001"]["gap"],
                 "source_ref": str(pns_path), "configuration": pns_map["puzzles_and_survival-skin-city-1001"]["configuration"]}]
    observed = [PACK / "P&S" / "接触表" / p for p in ["原尺寸_06.png", "1002_文明终结_原尺寸双底.png", "1059_龙腾阁_原尺寸双底.png", "1095_玉宇轩_原尺寸双底.png"]]
    for path in observed:
        sources.file(path, role="representative_existing_alpha_composite")
    counts = dict(Counter(x["has_dynamic"] for x in audits))
    assert counts == {"是": 83, "否": 62}, counts
    assert len(statics) == 61 and len(rejected) == 1 and rejected[0]["city_id"] == "1059"
    assert len(references) == 12 and len({x["original_receipt"]["native_resource_key"] for x in references}) == 11
    assert all(not x["positive_evidence"] for x in audits if x["has_dynamic"] == "否")
    assert all(not x["negative_evidence"] for x in audits if x["has_dynamic"] == "是")
    errors.extend(sources.errors)
    # Source immutability guard: only manifests/small records, not a second pass
    # over every video/APK; these are immutable source inputs, never write targets.
    immutable_manifests = [index_path, ledger_path, pns_path, lz_path, dw_path, la_path]
    unchanged = all(sha(p) == sources.items[str(p)]["sha256"] for p in immutable_manifests)
    if not unchanged:
        errors.append("source manifest changed while normalizing")
    packet = {
        "schema_version": "city_source_packet.v1", "generated_at": datetime.now().astimezone().isoformat(),
        "goal": "图库唯一写者直接复用61张已验原静图和145条已解析判定；静态负证据、动态正证据、客户端参考分开。",
        "scope": "指定首批主城判定总账83是+62否；后续第2轮及其他未知证据不在本补丁范围。",
        "status": "candidate_ready_for_owner_integration" if not errors else "blocked_source_verification",
        "writes_to_gallery": False, "source_registry": sources.items,
        "historical_baseline": {"path": ledger["source_baseline"], "sha256_at_ledger_creation": ledger["source_baseline_sha256"], "scope": "只保留首批总账记载的历史SHA，不回写或借此覆盖当前共享动态审计。"},
        "city_audits": audits, "static_cards": statics, "rejected_static_cards": rejected,
        "unresolved_controls": controls, "client_references": references,
        "unknown_patch_policy": {"first_ledger_unknown_count": 782, "included_in_city_audits": False, "overwrite_existing_unknown_evidence": False, "later_round_verdicts": "保留，不回退"},
        "counts": {"city_audits": len(audits), "dynamic_yes": counts["是"], "static_no": counts["否"], "static_cards_ready": len(statics), "rejected_static": len(rejected), "client_reference_files": len(references), "client_reference_unique_appearances": 11, "new_complete_cycle_native_gifs": 0},
        "verification": {"passed": not errors, "errors": errors, "source_manifest_unchanged": unchanged,
                         "static_original_SHA_and_dimensions_verified": 62, "approved_static_original_SHA_and_dimensions_verified": 61,
                         "index_bindings_verified": sum(x["index_binding"]["verified"] for x in audits),
                         "positive_negative_separation_verified": True, "path_ids_as_strings": True,
                         "new_source_downloads": 0, "new_images_copied_or_edited": 0,
                         "review_reuse": "全部沿用原逐张审图；本轮仅复核既有alpha接触表06及1002/1059/1095原尺寸双底典型样本，未重新出审图。",
                         "representative_composite_source_refs": [str(p) for p in observed]},
    }
    return safe_ids(packet)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true", help="rerun checks without writing the contract")
    args = parser.parse_args()
    packet = build()
    output_matches = None
    if args.verify_only:
        existing = load(OUTPUT) if OUTPUT.is_file() else None
        expected = dict(packet)
        expected.pop("generated_at", None)
        if isinstance(existing, dict):
            existing.pop("generated_at", None)
        output_matches = existing == expected
        if not output_matches:
            packet["verification"]["passed"] = False
            packet["verification"]["errors"].append("existing candidate differs from fresh verified sources")
            packet["status"] = "blocked_source_verification"
    if not args.verify_only:
        OUTPUT.write_text(json.dumps(packet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        FIELDS.write_text(
            "# 主城候选合同：字段与接管\n\n"
            "图库接库者关心：61张原静图可直接挂封面，145条判定有可追溯来源；LA整屏GIF只作附加参考。\n\n"
            f"机读入口：[{OUTPUT.name}]({OUTPUT.name})；复跑：`python -X utf8 scripts/normalize_city_source_packet_20261119.py --verify-only`。\n\n"
            "|字段|含义与使用边界|\n|---|---|\n"
            "|`static_cards`|61张已批准原世界Sprite PNG；`image`给出原路径/SHA/尺寸，`resource_keys`、`source_row`、`world_sprite`精确绑定。原图不复制、不裁切、不重绘。|\n"
            "|`city_audits`|仅首批145个已解析key：83动态、62静态。`index_binding`核ID/名称/版本/原表资源键；`scope`不得去掉。正证据入`positive_evidence`，静态依据只入`negative_evidence`。|\n"
            "|`source_refs` / `source_registry`|引用完整文件路径及实测SHA；APK用精确成员SHA，未声称整APK哈希。记录原期望SHA及匹配状态，不用文件名代替字节证据。|\n"
            "|`rejected_static_cards`|仅1059龙腾阁，原图绑定正确但原审G6未过，`approved=false`、不得主封面；静态判定仍保留。|\n"
            "|`unresolved_controls`|默认1001依CastleBase/等级选源，仍未确定、`patch=false`；空icon不等于静态。|\n"
            "|`client_references`|LA12文件/11外观，来源是已录MP4转整屏GIF；`cover_eligible=false`。本轮不新增封面，不算完整原资源周期，不新增录制。|\n"
            "|`unknown_patch_policy`|首批782未知不生成覆盖补丁；第2轮88动态等新增结果保留。此合同不是全库替换。|\n"
            "|`verification`|61批准图+1059共62图，原图和交付图SHA/尺寸/精确Sprite条目/原CSV行一致；145个原索引绑定；源台账首尾SHA一致。|\n\n"
            "P&S负证据链：CastleSurfaceConfig → WMCastleTile.ChangeBuildSprite → WorldMapManager.SetMulSprites → WorldMapBaseSprite/Sprites-Default。仅`mulFrame=0 && gradeId=0`且原icon精确命中的普通日间皮肤本体判静态；独立castleAtmosphere和夜灯层不在该静态范围。共享组件PathID未在现成台账取得，明确写未取到。\n\n"
            "动态判定只说明原world根/序列分支有正证据，包含原active_self与来源范围；不等于所有组件游戏内同时可见，不等于完整周期GIF已完成，也不证明现行线上版本。Last Z保留配置与APK未逐文件版本绑定边界，DW保留split根范围，LA保留未完整外部依赖范围。\n\n"
            "沿用原审61过/1059不过，本轮只看现成alpha接触表06及1002/1059/1095原尺寸双底典型样本，没有重造审图。最终接库与线上验证由主窗口执行；本工具不写八款索引、overlay、全局动态审计或网页。\n",
            encoding="utf-8",
        )
    print(json.dumps({"status": packet["status"], "counts": packet["counts"], "verification": packet["verification"], "output": str(OUTPUT), "output_sha256": sha(OUTPUT) if OUTPUT.exists() else MISSING, "existing_contract_matches_fresh_sources": output_matches, "wrote": not args.verify_only}, ensure_ascii=False))
    return 0 if packet["verification"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
