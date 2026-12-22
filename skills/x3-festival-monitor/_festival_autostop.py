# -*- coding: utf-8 -*-
"""节日监控通用自动收工：节日下线 + 宽限期后不再有新数据，自动禁用「跑本脚本的计划任务」并退出。

为什么：各 *_daily.py 的收入 SQL 都有 FESTIVAL_END_TS 时间上界，下线后数据不会再变，
但计划任务每小时照跑、每轮查数仓 ~30 分钟。2026-09-23 抓到夏日节(06-29 下线)空跑到 D96。

通用接法（所有节日监控脚本同一行，任务名不用写——按脚本文件名反查计划任务）：
    if __name__ == "__main__":
        from _festival_autostop import autostop_if_ended
        autostop_if_ended(FESTIVAL_END_TS)
        main()
回算模式（命令行传日期 / X3_REPORT_DATE）自动跳过，照常出历史报告。
"""
import os
import subprocess
import sys
from datetime import datetime, timedelta

# 下线后再跑满 1 天，吃掉结算/延迟入仓的尾巴，产出一份最终版日报
DEFAULT_GRACE_HOURS = 24


def _tasks_running_script(script_name):
    """返回 Action 里引用了 script_name 的已启用计划任务名（全路径 \\ 前缀已去掉）。"""
    ps = ("Get-ScheduledTask | Where-Object { $_.State -ne 'Disabled' -and "
          f"(($_.Actions | ForEach-Object {{ \"$($_.Execute) $($_.Arguments)\" }}) -join ' ') -like '*{script_name}*' }} "
          "| ForEach-Object { $_.TaskPath + $_.TaskName }")
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                        "[Console]::OutputEncoding=[Text.Encoding]::UTF8;" + ps],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]


def autostop_if_ended(end_ts, grace_hours=DEFAULT_GRACE_HOURS, now=None, script_path=None):
    """end_ts 为北京时间 'YYYY-MM-DD HH:MM:SS'（与数仓 created_at 同口径）。
    超过 end_ts + grace_hours：禁用跑本脚本的计划任务，打印原因，exit 0。否则什么都不做。"""
    if len(sys.argv) > 1 or os.environ.get("X3_REPORT_DATE"):
        return  # 回算模式，不拦
    now = now or datetime.now()
    stop_at = datetime.strptime(end_ts, "%Y-%m-%d %H:%M:%S") + timedelta(hours=grace_hours)
    if now < stop_at:
        return
    script_name = os.path.basename(script_path or sys.argv[0])
    print(f"[autostop] {script_name}: 节日已于 {end_ts} 下线，宽限 {grace_hours}h 已过"
          f"（{stop_at:%m-%d %H:%M}），无新数据，跳过本轮。")
    tasks = _tasks_running_script(script_name)
    if not tasks:
        print("[autostop] 没找到仍启用的对应计划任务（可能已禁用 / 手动运行），直接退出")
    for t in tasks:
        r = subprocess.run(["schtasks", "/Change", "/TN", t, "/DISABLE"],
                           capture_output=True, text=True, encoding="gbk", errors="replace")
        if r.returncode == 0:
            print(f"[autostop] 已禁用计划任务 {t}（重新启用：Enable-ScheduledTask -TaskName '{t.split(chr(92))[-1]}'）")
        else:
            print(f"[autostop] 禁用 {t} 失败（{(r.stdout + r.stderr).strip()}），请手动禁用")
    sys.exit(0)
