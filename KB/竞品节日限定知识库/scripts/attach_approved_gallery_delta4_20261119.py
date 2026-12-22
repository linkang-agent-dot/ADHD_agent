"""Dry-run by default; attach approved LA excerpts/LW stills/LZ detail GIFs.

Writes only overlay on explicit CAS --apply; never changes audit/index/builder or
approval manifests. additional_preview_media contains paths, never base64.
"""
import argparse
import copy
import hashlib
import json
import os
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\ADHD_agent\KB\竞品节日限定知识库")
ART = ROOT / "美术资产"
STAGE = ART / "交付暂存"
LA = STAGE / "A主城_20261119"
LZ = STAGE / "LastZ_20261119"
OVERLAY = Path(r"D:\gamelab_cache\skin_catalog_8games_20261117\native_appearance_overlays.json")
INDEX = ART / "八款游戏皮肤索引.json"
AUDIT = ART / "核心三类_has_dynamic_缓存扫描_20261119.json"
REPORT = ART / "已批增量4_附件预演_20261119.json"
PROTECTED = {"last_asylum-skin-" + x for x in ["1002", "1005", "1013", "1017"]}


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def safe_ids(value, key=""):
    if isinstance(value, dict):
        return {k: safe_ids(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [safe_ids(v, key) for v in value]
    if isinstance(value, int) and not isinstance(value, bool) and ("path_id" in key.lower() or abs(value) > 2**53 - 1):
        return str(value)
    return value


def add_media(overlay, entry):
    items = copy.deepcopy(overlay.get("additional_preview_media") or [])
    found = [x for x in items if x.get("id") == entry["id"]]
    if found:
        if len(found) != 1 or found[0] != entry:
            raise ValueError(f"Existing additional media ID has different content: {entry['id']}")
        return "already_attached"
    items.append(entry)
    overlay["additional_preview_media"] = items
    return "additional_media_added"


def resource_gif(record):
    image = record.get("preview_image") or {}
    label = str(record.get("source_level", "")) + " " + str(image.get("label", ""))
    return Path(image.get("path", "")).suffix.lower() == ".gif" and any(t in label for t in ["原资源动态", "原序列帧", "原Spine", "原行军动作"])


def negative_entries(row):
    candidates = []
    for v in [row.get("negative_evidence"), (row.get("dynamic_audit") or {}).get("negative_evidence")]:
        candidates.extend(v if isinstance(v, list) else [v] if isinstance(v, dict) else [])
    for review in row.get("city_source_packet_reviews") or []:
        if review.get("has_dynamic") in [False, "否"]:
            v = review.get("negative_evidence")
            candidates.extend(v if isinstance(v, list) else [v] if isinstance(v, dict) else [])
    return [v for v in candidates if isinstance(v, dict) and any(v.get(k) for k in ["reason", "claims", "evidence"])]


def plan():
    inputs = {}

    def checked(path, expected=None):
        path = Path(path)
        key = str(path)
        if key not in inputs:
            inputs[key] = {"path": key, "sha256": sha(path), "bytes": path.stat().st_size}
        if expected and inputs[key]["sha256"] != expected:
            raise ValueError(f"SHA mismatch: {path}")
        return copy.deepcopy(inputs[key])

    def read(path, expected=None):
        checked(path, expected)
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))

    original = read(OVERLAY)
    overlay = copy.deepcopy(original)
    index = {r["key"]: r for r in read(INDEX)["records"]}
    audit = {r["key"]: r for r in read(AUDIT)["records"]}
    la_accept = read(LA / "leader验收_1948.json")
    la_manifest_path = LA / "manifest_LA封面6秒版.json"
    la_manifest = read(la_manifest_path, la_accept["manifest_sha256"])
    assert la_accept["ready_for_gallery"] and la_manifest["ready_for_gallery"]
    la_records = [r for r in la_manifest["records"] if r["game"] == "Last Asylum"]
    assert len(la_records) == 12
    lz_mapping_path = LZ / "网页接库映射_1843.json"
    lz_mapping = read(lz_mapping_path)
    lz_accept_path = LZ / "leader验收_1843.json"
    lz_accept = read(lz_accept_path)
    lz_compact_path = LZ / "地痕详情_轻量_1843" / "交付清单.json"
    lz_compact = {r["id"]: r for r in read(lz_compact_path)["records"]}
    assert lz_accept["decision"]["source_approximation_accepted"] and len(lz_mapping["records"]) == 11
    snow_path = LA / "LastWar雪地主城_原静图" / "manifest.json"
    snow = read(snow_path)
    assert snow["ready_for_gallery"] and snow["leader_approved"] and len(snow["records"]) == 2
    actions, blockers = [], []
    for r in la_records:
        key = r["key"]
        native = index[key]
        assert native["project"] == "last_asylum" and str(native["skin_id"]) == r["id"] and native["name"] == r["name"]
        assert r["ready_for_gallery"] and r["quality"]["leader_approved"]
        assert r["duration_seconds"] == 6 and r["cover_excerpt"]["speed_multiplier"] == 1
        assert not r["quality"]["full_original_cycle_approved"]
        media_source = checked(r["media"], r["media_sha256"])
        assert media_source["bytes"] <= 3 * 2**20
        excerpt = copy.deepcopy(r["cover_excerpt"])
        excerpt.update(wholecycle=False, normal_speed=True, speed_multiplier=1.0)
        entry = {"id": "la-client-excerpt-6s-" + r["id"], "path": r["media"], "sha256": r["media_sha256"], "mime": "image/gif",
                 "label": r["display_label"], "source_kind": r["source_kind"],
                 "scope": "原客户端真机录像原速6秒节选；非原资源完整周期证明。",
                 "source_evidence": {"manifest": checked(la_manifest_path), "approval": checked(LA / "leader验收_1948.json"),
                                     "capture_receipt": {"path": r["original_source"]["capture_receipt"], "sha256": r["original_source"]["receipt_sha256"]},
                                     "original_mp4": {"path": r["original_source"]["path"], "sha256": r["original_source"]["sha256"]},
                                     "archived_full_gifs": [copy.deepcopy(r[k]) for k in ["original_lossless_crop_gif", "original_fullscreen_gif"] if k in r]},
                 "cover_excerpt": excerpt, "original_duration_seconds": r.get("original_lossless_crop_gif", {}).get("duration_seconds")}
        out = copy.deepcopy(overlay.get(key, {}))
        media_action = add_media(out, entry)
        effective = {**native, **out}
        protected = key in PROTECTED or resource_gif(effective)
        cover_action = "resource_gif_protected" if protected else "approved_excerpt_cover_added"
        if protected:
            if key in PROTECTED and not resource_gif(effective):
                blockers.append({"key": key, "reason": "protected LA original resource GIF not found in current overlay/index"})
        else:
            assert r["cover_update_policy"] == "use_crop_only_if_no_resource_gif" and r["replace_existing_cover"]
            out.setdefault("delta4_prior_cover", copy.deepcopy(effective.get("preview_image")))
            picture = copy.deepcopy(out.get("preview_image") or {})
            picture.update(path=r["media"], sha256=r["media_sha256"], label="原客户端真机原速6秒节选 · 完整周期见详情",
                           width=r["dimensions"][0], height=r["dimensions"][1], frames=r["frames"],
                           binding=f"MapSkinInfo {r['id']} / {r['name']}；19:48批准原速节选，非原资源完整周期。",
                           description=r["source_kind"], binding_role="approved_client_cover_excerpt")
            out["preview_image"] = picture
            out["approved_cover_excerpt"] = {"approved": True, "authority": la_accept["authority"], "label": r["cover_badge"], "wholecycle": False,
                                              "normal_speed": True, "speed_multiplier": 1.0, "duration_seconds": 6.0, "media_sha256": r["media_sha256"],
                                              "source_kind": "original_client_video_excerpt", "source_manifest": checked(la_manifest_path), "counts_as_verified_motion": False,
                                              "complete_original_cycle_approved": False}
        overlay[key] = out
        actions.append({"key": key, "kind": "LA", "cover": cover_action, "detail": media_action, "protected": protected,
                        "preview_path": (out.get("preview_image") or {}).get("path"), "detail_path": entry["path"]})
    for mapping in lz_mapping["records"]:
        skin = mapping["id"]
        key = "lastz-skin-" + skin
        native = index[key]
        r = lz_compact[skin]
        assert native["project"] == "lastz" and str(native["skin_id"]) == skin
        assert native["resource_keys"].get("model_world") == r["model"]
        assert r["detail_gif"] == mapping["detail_gif"] and r["gif_sha256"] == mapping["gif_sha256"]
        checked(mapping["detail_gif"], mapping["gif_sha256"])
        checked(mapping["cover_gif"], mapping["cover_gif_sha256"])
        assert mapping["duration_seconds"] <= 6 and mapping["gif_bytes"] <= 3 * 2**20
        entry = {"id": "lz-trail-straight-approx-1843-" + skin, "path": mapping["detail_gif"], "sha256": mapping["gif_sha256"], "mime": "image/gif",
                 "label": mapping["label"], "source_kind": "离线基准直线地痕近似（speed0.9），非真机路径，非原Trail宿主等价",
                 "scope": r["sampling"] + "；" + r["loop_seam"],
                 "source_evidence": {"mapping": checked(lz_mapping_path), "compact_manifest": checked(lz_compact_path), "approval": checked(lz_accept_path),
                                     "render_evidence": {"path": r["render_evidence"], "sha256": r["render_evidence_sha256"]},
                                     "original_cover": {"path": mapping["cover_gif"], "sha256": mapping["cover_gif_sha256"]},
                                     "archived_full_gif": {"path": r["source_full_gif"], "sha256": r["source_full_gif_sha256"]}},
                 "cover_excerpt": {"usage": "detail_only", "normal_speed": True, "complete_original_cycle_proven": False, "native_runtime_equivalent": False,
                                   "duration_seconds": mapping["duration_seconds"], "full_spatial_trail_fade_preserved": True},
                 "original_duration_seconds": None}
        out = copy.deepcopy(overlay.get(key, {}))
        before = copy.deepcopy(out.get("preview_image"))
        media_action = add_media(out, entry)
        assert out.get("preview_image") == before
        overlay[key] = out
        actions.append({"key": key, "kind": "LZ", "cover": "existing_cover_unchanged", "detail": media_action, "protected": True, "detail_path": entry["path"]})
    for r in snow["records"]:
        key = r["key"]
        native, current = index[key], audit[key]
        proof = r["dynamic_evidence"]
        root = proof["original_prefab"]
        assert native["project"] == "last_war" and str(native["skin_id"]) == r["id"] and native["name"] == r["name"]
        assert native["resource_keys"].get(root["field"]) == root["configured_root"]
        assert current["version"] == native["version"] and current["resource_keys"] == native["resource_keys"]
        assert r["ready_for_gallery"] and r["leader_approved"] and r["has_dynamic"] == "否"
        checked(r["image"], r["image_sha256"])
        checked(r["source_path"], r["source_sha256"])
        evidence = negative_entries(current)
        if current.get("has_dynamic") not in [False, "否"] or not evidence or current.get("city_source_packet_conflicts"):
            blockers.append({"key": key, "reason": "LW static cover requires existing resolved negative audit without conflicts; refresh latest city audit first",
                             "existing_has_dynamic": current.get("has_dynamic"), "existing_negative_entries": len(evidence), "audit": checked(AUDIT)})
            actions.append({"key": key, "kind": "LW", "cover": "blocked_by_current_audit", "detail": "none"})
            continue
        with Image.open(r["image"]) as im:
            width, height = im.size
        out = copy.deepcopy(overlay.get(key, {}))
        if resource_gif({**native, **out}):
            blockers.append({"key": key, "reason": "existing resource GIF conflicts with static cover; preserved"})
            continue
        out.setdefault("delta4_prior_cover", copy.deepcopy(out.get("preview_image") or native.get("preview_image")))
        scope = "精确model_world_advanced原世界根的静态四顶点整UV预渲染贴图；不冒称原客户端实拍或原Shader完整运行光照等价。"
        negative = {"component": "原world MeshRenderer / BuildingShadow原GLES", "path": root["manifest_paths"][0], "reason": proof["reason"], "scope": scope,
                    "source": {"path": r["source_path"], "sha256": r["source_sha256"]},
                    "source_evidence": {"manifest": checked(snow_path), "selector": key + ".dynamic_evidence", "existing_audit": checked(AUDIT)}}
        picture = copy.deepcopy(out.get("preview_image") or {})
        picture.update(path=r["image"], sha256=r["image_sha256"], label="原world静态贴图 · 已验静图", width=width, height=height,
                       binding_role="original_world_static_texture", binding=f"{root['field']}={root['configured_root']}；root PathID {root['root_path_id']}；原Texture PathID {r['original_texture_path_id']}。",
                       source_evidence=negative["source_evidence"])
        out.update(preview_image=picture, source_level="原资源静图")
        out["static_preview_review"] = {**copy.deepcopy(out.get("static_preview_review") or {}), "approved": True, "authority": r["leader_authority"], "scope": scope, "source_image_sha256": r["image_sha256"], "source_evidence": negative["source_evidence"]}
        out["dynamic_review"] = {**copy.deepcopy(out.get("dynamic_review") or {}), "has_dynamic": "否", "scope": scope, "dynamic_evidence": [], "positive_evidence": [], "negative_evidence": [negative]}
        out["original_world_static_binding"] = {"version": native["version"], "resource_keys": native["resource_keys"], "configured_field": root["field"], "configured_root": root["configured_root"], "root_path_id": root["root_path_id"], "texture_path_id": r["original_texture_path_id"], "source": negative["source"]}
        overlay[key] = out
        actions.append({"key": key, "kind": "LW", "cover": "approved_static_cover_added", "detail": "none", "preview_path": r["image"]})
    overlay = safe_ids(overlay)
    output = encoded(overlay)
    planned_sha = hashlib.sha256(output).hexdigest()
    plan_sha = hashlib.sha256(encoded({"inputs": inputs, "planned_overlay_sha256": planned_sha, "actions": actions, "blockers": blockers})).hexdigest()
    report = {"schema": "approved_gallery_delta4.v1", "dry_run": True, "ready": not blockers, "inputs": inputs,
              "expected_overlay_sha256": inputs[str(OVERLAY)]["sha256"], "expected_index_sha256": inputs[str(INDEX)]["sha256"], "plan_sha256": plan_sha,
              "planned_overlay_sha256": planned_sha, "planned_overlay_bytes": len(output), "actions": actions, "blockers": blockers,
              "counts": {"LA_detail": sum(a["kind"] == "LA" for a in actions), "LA_excerpt_cover": sum(a.get("cover") == "approved_excerpt_cover_added" for a in actions),
                         "LA_protected_resource_covers": sum(a["kind"] == "LA" and a.get("protected", False) for a in actions), "LZ_detail_only": sum(a["kind"] == "LZ" for a in actions),
                         "LW_static_covers": sum(a.get("cover") == "approved_static_cover_added" for a in actions)},
              "builder_fields_needed": ["approved_cover_excerpt lets an approved client excerpt be a display cover despite old reference-only flags; never count as verified_motion/full cycle", "additional_preview_media is detail-only, lazy-loaded; no base64 or full archived GIF embed", "original_world_static_texture uses exact original_world_static_binding; negative evidence remains separate"],
              "index_or_audit_write": False}
    return output, report


def cas(inputs):
    for path, expected in inputs.items():
        if sha(path) != expected["sha256"]:
            raise ValueError("CAS input changed: " + path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    ap.add_argument("--expect-overlay-sha256")
    ap.add_argument("--expect-index-sha256")
    ap.add_argument("--expect-plan-sha256")
    ap.add_argument("--report", type=Path, default=REPORT)
    args = ap.parse_args()
    output, report = plan()
    assert args.report.resolve() not in {Path(x).resolve() for x in report["inputs"]}, "report may not overwrite an input"
    cas(report["inputs"])
    if args.apply:
        if not report["ready"]:
            raise ValueError("blocked: inspect fresh dry-run, no overlay written")
        for field in ["overlay", "index", "plan"]:
            expected = report["plan_sha256"] if field == "plan" else report["expected_" + field + "_sha256"]
            if getattr(args, "expect_" + field + "_sha256") != expected:
                raise ValueError("explicit fresh CAS hash required: " + field)
        with tempfile.NamedTemporaryFile(prefix="approved_delta4_", suffix=".pending", dir=OVERLAY.parent, delete=False) as f:
            f.write(output)
            f.flush()
            os.fsync(f.fileno())
            staged = Path(f.name)
        cas(report["inputs"])
        os.replace(staged, OVERLAY)
        report.update(dry_run=False, applied=True, written_overlay_sha256=sha(OVERLAY))
    else:
        report["all_inputs_unchanged"] = True
    args.report.write_bytes(encoded(report))
    print(json.dumps({"report": str(args.report), "dry_run": report["dry_run"], "ready": report["ready"], "counts": report["counts"], "blockers": report["blockers"], "plan_sha256": report["plan_sha256"]}, ensure_ascii=False))
    return 0 if report["ready"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
