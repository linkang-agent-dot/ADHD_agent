# -*- coding: utf-8 -*-
"""周年庆 块B —— 从干净基线一键重放全部批次（基线过期时的标准恢复姿势）

## 为什么需要它
块B 已经因为「基线过期」重来过两次（08-24 dev 合进 dev_festival、08-25 dev_festival 又前进 39 个提交）。
每次的正确恢复都不是「裁决几十条合并冲突」，而是
**`git reset --hard origin/dev_festival` + 重放批次** —— 批次脚本里的 `max+1` 分配和
`assert_absent` 守卫会自动拿到新基线上真正空闲的号，比人肉让号可靠得多。

但重放有**两个隐性前提**，踩过才知道：
  1. **顺序不能乱**。`anniv_batch12_pack_renumber` 是「后处理」，必须在 7/8 建完包之后跑；
     提前跑会把当时恰好存在的行改号，污染状态，导致 7 重跑时 `assert_absent` 撞车。
     `anniv_batch11_art_reuse` 同理 —— 它改的 ActvVisitPack 行由 batch8 建。
  2. **非 tsv 改动不在批次里**。`Tools/table_exporter/PostProcessData.py` 的 103902 TC 豁免
     是手改的，`reset --hard` 会一起冲掉，必须在这里重放。

用法：
    python anniv_replay_blockB.py            # 重放（会先 reset --hard origin/dev_festival）
    python anniv_replay_blockB.py --no-reset # 不 reset，只按顺序跑批次
"""
import io, os, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from anniv_common import REPO

# ★顺序即契约：建表批次 1-9 → 美术复用 11（改 8 建的行）→ 包让号 12（改 7/8 建的包）
ORDER = [
    "anniv_batch1_base.py",
    "anniv_batch2_fund.py",
    "anniv_batch3_dailypack.py",
    "anniv_batch4_weekcard.py",
    "anniv_batch5_tavern.py",
    "anniv_batch6_wishpool.py",
    "anniv_batch7_flashsale.py",
    "anniv_batch8_visit.py",
    "anniv_batch9_dailyrecharge.py",
    "anniv_batch11_art_reuse.py",
    # anniv_batch12_pack_renumber.py **不进重放序列**：那次让号(211109->211126)已并回
    # batch7 的 PERIODS 与 batch8 的常量，重放时包直接建在新号段；再跑会二次改号。
    # 该脚本只作历史记录保留。
]


def sh(*a, **kw):
    return subprocess.run(a, cwd=kw.get("cwd", REPO), capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def replay_postprocess_exempt():
    """重放 103902 的 TC 豁免（在 tsv/ 之外，reset --hard 会冲掉）"""
    p = os.path.join(REPO, "Tools", "table_exporter", "PostProcessData.py")
    s = io.open(p, encoding="utf-8", newline="").read()
    if "103902" in s:
        print("  · 103902 TC 豁免已在，跳过")
        return
    nl = "\r\n" if "\r\n" in s[:5000] else "\n"
    old = ("\tSKIP_TIMECYCLE_CHECK_ACTIVITY_IDS = set({101831})"
           "  # 马戏节拼图复刻：保留配置，改由后台手动部署（2026-08-05）" + nl)
    assert old in s, "PostProcessData 锚点没找到（上游改过这行？）"
    new = (
        "\tSKIP_TIMECYCLE_CHECK_ACTIVITY_IDS = set({101831, 103902})"
        "  # 101831 马戏节拼图复刻：保留配置，改由后台手动部署（2026-08-05）" + nl
        + "\t# 103902 周年庆每日充值任务（ActvType=39）：走 iGame 部署、TC=0。" + nl
        + "\t#        39 不在 SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE 里，是因为历史上该类型只有 103901 一个实例、" + nl
        + "\t#        且它是赛季托管（ActvKvkSeason 6 行指向它 → 进 kvkSeasonActivityCfgId 豁免），从没走过 iGame。" + nl
        + "\t#        本行按 ID 豁免、影响面最小；若以后还有 type=39 走 iGame，"
          "改为把 ACTV_TYPE_KVK_TASK 加进上面的类型白名单。" + nl)
    io.open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new, 1))
    print("  · 103902 TC 豁免已重放")


def main():
    if "--no-reset" not in sys.argv:
        print("=== reset --hard origin/dev_festival ===")
        print(" ", sh("git", "fetch", "origin", "-q").stdout.strip() or "fetch ok")
        r = sh("git", "reset", "--hard", "origin/dev_festival")
        print(" ", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip())

    print("\n=== 重放 tsv 之外的改动 ===")
    replay_postprocess_exempt()

    print("\n=== 按序重放 %d 个批次 ===" % len(ORDER))
    for i, b in enumerate(ORDER, 1):
        r = subprocess.run([sys.executable, os.path.join(HERE, b)], cwd=HERE,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        tail = [l for l in (r.stdout or "").rstrip().split("\n") if l.strip()][-1:] or ["(无输出)"]
        if r.returncode != 0 or "Traceback" in (r.stderr or ""):
            print("  🔴 [%2d/%d] %-34s 失败" % (i, len(ORDER), b))
            print("      " + "\n      ".join((r.stderr or "").rstrip().split("\n")[-6:]))
            return 1
        print("  ✓  [%2d/%d] %-34s %s" % (i, len(ORDER), b, tail[0][:60]))

    print("\n✅ 全部重放完成。接着跑：anniv_scan.py → ExportTable.py → 合并")
    return 0


if __name__ == "__main__":
    sys.exit(main())
