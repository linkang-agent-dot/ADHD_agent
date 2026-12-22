from pathlib import Path
import re
import json
import hashlib

ROOT = Path(__file__).resolve().parent
WT = Path(r"C:\x3p-wt-coupon-relative-x2-20261122")
PREFAB = WT / "client/Assets/Res/UI/Prefab/Activity/UIActvGiftCouponShop.prefab"
SOURCE = WT / "client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs"
TEXT = WT / "gdconfig/tsv/i18n/Text__Text.tsv"
KEY = "TXT_GiftCoupon_CoreCompare_3740"


def main():
    raw = PREFAB.read_text(encoding="utf-8")
    pieces = re.split(r"^--- !u!(\d+) &(\d+)\s*$", raw, flags=re.M)
    blocks = {pieces[i + 1]: (pieces[i], pieces[i + 2]) for i in range(1, len(pieces), 3)}
    names, transforms = {}, {}
    for fid, (kind, body) in blocks.items():
        if kind == "1":
            match = re.search(r"m_Name: (.*)", body)
            names[fid] = match.group(1).strip() if match else "?"
        elif kind == "224":
            go = re.search(r"m_GameObject: \{fileID: (\d+)\}", body)
            parent = re.search(r"m_Father: \{fileID: (\d+)\}", body)
            if go:
                transforms[fid] = (go.group(1), parent.group(1) if parent else "0", body)

    def node_path(fid):
        go, parent, _ = transforms[fid]
        return (node_path(parent) + "/" if parent in transforms else "") + names.get(go, "?")

    nodes = []
    for fid, (go, _, body) in transforms.items():
        path = node_path(fid)
        if path.endswith("Content") or "/Card1/" in path and any(path.endswith("/" + suffix) for suffix in ["Title", "Limit", "Rewards", "Slot0/Double", "Dots", "Purchase"]):
            layout = {line.strip().split(":", 1)[0]: line.strip().split(":", 1)[1].strip() for line in body.splitlines()
                      if any(p in line for p in ["m_SizeDelta:", "m_AnchorMin:", "m_AnchorMax:", "m_AnchoredPosition:", "m_Pivot:"])}
            components = []
            for kind, component in blocks.values():
                if kind == "114" and f"m_GameObject: {{fileID: {go}}}" in component:
                    components.append({line.strip().split(":", 1)[0]: line.strip().split(":", 1)[1].strip()
                                       for line in component.splitlines() if any(p in line for p in ["m_FontSize:", "m_MinSize:", "m_MaxSize:", "m_BestFit:", "m_ChildControlHeight:", "m_ChildForceExpandHeight:", "m_Spacing:"])} )
            layout["components"] = components
            nodes.append({"path": path, "parent_chain": path.split("/")[:-1], "layout_owner": "Content VerticalLayoutGroup positions cards; ChildControlHeight=0, each Card RectTransform owns height; reward row HorizontalLayoutGroup",
                          "layout": layout, "binding_review": "CouponCard binds existing Title/Limit/Rewards/Slot*/Double; new hint clones Limit style outside reward row to avoid changing its item count or layout."})
    evidence = {"references": [str(PREFAB), str(SOURCE), r"C:\ADHD_agent\KB\方法论\活动程序开发\X3客户端GUI知识.md"],
                "targets": [str(SOURCE), str(TEXT)], "nodes": nodes,
                "observations": {"badge": "44x24, 1.3 scale: cannot contain translated full comparison without tiny text",
                                 "card": "1000x230, Content spacing12, child height control disabled",
                                 "original_count_bottom_y": -91, "proposed_hint": "600x28 at(-180,-108), font24; top-94 leaves3px, bottom-122 inside 260px card with8px margin; purchase remains in right column"}}
    (ROOT / "inspection.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    translations = {"key": KEY, "cn": "标记奖励较原礼包 ×2", "en": "Marked rewards: ×2 vs. original pack",
                    "sp": "Recompensas marcadas: ×2 del paquete original", "fr": "Récompenses marquées : ×2 du pack initial",
                    "id": "Hadiah bertanda: ×2 dari paket asli", "de": "Markierte Belohnungen: ×2 des Originalpakets",
                    "kr": "표시된 보상: 기존 패키지 대비 ×2", "zh": "標記獎勵較原禮包 ×2",
                    "ru": "Отмеченные награды: ×2 от обычного набора", "ua": "Позначені нагороди: ×2 від звичайного набору",
                    "jp": "対象報酬は元のパックの×2", "it": "Ricompense indicate: ×2 del pacchetto originale",
                    "pl": "Oznaczone nagrody: ×2 względem zwykłego pakietu", "po": "Recompensas marcadas: ×2 do pacote original",
                    "tr": "İşaretli ödüller: normal paketin ×2'si", "th": "รางวัลที่ทำเครื่องหมาย: ×2 เทียบกับแพ็กเดิม"}
    (ROOT / "i18n_add.json").write_text(json.dumps([{"key": KEY, "cn": translations["cn"]}], ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / "i18n_translations.json").write_text(json.dumps([translations], ensure_ascii=False, indent=2), encoding="utf-8")
    before = ROOT / "before"
    before.mkdir(exist_ok=True)
    for source in [SOURCE, TEXT]:
        (before / source.name).write_bytes(source.read_bytes())
    print("inspection", len(nodes), "nodes; 16 language values prepared")


if __name__ == "__main__":
    main()
