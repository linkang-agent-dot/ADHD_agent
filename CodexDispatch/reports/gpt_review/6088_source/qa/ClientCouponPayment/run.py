"""Compile real client coupon/UI code with boundary stubs; no Unity or NuGet needed."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SOURCE_PATHS = [
    "client/Assets/Scripts/Entity/Player/Gift/GiftMeta.GiftCoupon.cs",
    "client/Assets/Scripts/Entity/Player/Gift/GiftMeta.WebPay.cs",
    "client/Assets/Scripts/UI/Gift/UIGoldBrickShortageDialog.cs",
]


def full_method(source, name):
    """Take the complete declaration/body verbatim; braces in trivia/strings ignored."""
    match = re.search(r"(?m)^        (?:public|private) (?:static )?[^\n;=]+\b" + name + r"\(", source)
    if not match:
        return None
    start = match.start()
    opening = source.index("{", match.end())
    depth = 0
    token = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|@"(?:""|[^"])*"|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[{}]')
    for item in token.finditer(source, opening):
        if item.group() == "{":
            depth += 1
        elif item.group() == "}":
            depth -= 1
            if depth == 0:
                return source[start:item.end()]
    raise ValueError("unbalanced method " + name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-ref", help="read git object instead of current worktree")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    out = Path(args.output).resolve()
    out.mkdir(parents=True, exist_ok=True)
    manifest = {"source_ref": args.source_ref or "WORKTREE", "sources": [], "langversion": "9.0"}
    snapshots = []
    for relative in SOURCE_PATHS:
        raw = (subprocess.check_output(["git", "-C", str(ROOT), "show", args.source_ref + ":" + relative])
               if args.source_ref else (ROOT / relative).read_bytes())
        snapshot = out / Path(relative).name
        snapshot.write_bytes(raw)
        snapshots.append(snapshot)
        manifest["sources"].append({"path": relative, "sha256": hashlib.sha256(raw).hexdigest()})
    # 新目标线的付款前取消保护引用双端热更策略；编入真实零依赖策略，不在替身中重写常量。
    if "GiftCouponPackHotfixPolicy" in snapshots[0].read_text(encoding="utf-8-sig"):
        relative = "client/Assets/Scripts/CSSharedHotfix/Common/Utils/GiftCouponPackHotfixPolicy.cs"
        raw = (subprocess.check_output(["git", "-C", str(ROOT), "show", args.source_ref + ":" + relative])
               if args.source_ref else (ROOT / relative).read_bytes())
        snapshot = out / Path(relative).name
        snapshot.write_bytes(raw)
        snapshots.append(snapshot)
        manifest["sources"].append({"path": relative, "sha256": hashlib.sha256(raw).hexdigest()})
    source = snapshots[1].read_text(encoding="utf-8-sig")
    methods = []
    for name in ["BuyGiftInCashMode", "CanQuickWebPayForShortage", "TryQuickWebPayForShortage", "FindWebPriceByPackPrice"]:
        method = full_method(source, name)
        if method is None:
            if name == "CanQuickWebPayForShortage" and args.source_ref:
                continue
            raise ValueError("missing method: " + name)
        methods.append(method)
    subset = out / "WebPay.RealMethods.cs"
    subset.write_text("\n".join(line for line in source.splitlines() if line.startswith("using "))
                      + "\nnamespace Logic { public sealed partial class GiftMeta {\n"
                      + "\n\n".join(methods) + "\n} }\n", encoding="utf-8", newline="")
    manifest["extracted_method_names"] = [re.search(r"\b(\w+)\(", method).group(1) for method in methods]
    manifest["extracted_sha256"] = hashlib.sha256(subset.read_bytes()).hexdigest()
    dotnet = Path(os.environ["ProgramFiles"]) / "dotnet"
    sdk = sorted((dotnet / "sdk").glob("8.*"), key=lambda p: tuple(map(int, p.name.split("."))))[-1]
    ref_root = sorted((dotnet / "packs/Microsoft.NETCore.App.Ref").glob("8.*"), key=lambda p: tuple(map(int, p.name.split("."))))[-1]
    manifest["compiler"] = str(sdk / "Roslyn/bincore/csc.dll")
    manifest["reference_pack"] = str(ref_root)
    manifest["compiler_version"] = subprocess.check_output(
        [str(dotnet / "dotnet.exe"), manifest["compiler"], "-version"], text=True, encoding="utf-8").strip()
    manifest["fixture_sha256"] = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in ["Stubs.cs", "Program.cs", "run.py"]}
    executable = out / "ClientCouponPayment.dll"
    files = [str(HERE / "Stubs.cs"), str(HERE / "Program.cs"), str(snapshots[0]), str(snapshots[2]), str(subset)]
    files.extend(str(snapshot) for snapshot in snapshots[3:])
    rsp = ["-nologo", "-target:exe", "-langversion:9.0", "-nostdlib+", "-warn:4", '-out:"' + str(executable) + '"']
    rsp.extend('-r:"' + str(p) + '"' for p in sorted((ref_root / "ref/net8.0").glob("*.dll")))
    rsp.extend('"' + file + '"' for file in files)
    (out / "compile.rsp").write_text("\n".join(rsp), encoding="utf-8")
    manifest_path = out / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    command = [str(dotnet / "dotnet.exe"), str(sdk / "Roslyn/bincore/csc.dll"), "-noconfig", "@" + str(out / "compile.rsp")]
    compiled = subprocess.run(command, text=True, encoding="utf-8", errors="replace", capture_output=True)
    (out / "compile.log").write_text(compiled.stdout + compiled.stderr, encoding="utf-8")
    print(compiled.stdout + compiled.stderr)
    manifest["compile_exit"] = compiled.returncode
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    if compiled.returncode:
        return compiled.returncode
    (out / "ClientCouponPayment.runtimeconfig.json").write_text(json.dumps({"runtimeOptions": {"tfm": "net8.0", "framework": {"name": "Microsoft.NETCore.App", "version": "8.0.0"}}}), encoding="utf-8")
    tested = subprocess.run([str(dotnet / "dotnet.exe"), str(executable), str(out / "results.json")], text=True, encoding="utf-8", errors="replace", capture_output=True)
    (out / "run.log").write_text(tested.stdout + tested.stderr, encoding="utf-8")
    print(tested.stdout + tested.stderr)
    manifest["run_exit"] = tested.returncode
    manifest["dll_sha256"] = hashlib.sha256(executable.read_bytes()).hexdigest()
    if not args.source_ref:
        manifest["source_unchanged_during_run"] = all(
            hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest() == item["sha256"]
            for item in manifest["sources"])
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    if manifest.get("source_unchanged_during_run") is False:
        print("SOURCE CHANGED DURING RUN; rerun required")
        return 2
    return tested.returncode


if __name__ == "__main__":
    raise SystemExit(main())
