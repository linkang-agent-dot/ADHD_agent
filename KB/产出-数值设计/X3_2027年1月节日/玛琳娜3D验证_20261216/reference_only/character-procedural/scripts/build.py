"""Create a fresh candidate only. No publishing, QA edits, or in-place rebuilds."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import platform

import numpy as np

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent / "assets" / "r4"
PROJECT = BUNDLE if BUNDLE.is_dir() else (HERE / "../../../../analyses/2026-12-16-llm-3d-code-modeling").resolve()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate parameter key")
    return obj


def snapshot(source, target):
    raw = source.read_bytes()
    doc = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    json.dumps(doc, allow_nan=False)
    target.write_bytes(raw)
    return doc


def build(args, out):
    manifest = dict(mode=args.mode, python=platform.python_version(), numpy=np.__version__,
                    source={Path(__file__).name: sha(Path(__file__))}, units="m")
    if args.mode == "loft":
        from loft import compose
        manifest["source"]["loft.py"] = sha(HERE/"loft.py")
        spec = snapshot(args.recipe, out/"recipe.json")
        data, parts = compose(spec)
        (out/"blockout.glb").write_bytes(data)
        manifest["parts"] = parts
    else:
        if not __debug__:
            raise ValueError("Run without -O; the R4 pipeline uses assertions")
        base = args.root.resolve()
        os.environ["REPRO_ROOT"] = str(base)
        os.environ.pop("R4_COMPILE_CACHE", None)
        r4 = PROJECT / "round4"
        sys.path[:0] = [str(r4), str(PROJECT)]
        from build_mesh import build as model, check
        from export_vrm import save_model, save_web
        source = base/"round4/repro"
        fit = snapshot(args.fit or source/"fit.json", out/"fit.json")
        spec = snapshot(source/"spec.json", out/"spec.json")
        result = model(fit)
        manifest["triangles_by_group"] = {k:int(v) for k,v in check(result).items()}
        save_model(result, spec, out/"character.vrm", also_glb=True)
        save_web(out/"character.vrm")
        if args.motion:
            from motion import build_motion
            runtime = out/"motion"
            runtime.mkdir()
            clip = runtime/"mika-motion.glb"
            build_motion(out/"character.glb", clip)
            save_web(clip)
        for mod in list(sys.modules.values()):
            path = getattr(mod, "__file__", None)
            if path and Path(path).resolve().parent in (PROJECT, r4):
                file = Path(path).resolve()
                manifest["source"][file.relative_to(PROJECT).as_posix()] = sha(file)
    manifest["sha256"] = {p.relative_to(out).as_posix(): sha(p) for p in sorted(out.rglob("*")) if p.is_file()}
    (out/"manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(out/"manifest.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    loft = modes.add_parser("loft", help="static parametric blockout")
    loft.add_argument("recipe", type=Path)
    r4 = modes.add_parser("r4", help="project-specific full character replay")
    r4.add_argument("--fit", type=Path, help="copy of R4 fit.json with revised controls")
    default = BUNDLE if BUNDLE.is_dir() else Path(os.environ.get("REPRO_ROOT", "E:/x3-artifacts/llm-3d-code-modeling"))
    r4.add_argument("--root", type=Path, default=default)
    r4.add_argument("--motion", action="store_true", help="also build the sewn animated variant")
    for cmd in (loft, r4):
        cmd.add_argument("--out", type=Path, required=True, help="new directory only")
    args = parser.parse_args()
    out = args.out.resolve()
    if args.mode == "r4" and (out.is_relative_to(args.root.resolve()/"round4/repro") or
                              out.is_relative_to(PROJECT)):
        parser.error("keep the accepted release read-only")
    try:
        out.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error(f"output already exists: {out}")
    try:
        build(args, out)
    except (ValueError, KeyError, TypeError, AssertionError, OSError, ImportError) as e:
        parser.error(f"incomplete build in {out}: {e}")


if __name__ == "__main__":
    main()
