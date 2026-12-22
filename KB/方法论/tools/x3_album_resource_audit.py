"""Read-only whole-album resource audit, including every configured pack tier.

Checks loaded configuration separately from DK paths and physical files so a
missing CItem row cannot be mistaken for missing artwork. Does not change UI,
inventory, configuration or Play state. Run after acquiring the shared Editor.
"""
import argparse
import json
from pathlib import Path
import sys

import x3_actv_shot as bridge


def audit(book_id, project):
    code = '''var b=GameCommon.Cfg.CCardGallaryBook.I(%d);
if(b==null)return "MISSING_BOOK";
var keys=new System.Collections.Generic.HashSet<string>();
var missing=new System.Collections.Generic.List<string>();
void Add(object cfg){foreach(var p in cfg.GetType().GetProperties())
if(p.PropertyType==typeof(string)&&(p.Name.Contains("DisplayKey")||p.Name=="DKIcon"))
{var k=(string)p.GetValue(cfg);if(!string.IsNullOrEmpty(k))keys.Add(k);}}
Add(b);
foreach(var gid in b.GroupID){var g=GameCommon.Cfg.CCardGallaryGroup.I(gid);
if(g==null){missing.Add("group:"+gid);continue;}Add(g);
foreach(var id in g.CardID){var c=GameCommon.Cfg.CCardGallary.I(id);
if(c==null)missing.Add("card:"+id);else Add(c);}}
foreach(var id in CardBook.CardMgr.Instance.GetCardBookPackageList(%d))
{var c=GameCommon.Cfg.CItem.I(id);if(c==null)missing.Add("item:"+id);else Add(c);}
var coin=GameCommon.Cfg.CItem.I(b.RecycleCoin);
if(coin==null)missing.Add("coin:"+b.RecycleCoin);else Add(coin);
return string.Join("|",missing)+"#"+string.Join("|",keys);''' % (book_id, book_id)
    result, raw = bridge.call(code)
    if not result or "#" not in result:
        raise RuntimeError(raw[-1800:])
    missing, keys = result.split("#", 1)
    paths = bridge.probe_dk(keys.split("|"))
    if paths is None:
        raise RuntimeError("DK lookup failed; Editor may be reloading")
    assets = []
    for line in paths.replace("\\n", "\n").splitlines():
        if "=>" not in line:
            continue
        key, path = line.split("=>", 1)
        path = path.strip()
        assets.append(dict(key=key, path=path,
                           exists=bool(path) and (project / path).is_file()))
    if len(assets) != len(keys.split("|")):
        raise RuntimeError("Incomplete DK lookup; do not report this as success")
    missing = [m for m in missing.split("|") if m]
    return dict(book_id=book_id, missing_configuration=missing, assets=assets,
                passed=not missing and all(a["exists"] for a in assets))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--book-id", type=int, required=True)
    parser.add_argument("--project", type=Path, default=Path("C:/x3-project/client"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.book_id, args.project)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(dict(passed=result["passed"],
                         missing_configuration=result["missing_configuration"],
                         checked_assets=len(result["assets"])), ensure_ascii=False))
    sys.exit(0 if result["passed"] else 1)
