"""Plan or CAS-apply city source packets; default is a read-only dry run.

No builder, scanner, device, network, or rendering code is imported.  The root
gallery owner must explicitly --apply with every reported CAS hash.  Scope and
conflicting/stronger existing evidence are retained, never resolved by recency.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import tempfile
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(r"C:\ADHD_agent\KB\竞品节日限定知识库")
ART = ROOT / "美术资产"
PACK = ART / "主城皮肤_批次_20261119"
CACHE = Path(r"D:\gamelab_cache\skin_catalog_8games_20261117")
DEFAULT_PACKET = ART / "主城皮肤_候选合同_20261119.json"
DEFAULT_OVERLAY = CACHE / "native_appearance_overlays.json"
DEFAULT_AUDIT = ART / "核心三类_has_dynamic_缓存扫描_20261119.json"
DEFAULT_INDEX = ART / "八款游戏皮肤索引.json"
DEFAULT_REPORT = ART / "主城皮肤_附件预演_20261119.json"
MISSING = "未取到"


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(value):
    return digest(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def file_sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def string_ids(value, key=""):
    if isinstance(value, dict):
        return {k: string_ids(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [string_ids(v, key) for v in value]
    if isinstance(value, int) and not isinstance(value, bool) and ("path_id" in key.lower() or abs(value) > 2**53 - 1):
        return str(value)
    return value


def union(existing, additions):
    result = copy.deepcopy(existing or [])
    seen = {fingerprint(x) for x in result}
    for value in additions:
        tag = fingerprint(value)
        if tag not in seen:
            result.append(copy.deepcopy(value))
            seen.add(tag)
    return result


def verdict(value):
    return "是" if value is True or value == "是" else "否" if value is False or value == "否" else "未确定"


def review_of(candidate):
    result = {k: copy.deepcopy(candidate[k]) for k in [
        "key", "version", "resource_keys", "has_dynamic", "scope", "positive_evidence", "negative_evidence", "source_refs", "gap", "origin"
    ]}
    if "world_presentation_verified" in candidate:
        result["world_presentation_verified"] = candidate["world_presentation_verified"]
    result["review_id"] = fingerprint(result)
    return result


def display_negative(evidence, scope, registry):
    """Add UI-friendly fields from existing proof, preserving the full proof."""
    result = copy.deepcopy(evidence)
    for item in result:
        if item.get("kind") != "original_single_world_sprite_negative_chain":
            continue
        source_path = (item.get("source_review") or {}).get("shared_prefab")
        source = registry.get(source_path, {})
        brief = {
            "component": "WorldMapBaseSprite / Sprites-Default",
            "path": source_path or MISSING,
            "reason": "；".join(item.get("claims", [])[:3]) or MISSING,
            "scope": scope,
            "source": {k: source.get(k, MISSING) for k in ["path", "sha256", "bytes"]},
        }
        item.update(brief)
        item["display"] = copy.deepcopy(brief)
    return result


def merge_audit_row(existing, candidate, packet_source):
    """Pure function: append scope reviews; only promote genuinely empty unknowns."""
    row = copy.deepcopy(existing)
    review = review_of(candidate)
    row["city_source_packet_reviews"] = union(row.get("city_source_packet_reviews", []), [review])
    prior = verdict(row.get("has_dynamic"))
    incoming = candidate["has_dynamic"]
    old_scope = (row.get("dynamic_audit") or {}).get("scope") or row.get("dynamic_scope") or MISSING
    identity_ok = row.get("version") == candidate["version"] and row.get("resource_keys", {}) == candidate["resource_keys"]
    conflict = None
    existing_unresolved_proof = prior == "未确定" and bool(row.get("dynamic_evidence"))
    if not identity_ok:
        conflict = {"kind": "version_or_resource_identity_mismatch", "key": candidate["key"], "existing_version": row.get("version"), "incoming_version": candidate["version"], "primary_preserved": True}
    elif prior in ("是", "否") and prior != incoming:
        conflict = {"kind": "opposite_verdict_requires_scope_review", "key": candidate["key"], "existing_has_dynamic": prior, "incoming_has_dynamic": incoming, "existing_scope": old_scope, "incoming_scope": candidate["scope"], "same_scope": old_scope == candidate["scope"], "primary_preserved": True}
    elif existing_unresolved_proof:
        conflict = {"kind": "unknown_has_existing_evidence_preserved", "key": candidate["key"], "primary_preserved": True}
    if conflict:
        conflict["incoming_review_id"] = review["review_id"]
        row["city_source_packet_conflicts"] = union(row.get("city_source_packet_conflicts", []), [conflict])
        return row, "primary_preserved_conflict", conflict
    # Same verdict: preserve the original primary source/scope/component fields.
    # The new source-scoped review remains available alongside it.
    if prior in ("是", "否"):
        return row, "primary_resolved_preserved", None
    row["has_dynamic"] = incoming
    row["positive_evidence"] = union(row.get("positive_evidence", []), candidate["positive_evidence"])
    row["negative_evidence"] = union(row.get("negative_evidence", []), candidate["negative_evidence"])
    row["dynamic_evidence"] = copy.deepcopy(candidate["positive_evidence"]) if incoming == "是" else []
    dynamic = copy.deepcopy(row.get("dynamic_audit") or {})
    # Keep all prior diagnostics, including old missing-dependency fields.
    row["city_source_packet_prior_unknown_audit"] = copy.deepcopy(dynamic)
    dynamic.update({"status": "source_scoped_positive_evidence" if incoming == "是" else "source_scoped_static_negative_chain",
                    "scope": candidate["scope"], "source": packet_source,
                    "positive_evidence": copy.deepcopy(candidate["positive_evidence"]),
                    "negative_evidence": copy.deepcopy(candidate["negative_evidence"]),
                    "source_refs": copy.deepcopy(candidate["source_refs"]),
                    "scope_review_id": review["review_id"]})
    row["dynamic_audit"] = dynamic
    row["gap"] = candidate["gap"]
    return row, "unknown_promoted", None


def build_plan(packet_path=DEFAULT_PACKET, overlay_path=DEFAULT_OVERLAY, audit_path=DEFAULT_AUDIT,
               index_path=DEFAULT_INDEX, include_latest=False):
    paths = {"packet": Path(packet_path), "overlay": Path(overlay_path), "audit": Path(audit_path), "index": Path(index_path)}
    raw_inputs = {k: p.read_bytes() for k, p in paths.items()}
    snapshots = {k: {"path": str(paths[k]), "sha256": digest(raw), "bytes": len(raw)} for k, raw in raw_inputs.items()}
    packet, old_overlay, old_audit, index_data = [json.loads(raw_inputs[k].decode("utf-8-sig")) for k in ["packet", "overlay", "audit", "index"]]
    assert packet["verification"]["passed"] and packet["counts"]["static_cards_ready"] == 61
    assert len(packet["city_audits"]) == 145
    index = {x["key"]: x for x in index_data["records"]}
    assert len(index) == len(index_data["records"]), "duplicate index keys"
    audit = copy.deepcopy(old_audit)
    overlay = copy.deepcopy(old_overlay)
    audit_rows = {x["key"]: x for x in audit["records"]}
    assert len(audit_rows) == len(audit["records"]), "duplicate global audit keys"
    registry = copy.deepcopy(packet["source_registry"])
    # Registry retains the frozen source snapshot. Shared mutable index identity
    # is rechecked by key below; its fresh byte hash belongs to the CAS inputs.
    registry[str(paths["packet"])] = {**snapshots["packet"], "role": "frozen_first_city_contract"}
    checked_sources = set()
    source_errors = []
    mutable_paths = {str(paths["index"]), str(paths["audit"]), str(paths["overlay"])}

    def verify_source(ref):
        if ref in checked_sources:
            return
        checked_sources.add(ref)
        source = registry[ref]
        if source["path"] in mutable_paths:
            return
        p = Path(source["path"])
        member = source.get("member") or source.get("zip_member")
        if member:
            with zipfile.ZipFile(p) as archive:
                actual = digest(archive.read(member))
        else:
            actual = file_sha(p)
        if actual != source["sha256"]:
            source_errors.append({"source_ref": ref, "expected_sha256": source["sha256"], "actual_sha256": actual})

    def register_file(path, expected=None, role="latest_city_evidence"):
        path = str(path)
        actual = file_sha(path)
        if expected and actual != expected:
            raise ValueError(f"source hash mismatch: {path}")
        if path in registry and registry[path]["sha256"] != actual:
            raise ValueError(f"frozen source bytes changed: {path}")
        registry.setdefault(path, {"path": path, "sha256": actual, "bytes": Path(path).stat().st_size, "role": role})
        checked_sources.add(path)
        return path

    def collect_source_refs(value, refs):
        if isinstance(value, dict):
            if value.get("path") and re.fullmatch(r"[0-9a-f]{64}", str(value.get("sha256", ""))):
                refs.append(register_file(value["path"], value["sha256"]))
            # VAT evidence provides the decompiled original GLSL as paired keys.
            for name in ["original_gles", "proof"]:
                if isinstance(value.get(name), str) and value.get(name + "_sha256"):
                    refs.append(register_file(value[name], value[name + "_sha256"]))
            for child in value.values():
                collect_source_refs(child, refs)
        elif isinstance(value, list):
            for child in value:
                collect_source_refs(child, refs)

    for ref in list(registry):
        verify_source(ref)
    if source_errors:
        raise ValueError(json.dumps(source_errors, ensure_ascii=False))
    candidates = []
    for item in packet["city_audits"]:
        c = copy.deepcopy(item)
        c["resource_keys"] = copy.deepcopy(item["index_binding"]["resource_keys"])
        c["origin"] = "frozen_first_contract"
        c["source_refs"] = union(c["source_refs"], [str(paths["packet"])])
        c["negative_evidence"] = display_negative(c["negative_evidence"], c["scope"], registry)
        candidates.append(c)
    first_ledger_path = PACK / "主城判定总账.json"
    first_rows = {x["key"]: x for x in load(first_ledger_path)["records"]}
    original_semantics = {k: fingerprint({"has_dynamic": r["has_dynamic"], "dynamic_evidence": r.get("dynamic_evidence")}) for k, r in first_rows.items()}
    candidate_by_key = {c["key"]: c for c in candidates}
    latest_meta = []
    latest_added_keys = []
    if include_latest:
        ledgers = []
        for path in PACK.glob("主城判定总账_第*轮.json"):
            data = load(path)
            ledgers.append((int(data.get("round", 0)), path, data))
        for number, path, data in sorted(ledgers):
            ledger_ref = register_file(path, role="later_city_verdict_ledger")
            refs_for_round = [ledger_ref]
            # Exact producer manifest hashes are copied from each immutable round.
            for key, value in data.items():
                if re.fullmatch(r"round\d+_sources?", key):
                    for source in value if isinstance(value, list) else [value]:
                        refs_for_round.append(register_file(source["path"], source["sha256"], "later_city_producer_manifest"))
            latest_meta.append({"round": number, "path": str(path), "sha256": registry[ledger_ref]["sha256"], "counts": data["counts"]})
            for row in data["records"]:
                if row["has_dynamic"] not in ("是", "否"):
                    continue
                tag = fingerprint({"has_dynamic": row["has_dynamic"], "dynamic_evidence": row.get("dynamic_evidence")})
                current = candidate_by_key.get(row["key"])
                if current and original_semantics.get(row["key"]) == tag:
                    current["source_refs"] = union(current["source_refs"], refs_for_round)
                    continue
                refs = refs_for_round + [register_file(row["source_table"], role="original_configuration_table")]
                manifest = row.get("evidence_manifest") or row.get("dynamic_audit", {}).get("manifest")
                if manifest:
                    refs.append(register_file(manifest, role="per_game_city_producer_manifest"))
                native = row.get("source_audit_round4") or row.get("source_audit_round3") or row.get("source_audit_round2") or row.get("dynamic_audit") or {}
                collect_source_refs(native, refs)
                collect_source_refs(row.get("dynamic_evidence", []), refs)
                scope = row.get("dynamic_scope") or native.get("dynamic_scope") or native.get("scope") or row.get("dynamic_audit", {}).get("scope") or native.get("gap") or row.get("gap")
                negative = copy.deepcopy(row.get("negative_evidence") or [])
                # Round 4's snow-city producer names its static proof dictionary
                # dynamic_evidence. Read that exact producer row as a negative
                # chain; never promote its dictionary to dynamic components.
                if row["has_dynamic"] == "否" and not negative and row.get("source_audit_round4") and native.get("media_delivery"):
                    media_ref = register_file(native["media_delivery"], role="round4_static_city_producer_record")
                    media = load(media_ref)
                    assert media["key"] == row["key"] and media["has_dynamic"] == "否", row["key"]
                    proof = media.get("dynamic_evidence")
                    assert isinstance(proof, dict) and proof.get("reason"), f"missing round4 static proof: {row['key']}"
                    prefab = proof["original_prefab"]
                    materials = proof["original_material_shader"]
                    assert prefab["key"] == row["key"] and str(materials["id"]) == str(native["id"]), row["key"]
                    assert prefab["configured_root"] == native["configured_root"] == row["resource_keys"][native["field"]], row["key"]
                    assert str(prefab["root_path_id"]) == str(native["root_path_id"]), row["key"]
                    assert prefab["source"]["path"] == media["source_path"] and prefab["source"]["sha256"] == media["source_sha256"], row["key"]
                    collect_source_refs(proof, refs)
                    for material in materials["materials"]:
                        if material.get("original_gles"):
                            refs.append(register_file(material["original_gles"], material.get("original_gles_sha256"), "original_shader_program_text"))
                    scope = (f"原配置 {native['field']}={native['configured_root']}；原world根PathID {native['root_path_id']}、"
                             "完整根组件及实际绑定材质/原GLES程序的静态负证据；" + "；".join(media.get("scope_limitations", [])))
                    negative = [{"kind": "original_world_prefab_material_shader_negative_chain",
                                 "component": "原world根组件 / 绑定材质及原GLES静态审查", "path": native["configured_root"],
                                 "reason": proof["reason"], "scope": scope, "source": copy.deepcopy(prefab["source"]),
                                 "source_review": copy.deepcopy(proof), "producer_record": copy.deepcopy(registry[media_ref])}]
                assert scope, f"scope not obtained: {row['key']}"
                c = {"key": row["key"], "game": row["game"], "category": "city", "name": row["name"],
                     "version": row["version"], "resource_keys": row["resource_keys"], "has_dynamic": row["has_dynamic"],
                     "scope": scope, "positive_evidence": row.get("dynamic_evidence", []) if row["has_dynamic"] == "是" else [],
                     "negative_evidence": negative if row["has_dynamic"] == "否" else [],
                     "source_refs": list(dict.fromkeys(refs)), "gap": row.get("gap") or MISSING,
                     "origin": f"external_city_round_{number}", "world_presentation_verified": row.get("world_presentation_verified", MISSING)}
                assert c["positive_evidence"] or c["negative_evidence"], f"missing resolved evidence {row['key']}"
                candidates.append(c)
                candidate_by_key[row["key"]] = c
                original_semantics[row["key"]] = tag
                if row["key"] not in latest_added_keys:
                    latest_added_keys.append(row["key"])
    actions, conflicts = [], []
    packet_source = {**snapshots["packet"], "scope": "来源合同；原source文件SHA由city_source_packet_source_registry精确引用。"}
    for candidate in candidates:
        key = candidate["key"]
        native = index.get(key)
        assert native and native.get("kind") == "主城外观", key
        assert native["version"] == candidate["version"] and native.get("resource_keys", {}) == candidate["resource_keys"], f"current index binding changed: {key}"
        assert native["name"] == candidate["name"] and native["game"] == candidate["game"], key
        for ref in candidate["source_refs"]:
            assert ref in registry, (key, ref)
        if key not in audit_rows:
            raise ValueError(f"key absent from current audit; no implicit new record: {key}")
        after, action, conflict = merge_audit_row(audit_rows[key], candidate, packet_source)
        if conflict:
            conflicts.append(conflict)
        audit_rows[key].clear()
        audit_rows[key].update(after)
        actions.append({"key": key, "origin": candidate["origin"], "action": action})

    media_actions, media_conflicts = [], []
    for card in packet["static_cards"]:
        assert card["approved"] is True and card["ready"] is True and card["cover_eligible"] is True
        key = card["key"]
        assert card["city_id"] != "1059" and card["has_dynamic"] == "否"
        original = index[key]
        prior = overlay.get(key, {})
        current_preview = prior.get("preview_image") or {}
        conflict = None
        if verdict(audit_rows[key].get("has_dynamic")) != "否" or audit_rows[key].get("city_source_packet_conflicts"):
            conflict = {"key": key, "kind": "static_cover_blocked_by_existing_dynamic_evidence"}
        elif current_preview.get("path") and current_preview["path"] != card["image"]["path"]:
            conflict = {"key": key, "kind": "existing_overlay_cover_preserved", "existing_path": current_preview["path"], "candidate_path": card["image"]["path"]}
        dynamic_prior = prior.get("dynamic_review") or {}
        if verdict(dynamic_prior.get("has_dynamic")) == "是":
            conflict = {"key": key, "kind": "existing_overlay_positive_review_preserved"}
        if conflict:
            media_conflicts.append(conflict)
            media_actions.append({"key": key, "action": "cover_preserved_conflict"})
            continue
        out = copy.deepcopy(prior)
        source_preview = original.get("preview_image") or {}
        url = source_preview.get("source_url") or source_preview.get("image_url")
        preview = copy.deepcopy(current_preview)
        preview.update({"path": card["image"]["path"], "sha256": card["image"]["sha256"], "width": card["image"]["width"], "height": card["image"]["height"],
                        "label": "原世界Sprite静图 · 原资源", "binding_role": "original_world_sprite",
                        "binding": f"CastleSurfaceConfig.id={card['city_id']} → {card['world_sprite']['name']}；{card['world_sprite']['container']} / PathID {card['world_sprite']['path_id']}；原PNG字节SHA一致。",
                        "world_sprite": copy.deepcopy(card["world_sprite"]), "source_refs": copy.deepcopy(card["source_refs"])})
        if url:
            # Copy the observed exact original-index URL; never synthesize one.
            preview["source_url"] = url
        out["preview_image"] = preview
        out.setdefault("source_level", "原资源静图")
        still_review = copy.deepcopy(out.get("static_preview_review") or {})
        still_review.update(copy.deepcopy(card["review"]))
        still_review.update({"approved": True, "source_contract": snapshots["packet"], "source_image_sha256": card["image"]["sha256"], "scope": card["scope"]})
        out["static_preview_review"] = still_review
        dynamic = copy.deepcopy(dynamic_prior)
        dynamic.update({"has_dynamic": "否", "scope": card["scope"], "positive_evidence": [], "negative_evidence": display_negative(card["negative_evidence"], card["scope"], registry), "source_refs": copy.deepcopy(card["source_refs"]), "source_contract": snapshots["packet"]})
        dynamic.setdefault("dynamic_evidence", [])
        out["dynamic_review"] = dynamic
        out["city_world_sprite_binding"] = {"city_id": card["city_id"], "version": card["version"], "resource_keys": card["resource_keys"], "sprite": card["world_sprite"], "source_table": card["source_table"], "source_row": card["source_row"], "source_refs": card["source_refs"]}
        overlay[key] = out
        media_actions.append({"key": key, "action": "static_cover_attached"})

    # Every untouched key/field is retained. Source registry is namespaced so the
    # original scanner's sources list and diagnostics remain intact.
    audit["city_source_packet_source_registry"] = {**audit.get("city_source_packet_source_registry", {}), **registry}
    audit["city_source_packet_import"] = {"schema": "city_source_attachment.v1", "first_contract": snapshots["packet"], "latest_ledgers": latest_meta, "unknown_overwrite": False}
    for stat in audit.get("stats", []):
        rows = [r for r in audit["records"] if r["game"] == stat["game"] and r["category"] == stat["category"]]
        stat.update({"has_dynamic_yes": sum(verdict(r.get("has_dynamic")) == "是" for r in rows), "has_dynamic_no": sum(verdict(r.get("has_dynamic")) == "否" for r in rows), "unresolved": sum(verdict(r.get("has_dynamic")) == "未确定" for r in rows)})
    overlay, audit = string_ids(overlay), string_ids(audit)
    planned = {"overlay": json_bytes(overlay), "audit": json_bytes(audit)}
    city_before = dict(Counter(verdict(x.get("has_dynamic")) for x in old_audit["records"] if x["category"] == "city"))
    city_after = dict(Counter(verdict(x.get("has_dynamic")) for x in audit["records"] if x["category"] == "city"))
    required = [
        "builder: expose positive_evidence and negative_evidence separately; static dynamic_evidence must stay empty",
        "builder: pass dynamic_audit.scope, source_refs, city_source_packet_reviews/conflicts and source registry hashes through to details",
        "builder: preserve original_world_sprite preview role + exact world_sprite/PathID binding; preserve static_preview_review.approved",
        "template: render negative_evidence as static proof, never under positive dynamic components; show scope and unresolved conflicts",
        "template: LA client_references remain detail-only; this attacher adds no LA media or native-cycle claim",
        "do not rerun scan_cached_core_dynamic.py over this incremental audit; it replaces the full file",
    ]
    report = {
        "schema": "city_source_attachment_dryrun.v1", "at": datetime.now().astimezone().isoformat(), "dry_run": True,
        "cas_inputs": snapshots, "include_latest_audits": include_latest, "latest_ledgers": latest_meta,
        "candidate_unique_keys": len({x["key"] for x in candidates}), "first_contract_candidates": 145,
        "latest_additional_keys": latest_added_keys, "city_counts_before": city_before, "city_counts_planned": city_after,
        "audit_action_counts": dict(Counter(x["action"] for x in actions)), "audit_conflicts": conflicts,
        "static_cover_action_counts": dict(Counter(x["action"] for x in media_actions)), "static_cover_conflicts": media_conflicts,
        "static_cover_keys": [x["key"] for x in media_actions if x["action"] == "static_cover_attached"],
        "rejected_1059_cover_added": False, "default_1001_patched": False, "client_reference_covers_added": 0,
        "source_registry_count": len(registry), "verified_source_count": len(checked_sources), "source_errors": source_errors,
        "planned_outputs": {k: {"path": str(paths[k]), "sha256": digest(raw), "bytes": len(raw), "changed": raw != raw_inputs[k]} for k, raw in planned.items()},
        "plan_sha256": fingerprint({k: digest(raw) for k, raw in planned.items()}),
        "required_builder_template_adaptations": required,
        "cas_write_limits": "Requires quiescent root-owned targets. Each replacement is atomic; the two-file pair is not an OS transaction. A failed second CAS reports partial commit and never rolls back over a newer writer.",
    }
    command = ["python -X utf8", '"' + str(Path(__file__).resolve()) + '"', "--apply"]
    if include_latest:
        command.append("--include-latest-audits")
    for key in ["overlay", "audit", "index", "packet"]:
        command.extend(["--" + key, '"' + str(paths[key]) + '"', "--expect-" + key + "-sha256", snapshots[key]["sha256"]])
    command.extend(["--expect-plan-sha256", report["plan_sha256"]])
    report["required_review_token"] = report["plan_sha256"]
    report["root_apply_command"] = " ".join(command)
    # CAS includes later ledgers and every source file to avoid using stale bytes.
    checks = {str(p): snapshots[k]["sha256"] for k, p in paths.items()}
    for key, value in registry.items():
        if not value.get("member") and not value.get("zip_member") and value["path"] not in mutable_paths:
            checks[value["path"]] = value["sha256"]
    return overlay, audit, report, planned, checks


def check_cas(paths_to_sha):
    for path, expected in paths_to_sha.items():
        actual = file_sha(path)
        if actual != expected:
            raise ValueError(f"CAS rejected changed input: {path}; expected {expected}, got {actual}")


def apply_plan(planned, report, checks, args):
    expected = {k: getattr(args, "expect_" + k + "_sha256") for k in ["overlay", "audit", "index", "packet"]}
    for key, value in expected.items():
        if value != report["cas_inputs"][key]["sha256"]:
            raise ValueError(f"--apply requires exact --expect-{key}-sha256 from fresh dry-run")
    if args.expect_plan_sha256 != report["plan_sha256"]:
        raise ValueError("--apply requires exact --expect-plan-sha256 from fresh dry-run")
    if report["audit_conflicts"] or report["static_cover_conflicts"]:
        raise ValueError("unresolved conflicts: no files written; inspect dry-run evidence scopes")
    check_cas(checks)
    # No shared lock file or backup deletion: root owns serialization. Stage in
    # each destination directory, compare all inputs again, then replace per-file.
    staged = {}
    committed = []
    try:
        for key, raw in planned.items():
            target = Path(report["planned_outputs"][key]["path"])
            with tempfile.NamedTemporaryFile(prefix=target.name + ".city-cas-", suffix=".pending", dir=target.parent, delete=False) as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
                staged[key] = Path(stream.name)
        check_cas(checks)
        for key, path in staged.items():
            target = report["planned_outputs"][key]["path"]
            if file_sha(target) != report["cas_inputs"][key]["sha256"]:
                raise ValueError(f"CAS target changed before replacement: {target}")
            os.replace(path, target)
            committed.append(key)
        return committed
    except Exception as exc:
        raise RuntimeError(f"CAS commit failed; committed={committed}; pending={[str(x) for x in staged.values() if x.exists()]}; {exc}") from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="default: write only the small dry-run report")
    mode.add_argument("--apply", action="store_true", help="root owner only, requires fresh expected CAS/plan hashes")
    parser.add_argument("--include-latest-audits", action="store_true", help="append only already-resolved exact-key evidence from later city rounds, no media")
    parser.add_argument("--packet", type=Path, default=DEFAULT_PACKET)
    parser.add_argument("--overlay", type=Path, default=DEFAULT_OVERLAY)
    parser.add_argument("--audit", type=Path, default=DEFAULT_AUDIT)
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    for key in ["overlay", "audit", "index", "packet", "plan"]:
        parser.add_argument("--expect-" + key + "-sha256")
    args = parser.parse_args()
    _, _, report, planned, checks = build_plan(args.packet, args.overlay, args.audit, args.index, args.include_latest_audits)
    forbidden_report_targets = {args.packet.resolve(), args.overlay.resolve(), args.audit.resolve(), args.index.resolve()}
    if args.report.resolve() in forbidden_report_targets:
        raise ValueError("report must not overwrite any input/target")
    check_cas(checks)
    if args.apply:
        committed = apply_plan(planned, report, checks, args)
        report.update(dry_run=False, committed=committed, committed_output_hashes={key: file_sha(report["planned_outputs"][key]["path"]) for key in committed})
    report["shared_inputs_unchanged_after_dryrun"] = all(file_sha(v["path"]) == v["sha256"] for v in report["cas_inputs"].values()) if not args.apply else None
    args.report.write_bytes(json_bytes(report))
    print(json.dumps({"report": str(args.report), "dry_run": report["dry_run"], "candidate_unique_keys": report["candidate_unique_keys"], "city_counts_planned": report["city_counts_planned"], "static_covers": report["static_cover_action_counts"], "conflicts": len(report["audit_conflicts"]) + len(report["static_cover_conflicts"]), "plan_sha256": report["plan_sha256"], "shared_inputs_unchanged": report["shared_inputs_unchanged_after_dryrun"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
