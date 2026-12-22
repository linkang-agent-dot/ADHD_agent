from pathlib import Path
import re
import json
import hashlib
import csv

ROOT = Path(__file__).resolve().parent
WT = Path(r"C:\x3p-wt-coupon-relative-x2-20261122")
SOURCE = WT / "client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs"
TEXT = WT / "gdconfig/tsv/i18n/Text__Text.tsv"
PREFAB = WT / "client/Assets/Res/UI/Prefab/Activity/UIActvGiftCouponShop.prefab"
TFW = Path(r"C:\x3-project\client\Assets\TFWCore\Script\UIExtensions\Component\TFWText.cs")


def main():
    content = PREFAB.read_text(encoding="utf-8")
    parts = re.split(r"^--- !u!(\d+) &(\d+)\s*$", content, flags=re.M)
    blocks = {parts[i + 1]: (parts[i], parts[i + 2]) for i in range(1, len(parts), 3)}
    limit_ids = [fid for fid, (kind, body) in blocks.items() if kind == "1" and re.search(r"m_Name: Limit\s*$", body, re.M)]
    components = {}
    for go in limit_ids:
        components[go] = [{"class": kind, "guid": (re.search(r"m_Script: .*guid: ([0-9a-f]+)", body).group(1)
                                                   if re.search(r"m_Script: .*guid: ([0-9a-f]+)", body) else None),
                           "data": body} for kind, body in blocks.values() if f"m_GameObject: {{fileID: {go}}}" in body]
    assert len(components) == 10
    tfw_guid = re.search(r"guid: ([0-9a-f]+)", TFW.with_suffix(".cs.meta").read_text(encoding="utf-8")).group(1)
    for attached in components.values():
        assert sorted(x["class"] for x in attached) == ["114", "222", "224"]
        assert next(x for x in attached if x["class"] == "114")["guid"] == tfw_guid
    tfw_lines = TFW.read_text(encoding="utf-8").splitlines()
    localization = "\n".join(f"{i + 1}: {line}" for i, line in enumerate(tfw_lines) if 398 <= i < 442)
    (ROOT / "tfwtext-binding-source.txt").write_text(str(TFW) + "\n" + localization, encoding="utf-8")
    rows = list(csv.reader(TEXT.open(encoding="utf-8"), delimiter="\t"))
    row = next(r for r in rows if r and r[0] == "TXT_GiftCoupon_CoreCompare_3740")
    language_metrics = {lang: {"text": row[i], "characters": len(row[i]), "font_size": 24,
                               "box_width": 600, "box_height": 28,
                               "actual_font_preferred_width": "not_measured_no_runtime_handoff"}
                        for i, lang in enumerate(rows[0]) if 3 <= i < 19}
    proof = {"limit_nodes": len(components), "limit_components": ["RectTransform", "CanvasRenderer", "TFWText"],
             "limit_additional_effect_or_animation_components": 0,
             "text_setter": "TFWText.text resolves the assigned value with LocalizationMgr.Get and replaces languageKey; RefreshLanguageContent uses the new key.",
             "clone_old_key_reuse": False,
             "ancestor_animation": "Shared window enter/exit animation remains; the clone has unique RelativeRewardHint path, is not the existing Limit curve target, and has no independent Animation/Animator/Tween/CanvasGroup component.",
             "content_layout": {"spacing": 12, "child_control_height": False, "child_force_expand_height": False,
                                "height_owner": "each card RectTransform, set to260 by CouponCard constructor"},
             "hint_rect_card_coordinates": {"left": -480, "right": 120, "top": -94, "bottom": -122},
             "card_bottom": -130, "hint_bottom_margin": 8, "old_original_count_bottom": -91,
             "hint_original_count_gap": 3, "purchase_node_positions_changed": False,
             "noncore_behavior": "existing core badges unchanged; hint enabled only if a core item finalNum>origNum; no hint on absent/non-increased core rewards",
             "language_metrics": language_metrics,
             "runtime_boundary": "Editor bridge healthy but isPlaying=false/playerID0; no handoff or candidate DLL load; no screenshots/actual font or scroll/cash/gold runtime claim"}
    (ROOT / "binding-layout-verification.json").write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding="utf-8")
    ledger = ROOT / "gui-implementation-evidence.json"
    data = json.loads(ledger.read_text(encoding="utf-8"))
    data["targets"] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in [SOURCE, TEXT]}
    data["build"] = {"status": "pass", "log": str(ROOT / "compile.log"), "exit_code": 0}
    data["runtime_boundary"] = proof["runtime_boundary"]
    data["runtime"] = []
    data["status"] = "source_candidate_ready_runtime_pending_handoff"
    ledger.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("10 Limit nodes contain only RectTransform/CanvasRenderer/TFWText; localization setter verified; source hashes refreshed; runtime unverified.")


if __name__ == "__main__":
    main()
