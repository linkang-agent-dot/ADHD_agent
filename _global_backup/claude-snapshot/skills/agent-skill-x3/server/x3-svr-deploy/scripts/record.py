#!/usr/bin/env python3
"""x3-svr-deploy 的发布留痕:Google Sheets 发布文档的「X3_服务器部署」页签。

与 x3-svr-hotfix 的「X3_服务器热更」同一份文档、同一套列(A~L)与写入规则:直接加载 hotfix 的
record-release.py(OAuth、按批次号 append / 更新同一行、回读一致才算完成),只把页签换成部署的。
开关同通知:auto = 只 gold 登记。登记失败不影响部署,记待补,`record --env <env> --resend --apply` 补写。

一次部署一个批次号:六步轮次 = <env>-<轮次开始时刻>,单张 run = <env>-<提交时刻>。
开始时写「执行中」,收尾写「成功」,暂停写回「执行中 + 暂停原因」,round abort 写「已中止」。

子命令:record(列最近的登记 / 补写失败的)。
"""

from __future__ import annotations

import argparse
import datetime
import importlib.util
import sys
import time
from pathlib import Path


class _Deploy:
    """延迟代理:运行期反查 deploy_cli(作为 __main__ 运行时以别名注册),避免导入期循环依赖。"""

    def __getattr__(self, k):
        return getattr(sys.modules["deploy_cli"], k)


D = _Deploy()

import analyze as A
import build_gate as B
import notice as N
import rounds as R

TAB = "X3_服务器部署"
RECORD_KEEP = 30
_MOD = None


def _module():
    """加载 hotfix 的 record-release.py(文件名带连字符,不能直接 import),页签换成部署的。"""
    global _MOD
    if _MOD is None:
        path = Path(__file__).resolve().parents[2] / "x3-svr-hotfix/scripts/record-release.py"
        spec = importlib.util.spec_from_file_location("x3_record_release", path)
        _MOD = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_MOD)
        _MOD.TAB = TAB
    return _MOD


def _write(row):
    """写入并回读;返回回执(含行链接)。单测替换这里。"""
    m = _module()
    return m.register(m.Sheets(), m.load_row(row))


def enabled(env, pref):
    return N.enabled(env, pref)


def pref(env):
    return D.state_get(env, "record_pref") or "auto"


def _now_iso():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="seconds")


def batch_id(env, start_ts):
    return "%s-%d" % (env, int(start_ts))


def content_text(analysis, force_update=None):
    """「更新内容」列:停服原因 + 按功能聚类的完整清单(通知里每类只列几条,群里点登记行链接看全的)。"""
    if not analysis:
        return "(未做改动分析)"
    lines = ["停服原因:" + ";".join(N.stop_lines(analysis, force_update))]
    for cat, rows in A.grouped(N.update_items(analysis)):
        lines += ["", "【%s %d 项】" % (cat, len(rows))] + [N.BULLET + r["text"] for r in rows]
    un = N.untitled_units(analysis)
    if un:
        lines += ["", "【未列入:没有功能标题 %d 项】" % len(un)] + [
            N.BULLET + "分支 %s%s" % (x["branch"] or "未知(提交 %s)" % x["sha"][:9], "(需停服)" if x["verdict"] == A.STOP else "")
            for x in un]
    return "\n".join(lines)


def make_row(env, bid, status, scope, build, analysis, mids, operator, verification, evidence, force_update=None):
    a = analysis or {}
    content = content_text(analysis, force_update)
    return {
        "batch_id": bid,
        "time": _now_iso(),
        "env": env,
        "operator": operator or "未知",
        "scope": scope,
        "base": a.get("base") or "UNKNOWN",
        "head": (build or {}).get("commit") or a.get("head") or "UNKNOWN",
        "build_release": "构建#%s;维护单 %s" % ((build or {}).get("hid") or "-",
                                             ",".join(str(m) for m in mids) or "未提交"),
        "content": content,
        "status": status,
        "verification": verification,
        "evidence": evidence,
    }


def _remember(env, rec):
    st = D.load_state()
    lst = st.setdefault(env, {}).setdefault("records", [])
    lst.append(rec)
    del lst[:-RECORD_KEEP]
    D.save_state(st)


def _round_of(env, mid):
    """mid 所属的轮次;mid 为空取进行中的轮次。"""
    if mid is None:
        return R._active(env) or None
    return next((x for x in reversed(R._rounds(env)) if any(
        str((p or {}).get("maintain_id")) == str(mid) for p in (x.get("phases") or {}).values())), None)


def _context(env, mid, build=None):
    """(批次号, 范围说明, 维护单列表, 构建, 操作人)。轮次一个批次;单张 run 以提交时刻为批次。
    build 显式给时优先:收尾时冻结记录已被恢复构建清掉,读不到构建会让第 7 列和开头那行对不上而写入失败。"""
    rd = _round_of(env, mid)
    if rd:
        plan = rd.get("auto") or {}
        mids = [p["maintain_id"] for k in R.PHASE_KEYS for p in [(rd.get("phases") or {}).get(k)] if p]
        if plan:
            ph, ch = plan["phases"], plan["choices"]
            scope = "六步轮次 %s(自动):kvkmap %d / center %d / 游戏服 %d 服(验证服 %s、导量服 %s);已发 %d/6 张单" % (
                rd["id"], len(ph["kvkmap-1"]) + len(ph["kvkmap-2"]), len(ph["center"]), len(ph["full"]) + 2,
                ch["canary"], ch["flow"], len(mids))
        else:
            scope = "六步轮次 %s:已发 %d/6 张单(验证服 %s、导量服 %s)" % (
                rd["id"], len(mids), rd.get("canary_server"), rd.get("flow_server"))
        return (batch_id(env, rd["started"]), scope, mids, build or plan.get("build") or B.frozen_for(env).get("build"),
                (plan.get("choices") or {}).get("operator"))
    sub = D.state_get(env, "submit") or {}
    return (batch_id(env, sub.get("ts") or time.time()), "单张维护单 %s" % mid, [mid] if mid else [],
            build or B.frozen_for(env).get("build"), None)


HALT_DONE = False  # 本进程已为这次中止写过一行(_halt 与 auto 暂停不重复写)


def evidence_text(env, status, mids):
    """证据列只写别人也查得到的:iGame 维护单、钉钉发布群通知、Loki(不写操作人本机的状态文件)。"""
    parts = ["iGame 维护单 " + (",".join(str(m) for m in mids) or "未提交")]
    if N.enabled(env, N.pref(env)):
        parts.append("钉钉发布群部署通知")
    if status == "成功":
        parts.append("Loki 起服验活 / 部署后监控")
    return ";".join(parts)


def on_event(env, mid, status, verification, build=None):
    """部署各收口点调用:开关打开且不是升级前的轮次才写。
    返回 {batch_id, url}(url 为空 = 没写成),给部署前通知的「完整清单」用;没写返回 None。"""
    global HALT_DONE
    rd = _round_of(env, mid)
    if not enabled(env, pref(env)) or R.legacy(rd):
        return None
    if status == "执行中" and verification.startswith("暂停"):
        if HALT_DONE:
            return None
        HALT_DONE = True
    try:  # 先登记后发停服前通知:组行出错不能把通知一起带崩(维护单已提交)
        bid, scope, mids, build, operator = _context(env, mid, build)
        force = (((rd or {}).get("auto") or {}).get("choices") or {}).get("force_update")
        row = make_row(env, bid, status, scope, build, D.state_get(env, "analysis"), mids,
                       operator or N._operator(argparse.Namespace()), verification, evidence_text(env, status, mids), force)
    except Exception as e:  # noqa: BLE001
        print("  ⚠⚠ Google Sheets 登记行没生成(%s):%s —— 部署与通知不受影响,事后人工补登" % (status, str(e)[:200]))
        return None
    ok = put(env, row)
    return {"batch_id": bid, "url": (D.state_get(env, "records") or [{}])[-1].get("detail") if ok else None}


def put(env, row):
    """写一行;失败只告警 + 记待补。返回是否写成。"""
    try:
        receipt = _write(row)
        ok, detail = True, receipt.get("url", "")
        print("  ✔ 已登记 Google Sheets「%s」:%s %s" % (TAB, row["status"], detail))
    except Exception as e:  # noqa: BLE001 —— 任何登记故障都不能打断部署
        ok, detail = False, str(e)[:300]
        print("  ⚠⚠ Google Sheets 登记没写成(%s):%s" % (row["status"], detail))
        print("     ▶ 部署本身不受影响。写请求可能已落表;排除原因后补写:deploy_cli.py record --env %s --resend --apply" % env)
    _remember(env, {"ts": int(time.time()), "ok": ok, "row": row, "detail": detail})
    return ok


def cmd_record(args):
    env = args.env
    lst = D.state_get(env, "records") or []
    if not args.resend:
        if not lst:
            print("%s 没有登记记录" % env)
        for x in lst[-10:]:
            print("%s  %s  %-4s %s  %s" % (time.strftime("%m-%d %H:%M", time.localtime(x["ts"])), x["row"]["batch_id"],
                                         x["row"]["status"], "✔" if x["ok"] else "✗ 待补", x["detail"][:80]))
        return
    todo = next((x for x in reversed(lst) if not x["ok"] and not x.get("resent_ts")), None)
    if todo and any(y["ok"] and y["ts"] > todo["ts"] and y["row"]["batch_id"] == todo["row"]["batch_id"] for y in lst):
        print("%s 最近一条没写成的(%s %s)之后同批次已写成更新的状态,补写会覆盖回旧状态,跳过"
              % (env, todo["row"]["batch_id"], todo["row"]["status"]))
        return
    if not todo:
        print("%s 没有待补写的登记" % env)
        return
    if not getattr(args, "apply", False):
        print("[dry-run] 加 --apply 补写这一行(按批次号更新同一行):")
        for k, v in todo["row"].items():
            print("  %-14s %s" % (k, str(v).replace("\n", " / ")[:120]))
        return
    if put(env, todo["row"]):
        st = D.load_state()
        for x in st[env]["records"]:
            if x["ts"] == todo["ts"]:
                x["resent_ts"] = int(time.time())
        D.save_state(st)


def register(sub, add):
    q = add("record", "Google Sheets 部署登记记录;--resend 补写最近一条没写成的", apply_=True)
    q.add_argument("--resend", action="store_true", help="补写最近一条失败的登记(不加 --apply 只预览)")


COMMANDS = {"record": cmd_record}
