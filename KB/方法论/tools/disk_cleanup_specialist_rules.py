"""Approved cleanup rules with extra exclusions for the November gallery sprint."""
from pathlib import Path
import runpy

globals().update({k: v for k, v in runpy.run_path(str(Path(__file__).with_name("disk_cleanup_rules.py"))).items()
                  if not k.startswith("__")})
PROTECT = dict(PROTECT)
PROTECT["never_touch"] = list(PROTECT["never_touch"]) + [
    r"E:\x3-lfs-store", r"E:\CompetitorRender", r"D:\CompetitorRender_fromE",
    r"D:\CompetitorRender", r"E:\CompetitorRender_fromD",
    r"D:\DiskSpaceRelocation_20261123",
    r"D:\gamelab_cache", r"D:\x3wt_parked", r"D:\_claude_archive",
    r"D:\X3Runtime", r"D:\X3Runtime\FishingHitPacks_20261117\backup",
    r"D:\X3MainInflightPatch_01a1a18e_20261105_1231",
    r"D:\X3InflightPatchScratch_01a1a18e_20261105_1231",
    r"D:\X3MainFreeze_01a1a18e_20261105_1648",
    r"D:\X3MainRollbackFixture_01a1a18e_20261105_1405",
    r"D:\X3MainRollbackFixture_01a1a18e_20261105_1415_v2",
    r"D:\X3MainRollbackFixture_01a1a18e_20261105_1440_v3",
]
# Keep existing worktree/main-repository schedulers independent. Never move
# old sessions onto a nearly full D drive from this specialist's watchdog.
# Agent directory classification depends on the disabled worktree inventory.
# Keep both off in this specialist route; exact approved helpers remain separate.
RULES = [r for r in RULES if r["id"] not in ("claude_jsonl", "x3_worktree", "agent_process_dir", "c_media", "claude_archive_old")]
