"""Read-only source probe; snapshots selected P2 configuration rows with physical line numbers."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent
CFG = Path(r"E:\P2\client\client\Assets\P2\Config\fo\config")
csv.field_size_limit(10**9)

def table(name):
    p = CFG / (name + ".tsv")
    with p.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        rows = []
        _ = reader.fieldnames
        while True:
            start = reader.line_num + 1
            try:
                r = next(reader)
            except StopIteration:
                break
            rows.append({"_line": start, **r})
    return rows

def select(name, ids):
    rows = table(name)
    key = "A_INT_id"
    return [r for r in rows if r[key] in set(map(str, ids))]

def main():
    acts = select("activity_config", [21127704,21127706,21127707,21127718,21127377,21127378,21127462,21127463])
    data = {"activity_config": acts}
    comps = [c for a in acts for c in json.loads(a["A_ARR_activity_components"] or "[]")]
    ids = {str(c["id"]) for c in comps}
    names = ["activity_special", "activity_package", "activity_monopoly_gacha_map", "activity_monopoly_gacha_dice", "activity_monopoly_monster", "activity_monopoly_magic_dice", "activity_monopoly_monster_buff", "activity_monopoly_monster_skill", "activity_task", "activity_exchange", "activity_rank"]
    for name in names:
        if (CFG / (name + ".tsv")).exists():
            rows = table(name)
            key = "A_INT_id"
            data[name] = [r for r in rows if r[key] in ids]
    for name in ["activity_ui_template", "activity_ui_module"]:
        data[name] = table(name)
    iap_ids = set()
    for r in data["activity_package"]:
        for k,v in r.items():
            if "iap" in k.lower() and v:
                iap_ids.add(str(v))
    data["iap_config"] = select("iap_config", iap_ids)
    data["_manifest"] = {name: {"path": str(CFG/(name+'.tsv')), "sha256":hashlib.sha256((CFG/(name+'.tsv')).read_bytes()).hexdigest(), "selected_rows":len(rows)} for name,rows in data.items()}
    out = ROOT / "evidence" / "p2_rows.json"
    out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    print("saved", out)
    for name, rows in data.items():
        if name.startswith("_"): continue
        print(name, "rows",len(rows),"columns",list(rows[0]) if rows else [])
    for r in acts:
        print(json.dumps({k:v for k,v in r.items() if k != "A_ARR_activity_components"},ensure_ascii=False))
    for name in ["activity_monopoly_gacha_map","activity_monopoly_gacha_dice"]:
        print(name,json.dumps(data.get(name),ensure_ascii=False))
    print("packages first",json.dumps(data["activity_package"][:3],ensure_ascii=False))

if __name__ == "__main__": main()
