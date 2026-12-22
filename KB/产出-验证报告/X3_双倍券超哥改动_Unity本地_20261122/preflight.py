"""只读采集现役Unity源码/dirty指纹，冻结超哥精确目标与原文件备份。"""
from pathlib import Path
import subprocess
import json
import hashlib
import difflib
import shutil
from datetime import datetime

ROOT = Path(__file__).resolve().parent
PROJECT = Path(r"C:\x3-project")
REL = "client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs"
COMMIT = "b0b1c9d60c360bfe838bc662c3d1b730d2cb471e"


def git(*args):
    return subprocess.run(["git", "-C", str(PROJECT), *args], capture_output=True, check=True).stdout


def digest(value):
    return hashlib.sha256(value).hexdigest()


def main():
    source = PROJECT / REL
    original = source.read_bytes()
    target = git("show", COMMIT + ":" + REL)
    assert digest(target) == "bbf7b2495c853e40fcffcc01c17d194ce65d721fa0677fd1620648519d5009a8"
    assert b"originalRewards" not in original and b"originalRewards" in target
    assert b"CoreCompare" not in target and b"RelativeRewardHint" not in target
    original_path = ROOT / "before.UIActvGiftCouponShop.cs"
    if original_path.exists():
        assert original_path.read_bytes() == original, "已有备份与现场不同，不覆盖"
    else:
        original_path.write_bytes(original)
    (ROOT / "target.UIActvGiftCouponShop.cs").write_bytes(target)
    original_lines = original.decode("utf-8-sig").replace("\r\n", "\n").splitlines(True)
    target_lines = target.decode("utf-8-sig").replace("\r\n", "\n").splitlines(True)
    diff = "".join(difflib.unified_diff(original_lines,
                                      target_lines,
                                      fromfile="current-main-workspace", tofile="chaoge-6017-exact-target"))
    (ROOT / "target-source.diff").write_text(diff, encoding="utf-8")
    status = git("status", "--porcelain", "--untracked-files=no").decode("utf-8")
    dirty = []
    for line in status.splitlines():
        path = line[3:]
        item = PROJECT / path
        dirty.append({"status": line[:2], "path": path,
                      "sha256": digest(item.read_bytes()) if item.is_file() else None})
    report = {"checked_at": datetime.now().isoformat(), "branch": git("branch", "--show-current").decode().strip(),
              "head": git("rev-parse", "HEAD").decode().strip(), "source_path": str(source),
              "source_dirty": bool(git("status", "--porcelain", "--", REL).strip()),
              "original_sha256": digest(original), "original_bytes": len(original),
              "target_commit": COMMIT, "target_sha256": digest(target), "target_bytes": len(target),
              "exact_code_files_to_sync": [REL], "other_source_dependencies": [],
              "configuration_plan": "先读现有ShopDesc/RuleTips两LC键；若非目标版本，只在运行态当前语言LocalizationDic[lang].Vals两键做有备份的临时替换，每次切语言后核/替换，结束恢复；不覆盖任何磁盘i18n/Reward/AllTableDataMd5。",
              "localization_keys": ["TXT_GiftCoupon_ShopDesc_3740", "TXT_RuleTips_Content_3740"],
              "dirty_preserved": dirty, "free_bytes": {d: shutil.disk_usage(d + ":\\").free for d in ["C", "D", "E"]},
              "preparation_new_bytes": len(original) + len(target) + len(diff.encode("utf-8")),
              "compile_runtime_status": "not_started_no_permission_for_source_sync_and_C_below_space_floor"}
    (ROOT / "preflight.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "dirty_preserved"}, ensure_ascii=False))
    print("protected dirty tracked paths", len(dirty))


if __name__ == "__main__":
    main()
