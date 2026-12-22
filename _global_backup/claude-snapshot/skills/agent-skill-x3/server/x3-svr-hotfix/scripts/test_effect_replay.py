# coding=utf-8
"""表级生效校验的真实数据回放:拿 2026-08-14 gold 的历史 Loki 日志验证。

只读 Loki,不发任何 GM。用临时 state,不污染真实状态文件。
  A) 2300 @13:10:02 试水 —— 日志有 "ReloadAllLoadedCfgByFilenames: DungeonCGStarCondition.bytes"
     期望:plan 登记该表 → 生效=OK
  B) 2480 @10:43:24 试水 —— 0 tables,日志无任何 cfg 行
     期望:plan 登记该表 → 生效=MISSING(当天没人发现,直接全服了)
"""
import json, tempfile, calendar, argparse
from pathlib import Path
import hotfix_cli as h

TMP = Path(tempfile.gettempdir()) / "_x3_effect_test_state.json"
h.STATE_FILE = TMP

def run(title, server, md5, epoch, plan_tables, hotfix_changed=False):
    TMP.write_text(json.dumps({"gold": {"plan": {
        "ts": epoch - 3600, "tables": plan_tables, "hotfix_changed": hotfix_changed,
        "service_type": "PlayService"}}}, ensure_ascii=False), encoding="utf-8")
    print("\n" + "=" * 70)
    print("### %s" % title)
    print("=" * 70)
    a = argparse.Namespace(env="gold", server=server, md5=md5, since=180,
                           reload_epoch=epoch, expect_tables=False)
    try:
        h.cmd_verify(a)
    except SystemExit as e:
        print("(exit code = %s)" % e.code)
    st = json.loads(TMP.read_text(encoding="utf-8"))
    print(">>> 落盘的 verify 记录:", json.dumps(st["gold"].get("verify"), ensure_ascii=False))

D = (2026, 8, 14)
run("A) 2300 @13:10:02 试水(实际载入 DungeonCGStarCondition.bytes)—— 期望 生效=OK",
    "2300", "5461fa1296c4fc32aa1165be4fc3c8a2",
    calendar.timegm(D + (13, 10, 2)), ["DungeonCGStarCondition.bytes"])

run("B) 2480 @10:43:24 试水(0 tables)—— 期望 生效=MISSING,当天却直接全服了",
    "2480", "5461fa1296c4fc32aa1165be4fc3c8a2",
    calendar.timegm(D + (10, 43, 24)), ["DungeonCGStarCondition.bytes"])

run("C) 2480 @10:43:24 但本轮确实是纯 Hotfix 热更 —— 期望 生效=OK(0 tables 属预期)",
    "2480", "5461fa1296c4fc32aa1165be4fc3c8a2",
    calendar.timegm(D + (10, 43, 24)), [], hotfix_changed=True)

run("D) 2300 @08:08:04 那次 18 张表 —— 期望 i18n 系列全部匹配上",
    "2300", "de98c4ded57177b7e4231b0d26b56a7e",
    calendar.timegm(D + (8, 8, 4)),
    ["Reward.bytes", "i18n/cn.bytes", "i18n/en.bytes", "DungeonCGStarCondition.bytes"])

TMP.unlink(missing_ok=True)
