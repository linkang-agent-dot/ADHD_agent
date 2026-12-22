"""显式--apply才恢复本任务唯一UI文件；现场非目标或原备份损坏即拒绝。此脚本尚未执行写操作。"""
from pathlib import Path
import hashlib
import json
import argparse

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()
plan = json.loads((ROOT / "preflight.json").read_text(encoding="utf-8"))
source = Path(plan["source_path"])
backup = ROOT / "before.UIActvGiftCouponShop.cs"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
if sha(backup) != plan["original_sha256"]:
    raise SystemExit("备份SHA不符，拒绝恢复")
current = sha(source)
if current == plan["original_sha256"]:
    print("source already original; no write")
elif current != plan["target_sha256"]:
    raise SystemExit("现场文件不再是本任务精确目标，可能有别人后续修改；拒绝覆盖")
elif not args.apply:
    print("dry-run: source is target; --apply restores only backed-up UI source")
else:
    source.write_bytes(backup.read_bytes())
    assert sha(source) == plan["original_sha256"]
    print("restored UI source exactly; no config or other source touched")
