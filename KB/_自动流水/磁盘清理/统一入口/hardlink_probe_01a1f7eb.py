import importlib.util
from pathlib import Path
import os
import json

spec = importlib.util.spec_from_file_location("dedup", r"C:\ADHD_agent\KB\方法论\tools\disk_ffmpeg_hardlink_dedupe.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
root = Path(__file__).parent / "hardlink_probe_01a1f7eb"
root.mkdir(exist_ok=True)
results = []
for mode in ["keeper_only_open"]:
    d = root / mode
    d.mkdir(exist_ok=True)
    source, target, temp = [d / n for n in ["source.bin", "target.bin", "link.bin"]]
    source.write_bytes(b"test-identical-content")
    target.write_bytes(source.read_bytes())
    handles = []
    if mode == "keeper_only_open":
        handles.append(m.locked(source, False))
    if mode == "target_only_open":
        handles.append(m.locked(target, True))
    try:
        os.link(source, temp)
        os.replace(temp, target)
        result = {"mode": mode, "samefile": os.path.samefile(source, target)}
    except OSError as e:
        result = {"mode": mode, "error": str(e)}
    finally:
        for f in handles:
            f.close()
    results.append(result)
print(json.dumps(results))
(root / "result.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
