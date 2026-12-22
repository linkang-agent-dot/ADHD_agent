import json
from pathlib import Path

OUT = Path(__file__).parent
SOURCE = Path(r"E:\x3p-wt-fishing-web-restore-20261112\client\Assets\Scripts\UI\Actv\FishingGame")
targets = [str(SOURCE / (name + suffix)) for name in ["UIFishBasket", "UiFishSelect"]
           for suffix in [".cs", ".FishingGame.cs", ".FishingGame.cs.meta"]]
nodes = []
for filename, source, auto in [("03-basket.json", "UIFishBasket.cs", "Auto_UIFishBasket.cs"),
                                ("04-select.json", "UiFishSelect.cs", "Auto_UiFishSelect.cs")]:
    raw = Path(r"E:\X3FishingRestore_20261112\views-batch2") / filename
    for n in json.loads(raw.read_text(encoding="utf-8"))["nodes"]:
        components = n.get("components", [])
        owner = "TFWLoopListView pool/ProvideRow and authored ItemGroup child rects" if "/scrollview" in n["path"] else "prefab RectTransform; CentreOther Animation entry"
        if any(x in components for x in ["VerticalLayoutGroup", "HorizontalLayoutGroup", "ContentSizeFitter"]):
            owner += "; " + ",".join(x for x in components if "Layout" in x or "Fitter" in x)
        nodes.append({"path": filename + ":" + n["path"], "parent_chain": ["UIRoot"] + n["path"].split("/")[:-1],
                      "layout_owner": owner, "layout": {k:v for k,v in n.items() if k != "path"},
                      "binding_review": auto + " binds native controls; " + source + " owns real fish IDs, selection and eligibility. Geometry only planned; no protocol changes."})
report = {"references": [str(Path(r"E:\X3FishingRestore_20261112\views-batch2") / f) for f in ["03-basket.json", "04-select.json"]] + [str(OUT / "子页第二批只读对比.md")],
          "targets": targets, "nodes": nodes,
          "planned_nodes": ["BasketWebDesign720", "BasketDetailFish", "BasketCollectedSummary", "SelectWebDesign720", "SelectDetailFish", "SelectDetailName", "SelectDetailDesc", "SelectPersonalRecord"]}
(OUT / "basket-select-inspection.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(str(OUT / "basket-select-inspection.json"))
print("\n".join(targets))
