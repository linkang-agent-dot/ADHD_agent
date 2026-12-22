from pathlib import Path
import csv
import json
import hashlib
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
WT = Path(r"C:\x3p-wt-coupon-relative-x2-20261122")
CLIENT = Path(r"C:\x3-project\client")
EDITOR = Path(r"C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data")
SOURCE = WT / "client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs"
TEXT = WT / "gdconfig/tsv/i18n/Text__Text.tsv"
KEY = "TXT_GiftCoupon_CoreCompare_3740"


def main():
    rows = list(csv.reader(TEXT.open(encoding="utf-8"), delimiter="\t"))
    matches = [r for r in rows if r and KEY in r[0].split("|")]
    assert len(matches) == 1
    row = matches[0]
    assert row[1] == "AI" and all(row[c].strip() for c in range(3, 19))
    assert all("×2" in row[c] for c in range(3, 19))
    before = list(csv.reader((ROOT / "before/Text__Text.tsv").open(encoding="utf-8"), delimiter="\t"))
    assert rows[:-1] == before and rows[-1] == row
    source = SOURCE.read_text(encoding="utf-8")
    assert source.count(KEY) == 1 and "SetActive(hasComparedReward)" in source
    assert "core && origNum > 0 && finalNum > origNum" in source
    assert "SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical, 260f)" in source
    references = sorted((CLIENT / "Library/ScriptAssemblies").glob("*.dll"))
    references += sorted((EDITOR / "Managed/UnityEngine").glob("*.dll"))
    api = EDITOR / "UnityReferenceAssemblies/unity-4.8-api"
    references += sorted(api.glob("*.dll"))
    references += sorted((api / "Facades").glob("*.dll"))
    # 只编译该独立UI类，保留共享Editor当前程序集为引用，不写入或加载候选DLL。
    # 按现役Bee/GameMainLogic.rsp保留Unity 4.8 Facades/netstandard.dll；当前引用含2.1接口。
    references = [p for p in references if p.name != "UnityEditor.dll" and not p.name.endswith(".Editor.dll")]
    rsp = ["/nologo", "/target:library", "/langversion:latest", "/nostdlib+", "/nowarn:0436", f'/out:"{ROOT / "CouponRelativeHint.compile.dll"}"']
    rsp += [f'/reference:"{p}"' for p in references]
    rsp += [f'"{SOURCE}"']
    (ROOT / "compile.rsp").write_text("\n".join(rsp), encoding="utf-8")
    completed = subprocess.run([str(EDITOR / "NetCoreRuntime/dotnet.exe"), str(EDITOR / "DotNetSdkRoslyn/csc.dll"), "@" + str(ROOT / "compile.rsp")], capture_output=True, text=True, encoding="utf-8", errors="replace")
    (ROOT / "compile.log").write_text(completed.stdout + completed.stderr, encoding="utf-8")
    evidence = {"compile_exit": completed.returncode, "languages": rows[0][3:19], "new_rows": 1,
                "old_rows_preserved": True, "key_unique": True, "source_hashes": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in [SOURCE, TEXT]},
                "compile_scope": "single candidate UI source against current shared Editor reference assemblies, no DLL loaded"}
    (ROOT / "candidate-verification.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False))
    print(completed.stdout[:6000])
    return completed.returncode


if __name__ == "__main__":
    sys.exit(main())
