#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""X3 半夜 Jenkins 自动打包 -> AWM 云真机全流程 -> 单文件 Base64 HTML 报告编排器。

核心命令:
  1. 只读全项预检（零副作用，可随时在白天跑）:
     python -X utf8 x3_nightly_build_and_awm.py preflight --branch dev_festival --env beta --server 330

  2. 全流程干跑（只读打印 5 阶段执行计划与精准命令，不触发构建/不借机/不写租约）:
     python -X utf8 x3_nightly_build_and_awm.py run --branch dev_festival --env beta --server 330 --dry-run

  3. 夜间实跑（21:00~09:00 推荐，自动遵守并发<=2、同机失败2次熔断、租约必还、日志脱敏、产物落 E 盘）:
     python -X utf8 x3_nightly_build_and_awm.py run --branch dev_festival --env beta --server 330 --devices auto --record --sim-4x3

安全红线:
  - 绝不触碰本机共享 Unity、本地服、主仓 C:\\x3-project；
  - 绝不泄露任何 JWT / refresh_token / OTA token / iGame token；
  - 全部视频抽帧仅在本机 ffmpeg 执行，严禁上 AWM encode；
  - 所有过程产物与录屏落盘至 E:\\KB_录屏过程稿_fromD\\nightly_awm\\，不占 C/D 盘；
  - HTML 报告所有图片 100% base64 data URI 内嵌，单文件自包含。
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import html as html_lib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ── 固定路径真源 ─────────────────────────────────────────────────────────────
TOOLS_DIR = pathlib.Path(__file__).resolve().parent
WORKER_TEMPLATE_DIR = TOOLS_DIR / "x3_nightly_awm_worker"
WORKER_SCRIPT_TEMPLATE = WORKER_TEMPLATE_DIR / "run_x3_nightly.sh"

TEST_ENV_SKILL_SCRIPTS = pathlib.Path(r"C:\Users\linkang\.agents\skills\test-env-prepare-x3\scripts")
LEASE_FILE = pathlib.Path(r"C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json")
DEFAULT_OUT_ROOT = pathlib.Path(r"E:\KB_录屏过程稿_fromD\nightly_awm")
E_DRIVE_BASE = pathlib.Path(r"E:\KB_录屏过程稿_fromD")

GITLAB_API_BASE = "https://git.tap4fun.com/api/v4"
GITLAB_PROJECT_ID = "2859"
GIT_REMOTE_HTTPS = "https://git.tap4fun.com/x3/x3-project.git"

JENKINS_JOB = "x3-apk-mono"
REQUIRED_JENKINS_PARAMS = {
    "branch",
    "build_type",
    "env_build",
    "developmentBuild",
    "sync_dlc_to_svn",
    "channel",
    "enableSlimPackage",
}

# MIUI 机型会触发 INSTALL_FAILED_USER_RESTRICTED 拦截 adb install，自动排除
MIUI_BLOCK_KEYWORDS = (
    "xiaomi",
    "redmi",
    "mi 8",
    "mi 9",
    "mi 10",
    "mi 11",
    "23078rkd5c",
    "2407frk8ec",
    "21091116uc",
    "m2102j2sc",
)

# 已知已跳过 FTE 的 330 测试号（也可从 lease 文件自动补充）
KNOWN_FTE_SKIPPED_PLAYERS = {"16817"}

# JWT/Token 敏感模式（用于纯文本二次脱敏审计，严禁作用于 data:image/...;base64 内容）
JWT_PATTERN = re.compile(r"eyJ[A-Za-z0-9_.-]{20,}")
SENSITIVE_JSON_PATTERNS = [
    (re.compile(r'("jwt"\s*:\s*")[^"]*"'), r'\1<REDACTED>"'),
    (re.compile(r'("refresh_?[tT]oken"\s*:\s*")[^"]*"'), r'\1<REDACTED>"'),
    (re.compile(r'("access_?[tT]oken"\s*:\s*")[^"]*"'), r'\1<REDACTED>"'),
    (re.compile(r'("token"\s*:\s*")[^"]{12,}"'), r'\1<REDACTED>"'),
    (re.compile(r'(Authorization:\s*Bearer\s+)[^\s"\']+'), r"\1<REDACTED>"),
]
DATA_URI_IMAGE_PATTERN = re.compile(r"""data:image/[a-zA-Z0-9.+-]+;base64,[^"'\s>]+""")
LOG_ERROR_LINE_PATTERN = re.compile(r"Exception|NullReferenceException|\[Error\]|\[ERR\]")
FTE_SKIPPED_LOG_PATTERN = re.compile(r"QuarantineFTE.*shouldRun\s*=\s*False", re.IGNORECASE)

# 已知无害日志噪点（归类到 info 说明，不将整机打成异常告警）
KNOWN_HARMLESS_LOG_PATTERNS: list[tuple[re.Pattern, str]] = [
    (
        re.compile(r"SocketException(?:\s*\([^)]*\))?:\s*Address already in use", re.IGNORECASE),
        "调试端口热启复占 (SocketException: Address already in use)",
    ),
    (
        re.compile(r"Main\.Launcher\.cs:364", re.IGNORECASE),
        "调试端口/启动初始化包装帧 (Main.Launcher.cs:364)",
    ),
]

# 复用 test-env-prepare-x3 现有模块（不重复造轮子）
if str(TEST_ENV_SKILL_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(TEST_ENV_SKILL_SCRIPTS))

import jenkins_api  # noqa: E402
import kadmin_api  # noqa: E402
import deploy_beta  # noqa: E402
import gm_execute  # noqa: E402

TZ_SHANGHAI = timezone(timedelta(hours=8))
_LEASE_LOCK = threading.Lock()


def now_shanghai() -> datetime:
    return datetime.now(TZ_SHANGHAI)


def iso_now() -> str:
    return now_shanghai().isoformat(timespec="seconds")


def is_off_hours(dt: datetime | None = None) -> bool:
    """AWM 用量规矩：下班时段 = 工作日 21:00~09:00 或周末。"""
    t = dt or now_shanghai()
    if t.weekday() >= 5:
        return True
    return t.hour >= 21 or t.hour < 9


def max_allowed_concurrency(dt: datetime | None = None) -> int:
    return 2 if is_off_hours(dt) else 1


def find_awm_exe() -> str | None:
    p = shutil.which("awm")
    if p:
        return p
    local_app = os.environ.get("LOCALAPPDATA", "")
    if local_app:
        cand = pathlib.Path(local_app) / "awm" / "bin" / "awm.exe"
        if cand.is_file():
            return str(cand)
    return None


def find_ffmpeg_exe() -> str | None:
    p = shutil.which("ffmpeg")
    if p:
        return p
    cand = pathlib.Path(r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe")
    if cand.is_file():
        return str(cand)
    return None


def run_cmd(cmd: list[str], cwd: str | None = None, timeout: int = 120, env: dict | None = None) -> tuple[int, str, str]:
    merged_env = os.environ.copy()
    merged_env["MSYS_NO_PATHCONV"] = "1"
    if env:
        merged_env.update(env)
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        env=merged_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return proc.returncode, proc.stdout, proc.stderr


def is_miui_device(dev: dict) -> bool:
    hay = " ".join([
        str(dev.get("manufacturer", "")),
        str(dev.get("model", "")),
        str(dev.get("serial", "")),
    ]).lower()
    return any(k in hay for k in MIUI_BLOCK_KEYWORDS)


def load_lease_file() -> dict:
    if not LEASE_FILE.is_file():
        return {"devices": {}, "history": []}
    return json.loads(LEASE_FILE.read_text(encoding="utf-8"))


def save_lease_file(data: dict) -> None:
    tmp = LEASE_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(LEASE_FILE)


def acquire_device_lease(serial: str, owner: str, request_text: str, expected_return: str) -> tuple[bool, str]:
    """原子检查并登记单台设备租约（只修改目标 serial 块，不覆写其他设备）。"""
    with _LEASE_LOCK:
        data = load_lease_file()
        devices = data.setdefault("devices", {})
        entry = devices.get(serial)
        if entry is None:
            entry = {
                "model": "unknown",
                "platform": "android",
                "state": "released",
                "current_owner": None,
                "started_at": None,
                "request": None,
                "expected_return": None,
                "receipt": None,
            }
            devices[serial] = entry
        if entry.get("state") != "released":
            return False, f"租约表显示 {serial} 正被占用: owner={entry.get('current_owner')} since={entry.get('started_at')}"
        now_str = iso_now()
        entry["state"] = "in_use"
        entry["current_owner"] = owner
        entry["started_at"] = now_str
        entry["request"] = request_text
        entry["expected_return"] = expected_return
        data["at"] = now_str
        save_lease_file(data)
        return True, "acquired"


def release_device_lease(
    serial: str,
    owner: str,
    request_text: str,
    receipt: str,
    player_id: str | None = None,
    ended_job: str | None = None,
) -> None:
    """释放单台设备租约并在 history 末尾追加回执。"""
    with _LEASE_LOCK:
        data = load_lease_file()
        devices = data.setdefault("devices", {})
        entry = devices.get(serial)
        now_str = iso_now()
        if entry is not None:
            entry["state"] = "released"
            entry["current_owner"] = None
            entry["started_at"] = None
            entry["request"] = None
            entry["expected_return"] = None
            entry["receipt"] = receipt
            if player_id and str(player_id).isdigit():
                entry["beta330_playerId"] = int(player_id)
        hist = data.setdefault("history", [])
        rec = {
            "at": now_str,
            "serial": serial,
            "owner": owner,
            "request": request_text,
            "receipt": receipt,
            "state_after": "released",
        }
        if ended_job:
            rec["ended_job"] = ended_job
        hist.append(rec)
        data["at"] = now_str
        save_lease_file(data)


# ── 只读探测模块（供 preflight 与 run 共用）─────────────────────────────────
def probe_jenkins(job: str = JENKINS_JOB) -> dict:
    out = {
        "ok": False,
        "busy": None,
        "running": [],
        "queued": [],
        "paramsOk": False,
        "missingParams": [],
        "paramNames": [],
        "lastSuccessfulBuild": None,
        "error": None,
    }
    try:
        tree = "computer[executors[currentExecutable[fullDisplayName,timestamp,estimatedDuration,url]],oneOffExecutors[currentExecutable[fullDisplayName,timestamp,estimatedDuration,url]]]"
        r = requests.get(f"{jenkins_api.JENKINS_URL}/computer/api/json?tree={tree}", auth=jenkins_api.AUTH, timeout=12)
        r.raise_for_status()
        running = []
        for node in r.json().get("computer", []):
            for e in node.get("executors", []) + node.get("oneOffExecutors", []):
                ce = e.get("currentExecutable")
                if ce:
                    running.append(ce.get("fullDisplayName", "unknown"))
        rq = requests.get(f"{jenkins_api.JENKINS_URL}/queue/api/json?tree=items[task[name],inQueueSince]", auth=jenkins_api.AUTH, timeout=12)
        rq.raise_for_status()
        queued = [it.get("task", {}).get("name", "unknown") for it in rq.json().get("items", [])]
        out["running"] = running
        out["queued"] = queued
        out["busy"] = bool(running or queued)

        pds = jenkins_api.get_job_params(job)
        names = [p.get("name") for p in pds if p.get("name")]
        missing = sorted(REQUIRED_JENKINS_PARAMS - set(names))
        out["paramNames"] = names
        out["missingParams"] = missing
        out["paramsOk"] = len(missing) == 0

        rb = requests.get(
            f"{jenkins_api.JENKINS_URL}/job/{job}/api/json?tree=lastSuccessfulBuild[number,result,duration,timestamp]",
            auth=jenkins_api.AUTH,
            timeout=12,
        )
        if rb.status_code == 200:
            lsb = rb.json().get("lastSuccessfulBuild")
            if lsb:
                out["lastSuccessfulBuild"] = {
                    "number": lsb.get("number"),
                    "result": lsb.get("result"),
                    "durationMin": round((lsb.get("duration") or 0) / 60000, 1),
                }
        out["ok"] = out["paramsOk"]
    except Exception as e:
        out["error"] = str(e)
    return out


def probe_remote_branch(branch: str) -> dict:
    """只读查远端分支最新 commit SHA（优先 GitLab API，绝不触碰主仓 C:\\x3-project）。"""
    out = {
        "ok": False,
        "branch": branch,
        "sha": None,
        "shortSha": None,
        "committedDate": None,
        "title": None,
        "method": None,
        "error": None,
    }
    gl_token = os.environ.get("GITLAB_TAP4FUN_TOKEN", "").strip()
    if gl_token:
        try:
            url = f"{GITLAB_API_BASE}/projects/{GITLAB_PROJECT_ID}/repository/branches/{quote(branch, safe='')}"
            r = requests.get(url, headers={"PRIVATE-TOKEN": gl_token}, timeout=15)
            if r.status_code == 200:
                d = r.json()
                c = d.get("commit") or {}
                out["ok"] = True
                out["sha"] = c.get("id")
                out["shortSha"] = c.get("short_id") or (c.get("id") or "")[:10]
                out["committedDate"] = c.get("committed_date")
                out["title"] = c.get("title")
                out["method"] = "gitlab_api"
                return out
            out["error"] = f"GitLab API HTTP {r.status_code}: {r.text[:160]}"
        except Exception as e:
            out["error"] = f"GitLab API 失败: {e}"

    # 兜底：直接对远端 URL 执行无工作区 git ls-remote
    try:
        rc, stdout, stderr = run_cmd(["git", "ls-remote", GIT_REMOTE_HTTPS, f"refs/heads/{branch}"], timeout=20)
        if rc == 0 and stdout.strip():
            sha = stdout.strip().split()[0]
            out["ok"] = True
            out["sha"] = sha
            out["shortSha"] = sha[:10]
            out["method"] = "git_ls_remote"
            out["error"] = None
            return out
        out["error"] = out["error"] or stderr.strip() or f"未找到分支 refs/heads/{branch}"
    except Exception as e:
        out["error"] = f"git ls-remote 失败: {e}"
    return out


def probe_awm(worker: str = "mac13") -> dict:
    """只读检查 AWM 登录态、worker 槽位和安卓设备池（自动排除 MIUI 小米机）。"""
    out = {
        "ok": False,
        "awmExe": None,
        "authenticated": False,
        "role": None,
        "principal": None,
        "worker": worker,
        "workerMatch": False,
        "workerFreeSlots": 0,
        "leaseInUse": [],
        "recommendedDevices": [],
        "excludedMiui": [],
        "offlineOrUnavailable": [],
        "error": None,
    }
    awm = find_awm_exe()
    out["awmExe"] = awm
    if not awm:
        out["error"] = "未找到 awm.exe（PATH 与 %LOCALAPPDATA%\\awm\\bin 均不存在）"
        return out

    try:
        rc, stdout, stderr = run_cmd([awm, "whoami", "--json"], timeout=20)
        if rc != 0:
            out["error"] = f"awm whoami 失败: {stderr.strip() or stdout.strip()}"
            return out
        # 过滤可能的 auto-update 提示行，只解析第一行 JSON
        json_line = next((ln for ln in stdout.splitlines() if ln.strip().startswith("{")), stdout)
        who = json.loads(json_line)
        out["authenticated"] = bool(who.get("authenticated"))
        out["role"] = who.get("role")
        out["principal"] = (who.get("principal") or {}).get("id")
    except Exception as e:
        out["error"] = f"解析 awm whoami 失败: {e}"
        return out

    try:
        rc, stdout, stderr = run_cmd([awm, "where", "--worker", worker], timeout=20)
        if rc == 0:
            for ln in stdout.splitlines():
                parts = ln.split()
                if len(parts) >= 3 and parts[0] == worker:
                    out["workerMatch"] = parts[1].lower() == "yes"
                    if parts[2].isdigit():
                        out["workerFreeSlots"] = int(parts[2])
                    break
    except Exception as e:
        out["error"] = f"awm where 失败: {e}"

    lease_data = load_lease_file()
    lease_devs = lease_data.get("devices", {})
    out["leaseInUse"] = [
        {"serial": s, "owner": v.get("current_owner"), "started_at": v.get("started_at"), "request": v.get("request")}
        for s, v in lease_devs.items()
        if v.get("state") != "released"
    ]

    try:
        rc, stdout, stderr = run_cmd([awm, "devices", "--json"], timeout=25)
        if rc != 0:
            out["error"] = f"awm devices 失败: {stderr.strip()}"
            return out
        json_line = next((ln for ln in stdout.splitlines() if ln.strip().startswith("[")), stdout)
        devs = json.loads(json_line)
    except Exception as e:
        out["error"] = f"解析 awm devices 失败: {e}"
        return out

    candidates = []
    for d in devs:
        if d.get("platform") != "android":
            continue
        serial = d.get("serial", "")
        model = d.get("model", "")
        manuf = d.get("manufacturer", "")
        status = d.get("status", "")
        w = d.get("worker", "")
        linfo = lease_devs.get(serial, {})
        x3_installed = bool(linfo.get("x3_installed"))
        lease_state = linfo.get("state", "released")

        summary = {
            "serial": serial,
            "worker": w,
            "manufacturer": manuf,
            "model": model,
            "release": d.get("release"),
            "status": status,
            "battery": d.get("battery"),
            "temperature": d.get("temperature"),
            "x3_installed": x3_installed,
            "beta330_playerId": linfo.get("beta330_playerId"),
            "lease_state": lease_state,
            "note": linfo.get("note", ""),
        }

        if is_miui_device(d):
            summary["exclude_reason"] = "MIUI 拦截 adb install (INSTALL_FAILED_USER_RESTRICTED)"
            out["excludedMiui"].append(summary)
            continue

        if worker and w != worker:
            continue

        # asleep=灭屏，awm 派任务时会自动唤醒并保持亮屏，同样可用（12-15 误判过「AWM 满了」）
        if status not in ("ready", "asleep") or not d.get("connected") or d.get("disabled") or lease_state != "released":
            summary["exclude_reason"] = f"status={status}, connected={d.get('connected')}, lease={lease_state}"
            out["offlineOrUnavailable"].append(summary)
            continue

        # 推荐优先级：已装 X3 > 非平板/常规手机优先 > 低温(<40°C) > 高电量
        is_tablet = "SM-T" in model.upper() or "平板" in str(summary["note"])
        temp = float(d.get("temperature") or 35.0)
        hot_penalty = 1 if temp >= 41.0 else 0
        priority = (
            0 if x3_installed else 1,
            1 if is_tablet else 0,
            hot_penalty,
            temp,
        )
        candidates.append((priority, summary))

    candidates.sort(key=lambda x: x[0])
    out["recommendedDevices"] = [c[1] for c in candidates]
    out["ok"] = (
        out["authenticated"]
        and out["role"] == "developer"
        and out["workerMatch"]
        and len(out["recommendedDevices"]) > 0
    )
    return out


def probe_server_and_igame(env: str, server: int, target_branch: str) -> dict:
    """只读检查 kadmin 部署分支、iGame 凭证连通性及目标服逻辑时钟（绝不修改任何服数据）。"""
    auth_path = pathlib.Path("~/.igame-credentials-dev.json" if env == "dev" else "~/.igame-credentials.json").expanduser()
    out = {
        "env": env,
        "server": server,
        "kadminChecked": False,
        "playStatus": None,
        "playTag": None,
        "mapStatus": None,
        "mapTag": None,
        "branchMatchesServer": None,
        "otherBetaServersOnTargetBranch": [],
        "igameCredExists": auth_path.is_file(),
        "igameCredPath": str(auth_path),
        "igameGmOk": False,
        "serverTimeRaw": None,
        "clockOffsetMin": None,
        "clockDriftWarning": False,
        "error": None,
    }

    # 1. beta 环境查 kadmin 真实部署状态与分支
    if env == "beta" and server in deploy_beta.CENTER_MAP:
        try:
            play_name = f"default_PlayService_{server}"
            map_name = f"default_MapService_{server + 1}"
            all_plays = [f"default_PlayService_{s}" for s in sorted(deploy_beta.CENTER_MAP)]
            st = deploy_beta.get_status(list(dict.fromkeys([play_name, map_name] + all_plays)))
            out["kadminChecked"] = True
            p_st, p_tag = st.get(play_name, ("未返回", None))
            m_st, m_tag = st.get(map_name, ("未返回", None))
            out["playStatus"] = p_st
            out["playTag"] = p_tag
            out["mapStatus"] = m_st
            out["mapTag"] = m_tag
            out["branchMatchesServer"] = (p_tag == target_branch)
            out["otherBetaServersOnTargetBranch"] = [
                int(n.rsplit("_", 1)[-1])
                for n, (s_val, t_val) in st.items()
                if n.startswith("default_PlayService_") and t_val == target_branch and s_val == "Run"
            ]
        except Exception as e:
            out["error"] = f"kadmin 查询失败: {e}"

    # 2. 只读调用 iGame getservertime 校验凭证有效性与服务器逻辑时间
    if not auth_path.is_file():
        out["error"] = (out["error"] + "; " if out["error"] else "") + f"缺少凭证文件 {auth_path}"
        return out

    try:
        token, client_id = gm_execute.load_auth(str(auth_path))
        headers = gm_execute.make_headers(token, client_id, env)
        gm_id = gm_execute.submit_gm(env, headers, "getservertime", [], str(server), "16817")
        if gm_id < 0:
            out["error"] = (out["error"] + "; " if out["error"] else "") + "iGame GM submit 返回失败"
            return out
        res = gm_execute.query_result(env, headers, gm_id, retries=4)
        if res and res.get("status") and not res.get("errMsg"):
            out["igameGmOk"] = True
            raw = str(res.get("returnInfo", ""))
            out["serverTimeRaw"] = raw
            # 尝试提取 YYYY-MM-DD HH:MM:SS 或 YYYY-MM-DD/HH:MM:SS 计算时钟偏移
            m_dt = re.search(r"(\d{4}-\d{2}-\d{2})[ T/](\d{2}:\d{2}:\d{2})", raw)
            if m_dt:
                srv_dt = datetime.strptime(f"{m_dt.group(1)} {m_dt.group(2)}", "%Y-%m-%d %H:%M:%S").replace(tzinfo=TZ_SHANGHAI)
                offset_min = round((srv_dt - now_shanghai()).total_seconds() / 60.0, 1)
                out["clockOffsetMin"] = offset_min
                out["clockDriftWarning"] = abs(offset_min) > 10.0
        else:
            out["error"] = (out["error"] + "; " if out["error"] else "") + f"iGame GM 查询无有效回包: {res}"
    except Exception as e:
        msg = str(e)
        if "401" in msg or "Unauthorized" in msg:
            msg = "iGame token 已过期（HTTP 401 Unauthorized），请重新登录 iGame QA 刷新 ~/.igame-credentials.json"
        out["error"] = (out["error"] + "; " if out["error"] else "") + msg
    return out


def probe_ota_readiness(last_build_num: int | None, ota_token_file: str = "") -> dict:
    tok, src = jenkins_api._load_ota_token("", ota_token_file)
    out = {
        "hasToken": bool(tok),
        "tokenSource": src or None,
        "sampleBuild": last_build_num,
        "headOk": False,
        "installUrl": None,
        "apkUrl": None,
        "contentLength": None,
        "error": None,
    }
    if not last_build_num:
        return out
    if tok:
        res = jenkins_api.resolve_ota(JENKINS_JOB, last_build_num, ota_token_file=ota_token_file)
        out["installUrl"] = res.get("installUrl")
        out["apkUrl"] = res.get("apkUrl")
        out["contentLength"] = res.get("contentLength")
        out["headOk"] = bool(res.get("headOk"))
        out["error"] = res.get("error")
    else:
        out["error"] = (
            "未配置 OTA_TOKEN 或 ~/.ota-token：ota.tap4fun.com/api/product/download 需要登录态 Authorization token "
            "（无 token 返回 403 token error）；今晚无人值守全自动拉包需先写入 ~/.ota-token，或手动传 --apk-url。"
        )
    return out


def probe_local_env() -> dict:
    ffmpeg = find_ffmpeg_exe()
    e_exists = E_DRIVE_BASE.is_dir()
    free_gb = None
    try:
        usage = shutil.disk_usage(str(E_DRIVE_BASE if e_exists else "E:\\"))
        free_gb = round(usage.free / (1024 ** 3), 2)
    except Exception:
        pass
    return {
        "ffmpegExe": ffmpeg,
        "ffmpegOk": bool(ffmpeg),
        "eDriveBase": str(E_DRIVE_BASE),
        "eDriveExists": e_exists,
        "eDriveFreeGB": free_gb,
        "workerScriptExists": WORKER_SCRIPT_TEMPLATE.is_file(),
        "ok": bool(ffmpeg and e_exists and WORKER_SCRIPT_TEMPLATE.is_file() and (free_gb or 0) >= 5.0),
    }


# ── 子命令 1: preflight ──────────────────────────────────────────────────────
def cmd_preflight(args) -> int:
    print(f"=== X3 夜间自动打包 + AWM 真机只读预检 (branch={args.branch}, env={args.env}, server={args.server}) ===\n")

    jk = probe_jenkins(JENKINS_JOB)
    git_info = probe_remote_branch(args.branch)
    ota_info = probe_ota_readiness(
        (jk.get("lastSuccessfulBuild") or {}).get("number"),
        ota_token_file=args.ota_token_file,
    )
    awm_info = probe_awm(worker=args.worker)
    srv_info = probe_server_and_igame(args.env, args.server, args.branch)
    loc_info = probe_local_env()

    blockers: list[str] = []
    warnings: list[str] = []
    greens: list[str] = []

    # 1. Jenkins
    if jk["ok"]:
        busy_str = "空闲" if not jk["busy"] else f"忙碌(running={len(jk['running'])}, queued={len(jk['queued'])})"
        lsb = jk["lastSuccessfulBuild"]
        lsb_str = f"#{lsb['number']}({lsb['durationMin']}min)" if lsb else "无"
        print(f"[PASS] Jenkins {JENKINS_JOB}: {busy_str}，参数匹配齐全，最近成功 {lsb_str}")
        greens.append(f"Jenkins {JENKINS_JOB} {busy_str}且参数齐全")
        if jk["busy"]:
            warnings.append(f"Jenkins 当前有任务运行/排队: running={jk['running']}, queued={jk['queued']}")
    else:
        print(f"[FAIL] Jenkins {JENKINS_JOB}: missingParams={jk['missingParams']} error={jk['error']}")
        blockers.append(f"Jenkins 异常或参数缺失: {jk['error'] or jk['missingParams']}")

    # 2. Git 远程分支
    if git_info["ok"]:
        print(f"[PASS] 远端分支 {args.branch}: {git_info['shortSha']} ({git_info['method']}) {git_info.get('committedDate') or ''}")
        if git_info.get("title"):
            print(f"       最新提交: {git_info['title']}")
        greens.append(f"远端分支 {args.branch} 可达 ({git_info['shortSha']})")
    else:
        print(f"[FAIL] 远端分支 {args.branch}: {git_info['error']}")
        blockers.append(f"远端分支 {args.branch} 查询失败: {git_info['error']}")

    # 3. OTA 直链能力
    if ota_info["hasToken"] and ota_info["headOk"]:
        sz = round((ota_info["contentLength"] or 0) / (1024 * 1024), 1)
        print(f"[PASS] OTA 直链解析: token={ota_info['tokenSource']}，样本 #{ota_info['sampleBuild']} HEAD 校验通过 ({sz} MiB)")
        greens.append("OTA token 有效且直链 HEAD 校验通过")
    else:
        print(f"[WARN/BLOCK] OTA 直链自动解析: {ota_info['error']}")
        blockers.append("OTA 无人值守下载缺 token（ota.tap4fun.com/api/product/download 返 403 token error，需配 ~/.ota-token 或启动时传 --apk-url）")

    # 4. AWM & 设备池
    if awm_info["authenticated"] and awm_info["role"] == "developer":
        print(f"[PASS] AWM 登录态: principal={awm_info['principal']} role={awm_info['role']} ({awm_info['awmExe']})")
        greens.append(f"AWM developer 登录有效 ({awm_info['principal']})")
    else:
        print(f"[FAIL] AWM 登录态: {awm_info['error'] or awm_info['role']}")
        blockers.append(f"AWM 未登录或非 developer 权限: {awm_info['error'] or awm_info['role']}")

    if awm_info["workerMatch"] and awm_info["workerFreeSlots"] > 0:
        print(f"[PASS] AWM worker {args.worker}: match=yes, free_slots={awm_info['workerFreeSlots']}")
        greens.append(f"AWM {args.worker} 执行槽空闲 ({awm_info['workerFreeSlots']})")
    else:
        print(f"[WARN] AWM worker {args.worker}: match={awm_info['workerMatch']}, free_slots={awm_info['workerFreeSlots']}")
        warnings.append(f"AWM {args.worker} 当前空闲执行槽={awm_info['workerFreeSlots']}")

    if awm_info["leaseInUse"]:
        print(f"[WARN] 本地租约表有 {len(awm_info['leaseInUse'])} 条残留占用: {awm_info['leaseInUse']}")
        warnings.append(f"awm_device_lease.json 存在 {len(awm_info['leaseInUse'])} 台 in_use 登记")
    else:
        print("[PASS] 本地租约表 awm_device_lease.json: 无残留占用 (0 in_use)")
        greens.append("awm_device_lease.json 干净无残留")

    rec_devs = awm_info["recommendedDevices"]
    if rec_devs:
        print(f"[PASS] {args.worker} 可用安卓机 ({len(rec_devs)} 台，已自动排除 {len(awm_info['excludedMiui'])} 台 MIUI 小米机):")
        for idx, d in enumerate(rec_devs, 1):
            x3_tag = "已装X3" if d["x3_installed"] else "待装包"
            pid_tag = f"pid={d['beta330_playerId']}" if d["beta330_playerId"] else "新号/未登记pid"
            print(f"       {idx}. {d['serial']:<18} {d['manufacturer']} {d['model']:<12} Android {d['release']:<2} | {x3_tag} | {pid_tag} | bat={d['battery']}% temp={d['temperature']}°C")
        greens.append(f"{args.worker} 有 {len(rec_devs)} 台可用非小米安卓机（含 {sum(1 for d in rec_devs if d['x3_installed'])} 台已装 X3）")
    else:
        print(f"[FAIL] {args.worker} 当前无可用安卓机")
        blockers.append(f"{args.worker} 无 ready 非小米安卓机")

    if awm_info["excludedMiui"]:
        miui_list = ", ".join(f"{d['model']}({d['serial']})" for d in awm_info["excludedMiui"])
        print(f"[INFO] 已自动排除 MIUI 机型: {miui_list}")

    # 5. Beta 服部署分支 & iGame 连通性 & 逻辑时钟
    if srv_info["kadminChecked"]:
        if srv_info["playStatus"] == "Run" and srv_info["branchMatchesServer"]:
            print(f"[PASS] {args.env} {args.server} kadmin: Play={srv_info['playStatus']}({srv_info['playTag']}) Map={srv_info['mapStatus']}({srv_info['mapTag']}) 与目标分支一致")
            greens.append(f"{args.env} {args.server} 已运行目标分支 {args.branch}")
        else:
            other = srv_info["otherBetaServersOnTargetBranch"]
            other_hint = f"（其他在跑 {args.branch} 的 beta 服: {other}）" if other else f"（目前所有 beta 服 110~510 均未部署 {args.branch}！）"
            msg = f"{args.env} {args.server} 当前部署分支为 {srv_info['playTag']}（Play={srv_info['playStatus']}, Map={srv_info['mapStatus']}），与打包分支 {args.branch} 不一致{other_hint}"
            print(f"[WARN/BLOCK] {msg}")
            blockers.append(msg)
    else:
        print(f"[INFO] kadmin 分支检查跳过（env={args.env}, server={args.server}）")

    if srv_info["igameGmOk"]:
        drift = f"时钟偏移 {srv_info['clockOffsetMin']} 分钟" if srv_info["clockOffsetMin"] is not None else "未解析时间"
        level = "[WARN]" if srv_info["clockDriftWarning"] else "[PASS]"
        print(f"{level} iGame GM ({args.env}): 连通正常，{drift} | {srv_info['serverTimeRaw']}")
        if srv_info["clockDriftWarning"]:
            warnings.append(f"{args.env} {args.server} 逻辑时钟偏移 {srv_info['clockOffsetMin']} 分钟（可能影响活动窗口）")
        else:
            greens.append(f"iGame GM 连通且时钟正常 ({drift})")
    else:
        print(f"[WARN/BLOCK] iGame GM ({args.env}): {srv_info['error']}")
        blockers.append(f"iGame GM 不可用（新号将无法自动跳过 FTE，且无法核查逻辑时钟）: {srv_info['error']}")

    # 6. 本机环境
    if loc_info["ok"]:
        print(f"[PASS] 本机落盘与抽帧环境: ffmpeg 可用，{loc_info['eDriveBase']} 剩余 {loc_info['eDriveFreeGB']} GB")
        greens.append(f"本机 ffmpeg 就绪，E 盘剩余 {loc_info['eDriveFreeGB']} GB")
    else:
        print(f"[FAIL] 本机环境异常: {loc_info}")
        blockers.append(f"本机环境缺失: ffmpeg={loc_info['ffmpegOk']}, eDrive={loc_info['eDriveExists']}, freeGB={loc_info['eDriveFreeGB']}")

    ready = len(blockers) == 0
    print("\n=== 预检总结 ===")
    print(f"结论: {'✅ 可直接开跑' if ready else '❌ 存在阻塞项，今晚开跑前需先处理以下条目'}")
    if blockers:
        for i, b in enumerate(blockers, 1):
            print(f"  [阻塞 {i}] {b}")
    if warnings:
        for i, w in enumerate(warnings, 1):
            print(f"  [提醒 {i}] {w}")

    result_obj = {
        "ready": ready,
        "branch": args.branch,
        "env": args.env,
        "server": args.server,
        "worker": args.worker,
        "checkedAt": iso_now(),
        "concurrencyLimitNow": max_allowed_concurrency(),
        "isOffHoursNow": is_off_hours(),
        "greens": greens,
        "blockers": blockers,
        "warnings": warnings,
        "jenkins": jk,
        "git": git_info,
        "ota": ota_info,
        "awm": awm_info,
        "serverCheck": srv_info,
        "localEnv": loc_info,
    }
    print(f"\nRESULT: {json.dumps(result_obj, ensure_ascii=False)}")
    return 0 if ready else 2


# ── 本机二次脱敏 + 日志分析 + 抽帧 + Base64 HTML 报告 ────────────────────────
def redact_text_with_count(text: str) -> tuple[str, int]:
    """仅对纯文本执行 JWT/Token 脱敏，返回 (脱敏后文本, 命中次数)。严禁传入 data:image/... URI。"""
    if not text:
        return text, 0
    hits = len(JWT_PATTERN.findall(text))
    new_txt = JWT_PATTERN.sub("<JWT>", text)
    for pat, repl in SENSITIVE_JSON_PATTERNS:
        new_txt, n = pat.subn(repl, new_txt)
        hits += n
    return new_txt, hits


def redact_jwt(text: str) -> str:
    """对单段纯文本执行 JWT/Token 脱敏（仅限纯文本字段，严禁对整份 HTML 含 base64 图执行）。"""
    cleaned, _ = redact_text_with_count(text)
    return cleaned


def sanitize_file_in_place(path: pathlib.Path) -> int:
    """对拉回本机的文本/日志做二次脱敏，返回替换/发现次数。"""
    if not path.is_file():
        return 0
    try:
        txt = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return 0
    new_txt, hits = redact_text_with_count(txt)
    if new_txt != txt:
        path.write_text(new_txt, encoding="utf-8")
    return hits


def detect_fte_skipped_from_logs(round_dir: pathlib.Path) -> tuple[bool, str]:
    """检查 game.log / summary.txt 是否存在 QuarantineFTE 且 shouldRun=False（已跳过 FTE）。"""
    out_sub = round_dir / "fetched" / "out"
    for fname in ("game.log", "summary.txt"):
        p = out_sub / fname
        if not p.is_file():
            continue
        try:
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                if FTE_SKIPPED_LOG_PATTERN.search(line):
                    return True, redact_jwt(line.strip())
        except Exception:
            continue
    return False, ""


def classify_log_errors(log_paths: list[pathlib.Path], fallback_error_count: int = 0) -> dict:
    """将日志中匹配 Exception/Error 的行拆分为「真正需告警异常」与「已知无害噪点」。"""
    total_cnt = 0
    actionable_samples: list[str] = []
    harmless_by_cat: dict[str, int] = {}
    scanned_any = False

    for p in log_paths:
        if not p.is_file():
            continue
        scanned_any = True
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception:
            continue
        # summary.txt 只扫描 === ERRORS === 段之后的行，避免把 KEY LINES 重复统计
        if p.name.lower() == "summary.txt":
            in_errors = False
            filtered = []
            for ln in lines:
                if ln.strip().startswith("=== ERRORS"):
                    in_errors = True
                    continue
                if in_errors:
                    filtered.append(ln)
            lines = filtered

        for ln in lines:
            if not LOG_ERROR_LINE_PATTERN.search(ln):
                continue
            total_cnt += 1
            matched_cat = None
            for pat, cat_label in KNOWN_HARMLESS_LOG_PATTERNS:
                if pat.search(ln):
                    matched_cat = cat_label
                    break
            if matched_cat:
                harmless_by_cat[matched_cat] = harmless_by_cat.get(matched_cat, 0) + 1
            else:
                actionable_samples.append(redact_jwt(ln.strip()))

    if not scanned_any:
        return {
            "totalErrorLines": fallback_error_count,
            "actionableErrorCount": fallback_error_count,
            "harmlessNoiseCount": 0,
            "harmlessCategories": {},
            "actionableSamples": [],
        }

    harmless_cnt = sum(harmless_by_cat.values())
    actionable_cnt = len(actionable_samples)
    return {
        "totalErrorLines": total_cnt,
        "actionableErrorCount": actionable_cnt,
        "harmlessNoiseCount": harmless_cnt,
        "harmlessCategories": harmless_by_cat,
        "actionableSamples": actionable_samples[:20],
    }


def extract_video_frames(mp4_path: pathlib.Path, frames_dir: pathlib.Path, max_frames: int = 10) -> list[pathlib.Path]:
    """仅在本机调用 ffmpeg 抽帧（严禁在 AWM 上 encode）。"""
    ffmpeg = find_ffmpeg_exe()
    if not ffmpeg or not mp4_path.is_file():
        return []
    frames_dir.mkdir(parents=True, exist_ok=True)
    pattern = str(frames_dir / "frame_%02d.png")
    cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(mp4_path),
        "-vf", "fps=1/10,scale=360:-1",
        "-frames:v", str(max_frames),
        pattern,
    ]
    run_cmd(cmd, timeout=120)
    return sorted(frames_dir.glob("frame_*.png"))


def file_to_data_uri(img_path: pathlib.Path) -> str:
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    ext = img_path.suffix.lower().lstrip(".") or "png"
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    return f"data:{mime};base64,{b64}"


def _check_image_magic(raw: bytes, fmt: str) -> bool:
    f = fmt.lower()
    if f == "png":
        return raw.startswith(b"\x89PNG\r\n\x1a\n")
    if f in ("jpg", "jpeg"):
        return raw.startswith(b"\xff\xd8\xff")
    if f == "gif":
        return raw.startswith((b"GIF87a", b"GIF89a"))
    if f == "webp":
        return len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP"
    return len(raw) > 16


def verify_html_report_integrity(doc: str) -> dict:
    """HTML 强制交付自检：
    1. 零外链 <img>；
    2. 所有 data:image/...;base64,... 零 <JWT>/<REDACTED> 污染，且逐张 base64.b64decode(validate=True) + magic bytes + PIL.Image.verify() 100% 通过；
    3. 剥离 data:image/... 后的纯文本零 JWT 泄露。
    """
    non_data_imgs = re.findall(r'<img[^>]+src="(?!data:image/|")([^"]+)"', doc)
    if non_data_imgs:
        raise RuntimeError(f"HTML 自检失败：发现非 base64 外链图片 {non_data_imgs[:3]}")

    try:
        from PIL import Image as PILImage  # type: ignore
    except Exception:
        PILImage = None

    data_uris = re.findall(r'<img[^>]+src="(data:image/[^"]+)"', doc)
    verified_details = []
    for idx, uri in enumerate(data_uris, 1):
        if "<JWT>" in uri or "<REDACTED>" in uri:
            raise RuntimeError(f"HTML 自检失败：第 {idx} 张内嵌图片 Base64 含脱敏占位符 (<JWT>/<REDACTED>)，存在裂图风险")
        m = re.match(r"^data:image/([a-zA-Z0-9.+-]+);base64,(.+)$", uri)
        if not m:
            raise RuntimeError(f"HTML 自检失败：第 {idx} 张内嵌图片 Data URI 格式无效")
        fmt, b64_payload = m.group(1), m.group(2)
        try:
            raw = base64.b64decode(b64_payload, validate=True)
        except Exception as e:
            raise RuntimeError(f"HTML 自检失败：第 {idx} 张内嵌图片 Base64 解码失败: {e}") from e
        if not _check_image_magic(raw, fmt):
            raise RuntimeError(f"HTML 自检失败：第 {idx} 张内嵌图片 ({fmt}) 文件头 magic bytes 校验失败")
        size_info = None
        if PILImage is not None:
            try:
                with PILImage.open(io.BytesIO(raw)) as im:
                    im.verify()
                with PILImage.open(io.BytesIO(raw)) as im2:
                    size_info = f"{im2.width}x{im2.height}"
            except Exception as e:
                raise RuntimeError(f"HTML 自检失败：第 {idx} 张内嵌图片 PIL 完整性校验失败: {e}") from e
        verified_details.append({"index": idx, "format": fmt, "bytes": len(raw), "size": size_info})

    # 检查 JWT 泄露前先剥离所有 data:image/...，绝不误伤图片 Base64
    stripped_doc = DATA_URI_IMAGE_PATTERN.sub("data:image/STRIPPED", doc)
    leaked = JWT_PATTERN.findall(stripped_doc)
    if leaked:
        raise RuntimeError(f"HTML 纯文本脱敏自检失败：剥离图片后仍检测到 {len(leaked)} 处疑似 JWT 泄露")

    return {
        "imageCount": len(data_uris),
        "imagesVerified": len(verified_details),
        "pilUsed": PILImage is not None,
        "jwtInPlainText": 0,
        "details": verified_details,
    }


def generate_html_report(report_path: pathlib.Path, run_meta: dict, device_results: list[dict]) -> pathlib.Path:
    """生成单文件 base64 自包含 HTML 报告（❌ 不通过 / ⚠️ 待确认 / ✅ 通过 分级），仅对纯文本脱敏并强制反向解码验图。"""
    def _clean(val: object) -> str:
        return html_lib.escape(redact_jwt(str(val)))

    fail_cnt = sum(1 for d in device_results if d["grade"] == "FAIL")
    warn_cnt = sum(1 for d in device_results if d["grade"] == "WARN")
    pass_cnt = sum(1 for d in device_results if d["grade"] == "PASS")

    cards_html = []
    for d in device_results:
        grade = d["grade"]
        badge_cls = {"FAIL": "badge-fail", "WARN": "badge-warn", "PASS": "badge-pass"}.get(grade, "badge-warn")
        badge_txt = {"FAIL": "❌ 不通过", "WARN": "⚠️ 待确认", "PASS": "✅ 通过"}.get(grade, "⚠️ 待确认")

        imgs_html = []
        for img_item in d.get("screenshots", []):
            p = pathlib.Path(img_item["path"])
            if p.is_file():
                uri = file_to_data_uri(p)
                cap_plain = redact_jwt(str(img_item.get("label", p.name)))
                cap = html_lib.escape(cap_plain)
                cap_js = html_lib.escape(json.dumps(cap_plain, ensure_ascii=False), quote=True)
                imgs_html.append(
                    f'<figure class="shot"><img src="{uri}" alt="{cap}" onclick="openModal(this.src, {cap_js})" />'
                    f"<figcaption>{cap}</figcaption></figure>"
                )

        frames_html = []
        for fp in d.get("videoFrames", []):
            p = pathlib.Path(fp)
            if p.is_file():
                uri = file_to_data_uri(p)
                cap_plain = redact_jwt(p.name)
                cap = html_lib.escape(cap_plain)
                cap_js = html_lib.escape(json.dumps(cap_plain, ensure_ascii=False), quote=True)
                frames_html.append(
                    f'<figure class="frame"><img src="{uri}" alt="{cap}" onclick="openModal(this.src, {cap_js})" />'
                    f"<figcaption>{cap}</figcaption></figure>"
                )

        reasons_li = "".join(f"<li>{_clean(r)}</li>" for r in d.get("reasons", []))
        info_notes = d.get("infoNotes") or []
        info_html = ""
        if info_notes:
            info_li = "".join(f"<li>{_clean(n)}</li>" for n in info_notes)
            info_html = f'<div class="info-box"><div class="info-title">ℹ️ 归类说明（不触发异常告警）</div><ul>{info_li}</ul></div>'

        summary_log = _clean(d.get("summaryLog") or "(无日志摘要)")
        actionable_cnt = d.get("actionableErrorCount", d.get("errorLinesCount", 0))
        harmless_cnt = d.get("harmlessNoiseCount", 0)
        card = f"""
        <section class="card grade-{grade.lower()}">
          <div class="card-head">
            <div>
              <h2>{_clean(d.get('model', 'Unknown'))} <code>{_clean(d['serial'])}</code></h2>
              <div class="sub">Android {_clean(d.get('release', '?'))} · pkg={_clean(d.get('pkgVersion', '?'))} · playerId={_clean(d.get('playerId', '-'))} · server={_clean(d.get('serverId', '-'))} · 登录耗时={_clean(d.get('loginElapsedSec', '-'))}s · job={_clean(d.get('jobId', '-'))}</div>
            </div>
            <span class="badge {badge_cls}">{badge_txt}</span>
          </div>
          <ul class="reasons">{reasons_li}</ul>
          {info_html}
          <h3>原尺寸截图（点击放大）</h3>
          <div class="shot-grid">{''.join(imgs_html) or '<p class="muted">无截图</p>'}</div>
          {('<h3>录屏抽帧（本机 ffmpeg）</h3><div class="frame-strip">' + ''.join(frames_html) + '</div>') if frames_html else ''}
          <details>
            <summary>脱敏日志摘要（JWT 已复检清零 · 有效异常行数={actionable_cnt} · 已知无害噪点={harmless_cnt}）</summary>
            <pre>{summary_log}</pre>
          </details>
        </section>
        """
        cards_html.append(card)

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>X3 夜间真机巡检报告 - {_clean(run_meta.get('branch'))}</title>
<style>
  :root {{ --bg:#0f172a; --card:#1e293b; --line:#334155; --text:#e2e8f0; --muted:#94a3b8; --fail:#ef4444; --warn:#f59e0b; --pass:#22c55e; --info:#38bdf8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:24px; background:var(--bg); color:var(--text); font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",sans-serif; }}
  .wrap {{ max-width:1360px; margin:0 auto; }}
  header {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:20px 24px; margin-bottom:20px; }}
  h1 {{ margin:0 0 10px; font-size:22px; }}
  .meta {{ display:flex; flex-wrap:wrap; gap:14px; color:var(--muted); font-size:13px; }}
  .kpi {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-top:16px; }}
  .kpi div {{ background:#0b1220; border:1px solid var(--line); border-radius:10px; padding:12px 16px; }}
  .kpi .num {{ font-size:26px; font-weight:700; display:block; }}
  .c-fail {{ color:var(--fail); }} .c-warn {{ color:var(--warn); }} .c-pass {{ color:var(--pass); }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px 22px; margin-bottom:18px; border-left:5px solid var(--line); }}
  .card.grade-fail {{ border-left-color:var(--fail); }}
  .card.grade-warn {{ border-left-color:var(--warn); }}
  .card.grade-pass {{ border-left-color:var(--pass); }}
  .card-head {{ display:flex; justify-content:space-between; align-items:flex-start; gap:12px; }}
  .card-head h2 {{ margin:0; font-size:18px; }}
  .sub {{ color:var(--muted); font-size:12px; margin-top:4px; }}
  .badge {{ padding:4px 12px; border-radius:999px; font-weight:700; font-size:13px; white-space:nowrap; }}
  .badge-fail {{ background:rgba(239,68,68,.18); color:#fca5a5; border:1px solid var(--fail); }}
  .badge-warn {{ background:rgba(245,158,11,.18); color:#fcd34d; border:1px solid var(--warn); }}
  .badge-pass {{ background:rgba(34,197,94,.18); color:#86efac; border:1px solid var(--pass); }}
  .reasons {{ margin:12px 0; padding-left:20px; }}
  .info-box {{ margin:10px 0 14px; padding:10px 14px; background:rgba(56,189,248,.08); border:1px solid rgba(56,189,248,.35); border-radius:10px; font-size:13px; color:#bae6fd; }}
  .info-title {{ font-weight:600; margin-bottom:4px; color:#7dd3fc; }}
  .info-box ul {{ margin:0; padding-left:18px; }}
  .shot-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(220px,1fr)); gap:12px; }}
  .shot,.frame {{ margin:0; background:#0b1220; border:1px solid var(--line); border-radius:10px; padding:8px; }}
  .shot img,.frame img {{ width:100%; height:auto; border-radius:6px; cursor:zoom-in; display:block; }}
  figcaption {{ margin-top:6px; font-size:12px; color:var(--muted); word-break:break-all; }}
  .frame-strip {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(140px,1fr)); gap:8px; }}
  details {{ margin-top:14px; background:#0b1220; border:1px solid var(--line); border-radius:10px; padding:10px 14px; }}
  pre {{ overflow:auto; max-height:360px; font-size:12px; color:#cbd5e1; white-space:pre-wrap; }}
  .muted {{ color:var(--muted); }}
  #modal {{ display:none; position:fixed; inset:0; background:rgba(0,0,0,.85); z-index:99; align-items:center; justify-content:center; flex-direction:column; padding:24px; }}
  #modal img {{ max-width:92vw; max-height:85vh; border-radius:8px; }}
  #modal p {{ color:#fff; margin-top:10px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>X3 夜间真机自动化巡检报告</h1>
    <div class="meta">
      <span>分支: <b>{_clean(run_meta.get('branch'))}</b> ({_clean(run_meta.get('commitSha', '-'))})</span>
      <span>环境/服: <b>{_clean(run_meta.get('env'))} / {_clean(run_meta.get('server'))}</b></span>
      <span>Jenkins: <b>{_clean(run_meta.get('buildRef', '-'))}</b></span>
      <span>生成时间: {_clean(run_meta.get('generatedAt'))}</span>
    </div>
    <div class="kpi">
      <div><span class="num">{len(device_results)}</span>总设备数</div>
      <div><span class="num c-fail">{fail_cnt}</span>❌ 不通过</div>
      <div><span class="num c-warn">{warn_cnt}</span>⚠️ 待确认</div>
      <div><span class="num c-pass">{pass_cnt}</span>✅ 通过</div>
    </div>
  </header>
  {''.join(cards_html)}
</div>
<div id="modal" onclick="this.style.display='none'"><img id="mimg" src="" alt="" /><p id="mcap"></p></div>
<script>
function openModal(src, cap) {{ document.getElementById('mimg').src=src; document.getElementById('mcap').textContent=cap; document.getElementById('modal').style.display='flex'; }}
</script>
</body>
</html>
"""
    # 强制交付自检：零外链 + 每张内嵌图 Base64/magic/PIL 反向解码 100% 完好 + 剥离图片后的纯文本零 JWT 泄露
    verify_html_report_integrity(doc)

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(doc, encoding="utf-8")
    return report_path


# ── 单设备执行链路（含租约 try...finally、同机失败2次熔断、FTE GM 跳过）───────
def _try_skip_fte_gm(env: str, server: int, player_id: str, max_retries: int = 3) -> tuple[bool, str]:
    """向指定实登服发送跳过 FTE GM 指令，内置 3 次网络重试防瞬时 DNS/连接抖动。"""
    auth_file = "~/.igame-credentials-dev.json" if env == "dev" else "~/.igame-credentials.json"
    try:
        token, client_id = gm_execute.load_auth(auth_file)
        headers = gm_execute.make_headers(token, client_id, env)
    except Exception as e:
        return False, f"GM 凭证读取失败: {e}"

    msgs = []
    for cmd_name, cmd_args in [("skipallguide", []), ("sirentrackingfinishnpc", ["1"])]:
        last_err = ""
        cmd_ok = False
        for attempt in range(1, max_retries + 1):
            try:
                gm_id = gm_execute.submit_gm(env, headers, cmd_name, cmd_args, str(server), str(player_id))
                if gm_id < 0:
                    last_err = f"GM {cmd_name} 提交失败 (attempt {attempt}/{max_retries})"
                else:
                    res = gm_execute.query_result(env, headers, gm_id, retries=5)
                    if res and res.get("status") and not res.get("errMsg"):
                        msgs.append(f"{cmd_name}@s{server}=ok")
                        cmd_ok = True
                        break
                    last_err = f"GM {cmd_name} 执行失败 (attempt {attempt}/{max_retries}): {res}"
            except Exception as e:
                last_err = f"GM {cmd_name} 异常 (attempt {attempt}/{max_retries}): {e}"
            if attempt < max_retries:
                time.sleep(2 * attempt)
        if not cmd_ok:
            return False, last_err
    return True, ", ".join(msgs)


def _run_awm_round(
    awm: str,
    serial: str,
    ws_name: str,
    env_vars: dict[str, str],
    out_dir: pathlib.Path,
    record: bool,
) -> dict:
    """将干净的 staging 目录（仅 run_x3_nightly.sh + job.env）同步到 AWM 执行并 fetch 回本地。"""
    rec_id = None
    job_id = None
    fetched_dir = out_dir / "fetched"
    mp4_path = out_dir / "record.mp4"

    with tempfile.TemporaryDirectory(prefix=f"x3_awm_{serial[:8]}_") as stage_tmp:
        stage = pathlib.Path(stage_tmp)
        sh_bytes = WORKER_SCRIPT_TEMPLATE.read_bytes().replace(b"\r\n", b"\n")
        (stage / "run_x3_nightly.sh").write_bytes(sh_bytes)
        env_lines = [f'{k}="{v}"' for k, v in env_vars.items()]
        (stage / "job.env").write_bytes(("\n".join(env_lines) + "\n").encode("utf-8"))

        if record:
            rc_r, out_r, _ = run_cmd([awm, "device", "record", "start", serial], timeout=30)
            if rc_r == 0:
                m_id = re.search(r"([a-f0-9]{16,32})", out_r)
                if m_id:
                    rec_id = m_id.group(1)

        try:
            cmd = [
                awm, "run",
                "--workspace", ws_name,
                "--device", f"serial:{serial}",
                "--device-keep-apps",
                "--output", "out/**",
                "--", "sh", "run_x3_nightly.sh",
            ]
            rc, stdout, stderr = run_cmd(cmd, cwd=str(stage), timeout=900)
        finally:
            if record and rec_id:
                run_cmd([awm, "device", "record", "stop", serial], timeout=30)
                run_cmd([awm, "device", "record", "get", serial, rec_id, "--to", str(mp4_path)], timeout=180)

    # 查询最近 job_id 并 fetch 产物
    rc_j, out_j, _ = run_cmd([awm, "jobs", "--workspace", ws_name, "--limit", "1", "--json"], timeout=30)
    if rc_j == 0:
        try:
            jline = next((ln for ln in out_j.splitlines() if ln.strip().startswith("[")), out_j)
            jarr = json.loads(jline)
            if jarr:
                job_id = jarr[0].get("id")
        except Exception:
            pass

    if job_id:
        fetched_dir.mkdir(parents=True, exist_ok=True)
        run_cmd([awm, "fetch", job_id, "--to", str(fetched_dir)], timeout=180)

    # 本机二次脱敏复检所有文本日志
    for p in fetched_dir.rglob("*"):
        if p.is_file() and p.suffix.lower() in (".log", ".txt", ".json"):
            sanitize_file_in_place(p)

    meta = {}
    meta_file = fetched_dir / "out" / "meta.json"
    if meta_file.is_file():
        try:
            meta = json.loads(meta_file.read_text(encoding="utf-8"))
        except Exception:
            pass

    return {
        "rc": rc,
        "jobId": job_id,
        "recordId": rec_id,
        "mp4Path": str(mp4_path) if mp4_path.is_file() else None,
        "fetchedDir": str(fetched_dir),
        "meta": meta,
        "stdoutTail": stdout[-1500:],
        "stderrTail": stderr[-1000:],
    }


def execute_single_device(
    awm: str,
    dev: dict,
    args,
    apk_url: str,
    apk_cache_key: str,
    run_dir: pathlib.Path,
    owner: str,
) -> dict:
    serial = dev["serial"]
    dev_dir = run_dir / f"dev_{serial}"
    dev_dir.mkdir(parents=True, exist_ok=True)
    req_text = f"X3 夜间自动化({args.branch} -> {args.env} {args.server})"
    expected_ret = (now_shanghai() + timedelta(minutes=30)).strftime("%Y-%m-%d %H:%M+08:00")

    ok_lease, lease_msg = acquire_device_lease(serial, owner, req_text, expected_ret)
    if not ok_lease:
        return {
            "serial": serial,
            "model": dev.get("model"),
            "release": dev.get("release"),
            "grade": "FAIL",
            "reasons": [f"租约抢占保护中止: {lease_msg}"],
            "screenshots": [],
            "videoFrames": [],
            "summaryLog": "",
        }

    ended_job = None
    player_id = str(dev.get("beta330_playerId") or "")
    receipt_path = str(dev_dir / "receipt.json")
    reasons: list[str] = []
    info_notes: list[str] = []
    screenshots: list[dict] = []
    video_frames: list[str] = []
    summary_log = ""
    final_meta: dict = {}

    try:
        # 规则：同机连续失败最多 2 次即熔断停止
        round1 = None
        r1_dir_used: pathlib.Path | None = None
        for attempt in (1, 2):
            ws1 = f"x3-nightly-{now_shanghai().strftime('%m%d%H%M')}-{serial[:6]}-r1a{attempt}"
            r1_dir = dev_dir / f"round1_a{attempt}"
            env1 = {
                "TARGET_ENV": args.env,
                "TARGET_SERVER": str(args.server),
                "APK_URL": apk_url or "",
                "APK_CACHE_KEY": apk_cache_key,
                "SKIP_INSTALL": "0" if (apk_url and attempt == 1) else "1",
                "SIM_4X3": "1" if (args.sim_4x3 and player_id in KNOWN_FTE_SKIPPED_PLAYERS) else "0",
                "LANGS": args.langs or "",
                "RUN_ROUND": "round1",
            }
            round1 = _run_awm_round(awm, serial, ws1, env1, r1_dir, record=(args.record and player_id in KNOWN_FTE_SKIPPED_PLAYERS))
            r1_dir_used = r1_dir
            ended_job = round1.get("jobId") or ended_job
            final_meta = round1.get("meta") or {}
            if round1["rc"] == 0 and final_meta.get("login_ok") == 1:
                break
            reasons.append(f"Round1 第 {attempt} 次失败 (rc={round1['rc']}, job={round1.get('jobId')})")
            if attempt == 2:
                reasons.append("触发同机失败 2 次熔断，停止该设备后续执行")

        if final_meta.get("player_id"):
            player_id = str(final_meta["player_id"])

        raw_srv_id = str(final_meta.get("server_id") or "").strip()
        actual_server = int(raw_srv_id) if raw_srv_id.isdigit() else args.server

        active_round = round1
        # 若首次成功登录且未在已知跳过 FTE 列表内：
        # 1) 优先按 game.log 判 FTE（出现 QuarantineFTE 且 shouldRun=False 则直接认定已跳过 FTE，不再发 GM，直接进 Round2）
        # 2) 否则按实登服 actual_server 发跳 FTE GM（带 3 次网络重试）后进 Round2
        if round1 and round1["rc"] == 0 and final_meta.get("login_ok") == 1 and player_id and player_id not in KNOWN_FTE_SKIPPED_PLAYERS:
            fte_skipped_by_log, fte_log_line = detect_fte_skipped_from_logs(r1_dir_used) if r1_dir_used else (False, "")
            should_run_round2 = False
            if fte_skipped_by_log:
                info_notes.append(
                    f"日志检测到 QuarantineFTE shouldRun=False（playerId={player_id}, server={actual_server}），直接认定已跳过 FTE，不再发送跳 FTE GM"
                )
                if args.sim_4x3 or args.record:
                    should_run_round2 = True
            else:
                srv_note = f"实登服 {actual_server}（与目标服 {args.server} 不同）" if actual_server != args.server else f"服 {actual_server}"
                gm_ok, gm_msg = _try_skip_fte_gm(args.env, actual_server, player_id, max_retries=3)
                if gm_ok:
                    info_notes.append(f"新号 playerId={player_id} 已按{srv_note}通过 GM 自动跳过 FTE ({gm_msg})，进入 Round2")
                    should_run_round2 = True
                else:
                    reasons.append(f"新号 playerId={player_id} 按{srv_note}自动跳过 FTE 失败（可能停留在开场/检疫界面）: {gm_msg}")

            if should_run_round2:
                ws2 = f"x3-nightly-{now_shanghai().strftime('%m%d%H%M')}-{serial[:6]}-r2"
                r2_dir = dev_dir / "round2"
                env2 = {
                    "TARGET_ENV": args.env,
                    "TARGET_SERVER": str(actual_server),
                    "APK_URL": "",
                    "APK_CACHE_KEY": apk_cache_key,
                    "SKIP_INSTALL": "1",
                    "SIM_4X3": "1" if args.sim_4x3 else "0",
                    "LANGS": args.langs or "",
                    "RUN_ROUND": "round2",
                }
                round2 = _run_awm_round(awm, serial, ws2, env2, r2_dir, record=args.record)
                ended_job = round2.get("jobId") or ended_job
                if round2.get("meta"):
                    final_meta = round2["meta"]
                active_round = round2

        # 汇总截图、抽帧与日志（并分类真实异常 vs 已知无害噪点）
        log_files_for_classify: list[pathlib.Path] = []
        for rdir in sorted(dev_dir.glob("round*")):
            out_sub = rdir / "fetched" / "out"
            for png in sorted(out_sub.glob("*.png")):
                screenshots.append({"label": f"{rdir.name}/{png.name}", "path": str(png)})
            mp4 = rdir / "record.mp4"
            if mp4.is_file():
                frames = extract_video_frames(mp4, rdir / "frames")
                video_frames.extend(str(f) for f in frames)
            sfile = out_sub / "summary.txt"
            if sfile.is_file():
                summary_log = sfile.read_text(encoding="utf-8", errors="replace")
            gfile = out_sub / "game.log"
            if gfile.is_file():
                log_files_for_classify.append(gfile)
            elif sfile.is_file():
                log_files_for_classify.append(sfile)

        err_cls = classify_log_errors(
            log_files_for_classify,
            fallback_error_count=int(final_meta.get("error_lines_count") or 0),
        )
        actionable_err_cnt = err_cls["actionableErrorCount"]
        harmless_noise_cnt = err_cls["harmlessNoiseCount"]
        if harmless_noise_cnt > 0:
            cat_desc = "；".join(f"{k} ×{v}" for k, v in err_cls["harmlessCategories"].items())
            info_notes.append(f"脱敏日志中 {harmless_noise_cnt} 行命中已知无害噪点（已归类为 info，不触发整机异常告警）：{cat_desc}")

        # 评级判定：❌ 不通过 / ⚠️ 待确认 / ✅ 通过
        login_ok = final_meta.get("login_ok") == 1
        srv_ok = str(final_meta.get("server_id", "")) == str(args.server)
        if not login_ok or not screenshots:
            grade = "FAIL"
            reasons.append("未成功登录或未产出有效截图")
        elif not srv_ok or actionable_err_cnt > 0 or args.langs or any("跳过 FTE 失败" in r for r in reasons):
            grade = "WARN"
            if not srv_ok:
                reasons.append(f"实际登录服 {final_meta.get('server_id')} 与目标服 {args.server} 不一致")
            if actionable_err_cnt > 0:
                reasons.append(f"脱敏日志含 {actionable_err_cnt} 行有效 Exception/Error（已排除 {harmless_noise_cnt} 行已知无害噪点），请展开日志确认")
            if args.langs:
                reasons.append(f"多语 ({args.langs}) 需客户端支持 trick.json force_lang 或按机型提供切语坐标，当前标记待确认")
        else:
            grade = "PASS"
            reasons.append("装包/切换环境/冷启动登录/主界面原尺寸截屏全通，无有效业务日志报错")

        receipt = {
            "at": iso_now(),
            "serial": serial,
            "model": dev.get("model"),
            "jobId": ended_job,
            "playerId": player_id,
            "grade": grade,
            "reasons": reasons,
            "infoNotes": info_notes,
            "actionableErrorCount": actionable_err_cnt,
            "harmlessNoiseCount": harmless_noise_cnt,
            "meta": final_meta,
        }
        pathlib.Path(receipt_path).write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
        return {
            "serial": serial,
            "model": final_meta.get("model") or dev.get("model"),
            "release": final_meta.get("release") or dev.get("release"),
            "pkgVersion": final_meta.get("pkg_version", "?"),
            "playerId": player_id,
            "serverId": final_meta.get("server_id", "-"),
            "loginElapsedSec": final_meta.get("login_elapsed_sec", "-"),
            "errorLinesCount": err_cls["totalErrorLines"],
            "actionableErrorCount": actionable_err_cnt,
            "harmlessNoiseCount": harmless_noise_cnt,
            "jobId": ended_job,
            "grade": grade,
            "reasons": reasons,
            "infoNotes": info_notes,
            "screenshots": screenshots,
            "videoFrames": video_frames,
            "summaryLog": summary_log,
        }
    finally:
        release_device_lease(
            serial=serial,
            owner=owner,
            request_text=req_text,
            receipt=receipt_path,
            player_id=player_id or None,
            ended_job=ended_job,
        )


# ── 子命令 2: run（含 --dry-run）─────────────────────────────────────────────
def wait_until_schedule(hhmm: str, dry_run: bool) -> datetime:
    parts = hhmm.strip().split(":")
    if len(parts) != 2 or not all(p.isdigit() for p in parts):
        raise ValueError(f"--schedule-at 格式应为 HH:MM（如 01:30），收到: {hhmm}")
    h, m = int(parts[0]), int(parts[1])
    now = now_shanghai()
    target = now.replace(hour=h, minute=m, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    wait_sec = int((target - now).total_seconds())
    if dry_run:
        print(f"[DRY-RUN 调度] 将等待至 {target.strftime('%Y-%m-%d %H:%M:%S+08:00')}（约 {wait_sec // 60} 分钟后）开跑")
    else:
        print(f"[SCHEDULE] 当前 {now.strftime('%H:%M:%S')}，等待至 {target.strftime('%Y-%m-%d %H:%M:%S+08:00')}（{wait_sec}s）...", flush=True)
        time.sleep(max(0, wait_sec))
    return target


def select_devices_for_run(awm_info: dict, devices_arg: str, max_dev: int, effective_conc: int) -> list[dict]:
    avail = awm_info.get("recommendedDevices", [])
    if devices_arg.strip().lower() == "auto":
        return avail[:max(1, min(max_dev, len(avail)))]
    wanted = [s.strip() for s in devices_arg.split(",") if s.strip()]
    by_serial = {d["serial"]: d for d in avail}
    picked = []
    for s in wanted:
        if s in by_serial:
            picked.append(by_serial[s])
        else:
            picked.append({"serial": s, "model": "(显式指定)", "release": "?", "x3_installed": False, "beta330_playerId": None})
    return picked[:max_dev]


def cmd_run(args) -> int:
    run_ts = now_shanghai().strftime("%Y%m%d_%H%M%S")
    safe_branch = re.sub(r"[^A-Za-z0-9._-]+", "_", args.branch)
    out_dir = pathlib.Path(args.out_dir) if args.out_dir else (DEFAULT_OUT_ROOT / f"{run_ts}_{safe_branch}")
    report_path = out_dir / f"nightly_report_{safe_branch}_{run_ts[:8]}.html"

    sched_dt = wait_until_schedule(args.schedule_at, dry_run=args.dry_run) if args.schedule_at else now_shanghai()
    conc_limit = max_allowed_concurrency(sched_dt)
    effective_conc = min(args.max_devices, conc_limit)

    awm_info = probe_awm(worker=args.worker)
    git_info = probe_remote_branch(args.branch)
    selected_devs = select_devices_for_run(awm_info, args.devices, args.max_devices, effective_conc)

    # ── DRY-RUN：只读打印完整 5 阶段执行计划与精准命令，零写操作 ──
    if args.dry_run:
        print("=" * 78)
        print(f"X3 夜间自动化 5 阶段执行计划 [DRY-RUN 只读演练 · 零写操作]")
        print("=" * 78)
        print(f"分支 / SHA  : {args.branch} ({git_info.get('shortSha') or 'unknown'})")
        print(f"目标环境/服 : {args.env} / {args.server}")
        print(f"AWM Worker  : {args.worker} (当前可用非小米安卓机 {len(awm_info.get('recommendedDevices', []))} 台)")
        print(f"并发策略    : {'下班时段(≤2)' if is_off_hours(sched_dt) else '白天时段(≤1)'} -> 实际并发={effective_conc}，总挑选设备={len(selected_devs)} 台")
        print(f"输出目录    : {out_dir} (E 盘落盘，不占 C/D 盘)")
        print(f"HTML 报告   : {report_path} (单文件 Base64 自包含)")
        print()

        print("【阶段 1/5】Jenkins 出包 & OTA 真实 APK 直链解析")
        if args.apk_url:
            print(f"  - 复用外部 --apk-url，直接 HTTP HEAD 验证大小 >= 100 MiB: {args.apk_url}")
        elif args.build_num:
            print(f"  - 复用既有构建 #{args.build_num}:")
            print(f"    python -X utf8 {TEST_ENV_SKILL_SCRIPTS / 'jenkins_api.py'} check {JENKINS_JOB} --build {args.build_num}")
            print(f"    python -X utf8 {TEST_ENV_SKILL_SCRIPTS / 'jenkins_api.py'} ota {JENKINS_JOB} --build {args.build_num} --json")
        else:
            print(f"  - 触发构建 {JENKINS_JOB}（参数严格对齐 Jenkins API 真源）:")
            print(
                f"    python -X utf8 {TEST_ENV_SKILL_SCRIPTS / 'jenkins_api.py'} trigger {JENKINS_JOB} "
                f"--branch {args.branch} --env_build {args.env} --build_type script "
                f"--sync_dlc_to_svn true --channel gplay --developmentBuild false --enableSlimPackage false --json"
            )
            print(f"  - 轮询至 SUCCESS:")
            print(f"    python -X utf8 {TEST_ENV_SKILL_SCRIPTS / 'jenkins_api.py'} watch {JENKINS_JOB} --build <BUILD_NUM> --interval 60")
            print(f"  - 解析 OTA 页面链接 + 真实 APK 下载直链 + HTTP HEAD 校验 (>100 MiB):")
            print(f"    python -X utf8 {TEST_ENV_SKILL_SCRIPTS / 'jenkins_api.py'} ota {JENKINS_JOB} --build <BUILD_NUM> --json")
        print()

        print("【阶段 2/5】AWM 设备挑选 & 租约登记（try...finally 必释放）")
        print(f"  - 租约文件: {LEASE_FILE}")
        print(f"  - 自动排除 MIUI 机型: {len(awm_info.get('excludedMiui', []))} 台（避免 INSTALL_FAILED_USER_RESTRICTED）")
        if selected_devs:
            for d in selected_devs:
                print(f"  - 选中设备: {d['serial']} ({d.get('manufacturer', '')} {d.get('model', '')} Android {d.get('release', '?')}, x3_installed={d.get('x3_installed')}, pid={d.get('beta330_playerId')})")
        else:
            print("  - [WARN] 当前无 ready 设备，正式执行时将中止并报错")
        print("  - 借机仅局部改目标 serial 块 state=in_use；无论成败 finally 必还原 released 并追加 history 回执")
        print()

        print("【阶段 3/5】AWM 真机执行（APK 缓存在 $AWM_CACHE/x3_apks + 装包 + trick.json + FTE GM + 截屏/录屏 + 日志脱敏）")
        awm_bin = awm_info.get("awmExe") or "awm"
        for d in selected_devs[:2]:
            s = d["serial"]
            ws = f"x3-nightly-{run_ts.replace('_', '')[4:12]}-{s[:6]}-r1a1"
            if args.record:
                print(f"  - [{s}] 录屏开启: {awm_bin} device record start {s}")
            print(f"  - [{s}] 干净临时目录提交: {awm_bin} run --workspace {ws} --device serial:{s} --device-keep-apps --output 'out/**' -- sh run_x3_nightly.sh")
            print(f"    · APK 缓存: $AWM_CACHE/x3_apks/<build_or_sha>.apk (原子锁防并发重复拉 1.5GB)")
            print(f"    · 装包写配置: adb install -r -d -> trick.json={{\"env_name\":\"{args.env}\",\"enable_debug\":true}}")
            print(f"    · 冷启动登录: 轮询 CreateLoginReq 提取 playerId；若为新号，本机自动调 gm_execute.py 发 skipallguide + sirentrackingfinishnpc 1 后跑 Round2")
            print(f"    · 专项项: sim_4x3={args.sim_4x3}（带 trap 必恢复 wm size/density reset）, langs={args.langs or '(无)'}")
            print(f"    · 日志脱敏: sed 替换 JWT/refresh_token/access_token + 删除 raw.log + 反向 grep 门禁 (命中则 exit 99)")
            print(f"    · 熔断保护: 同机连续失败 2 次自动停；严禁 adb kill-server / adb reconnect")
            if args.record:
                print(f"  - [{s}] 录屏停拉: {awm_bin} device record stop {s} && {awm_bin} device record get {s} <rec_id> --to {out_dir / f'dev_{s}' / 'round2' / 'record.mp4'}")
        print()

        print("【阶段 4/5】awm fetch 回 E 盘 + 二次脱敏复检 + 本机 ffmpeg 抽帧")
        print(f"  - {awm_bin} fetch <job_id> --to {out_dir / 'dev_<serial>' / 'roundX' / 'fetched'}")
        print("  - 本机二次扫描所有 .log/.txt/.json 确保零 JWT 泄露")
        print(f"  - 本机 ffmpeg 抽帧（严禁在 AWM 上 encode）: ffmpeg -i record.mp4 -vf 'fps=1/10,scale=360:-1' -frames:v 10 frames/frame_%02d.png")
        print()

        print("【阶段 5/5】生成单文件 Base64 自包含 HTML 报告")
        print(f"  - 产物路径: {report_path}")
        print("  - 分级汇总: ❌ 不通过 / ⚠️ 待确认 / ✅ 通过")
        print("  - 内嵌断言: 100% data:image/...;base64 内嵌，零外链路径，零 JWT 残留")
        print()
        print(f"RESULT: {json.dumps({'dryRun': True, 'ok': True, 'branch': args.branch, 'commit': git_info.get('shortSha'), 'env': args.env, 'server': args.server, 'concurrency': effective_conc, 'selectedDevices': [d['serial'] for d in selected_devs], 'outDir': str(out_dir), 'reportPath': str(report_path)}, ensure_ascii=False)}")
        return 0

    # ── 正式执行 ──────────────────────────────────────────────────────────────
    awm = awm_info.get("awmExe")
    if not awm or not awm_info.get("authenticated") or awm_info.get("role") != "developer":
        print(f"[FATAL] AWM 登录态不满足 developer 要求: {awm_info.get('error')}", file=sys.stderr)
        return 1
    if not selected_devs:
        print("[FATAL] 没有可用的非小米安卓设备，中止执行", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)

    # Stage 1: 获取真实 APK 直链
    apk_url = args.apk_url or ""
    build_ref = "external-apk"
    apk_cache_key = f"sha_{git_info.get('shortSha') or run_ts}"

    if apk_url:
        h = jenkins_api.verify_apk_url_head(apk_url)
        if not h["headOk"]:
            print(f"[FATAL] --apk-url HEAD 校验失败: {h['error']}", file=sys.stderr)
            return 2
        apk_url = h["finalUrl"]
        apk_cache_key = f"url_{re.sub(r'[^A-Za-z0-9]+', '_', apk_url[-32:])}"
    else:
        build_num = args.build_num
        if not build_num:
            params = {
                "branch": args.branch,
                "env_build": args.env,
                "build_type": "script",
                "sync_dlc_to_svn": "true",
                "channel": "gplay",
                "developmentBuild": "false",
                "enableSlimPackage": "false",
            }
            build_num = jenkins_api.trigger_build(JENKINS_JOB, params)
            res_watch = jenkins_api.watch_build(JENKINS_JOB, build_num, interval=60)
            if res_watch != "SUCCESS":
                print(f"[FATAL] Jenkins 构建 #{build_num} 结果={res_watch}", file=sys.stderr)
                return 3
        else:
            st = jenkins_api.check_build(JENKINS_JOB, build_num)
            if st != "SUCCESS":
                print(f"[FATAL] Jenkins 构建 #{build_num} 状态非 SUCCESS ({st})", file=sys.stderr)
                return 3

        ota_res = jenkins_api.resolve_ota(JENKINS_JOB, build_num, ota_token_file=args.ota_token_file)
        if not ota_res.get("apkUrl") or not ota_res.get("headOk"):
            print(f"[FATAL] 无法解析有效 APK 直链: {ota_res.get('error')}", file=sys.stderr)
            return 4
        apk_url = ota_res["apkUrl"]
        build_ref = f"{JENKINS_JOB} #{build_num} (v{ota_res.get('version') or '?'})"
        apk_cache_key = f"b{build_num}_{safe_branch}"

    # Stage 2~4: 受控并发执行各设备（下班<=2 / 白天<=1）
    device_results: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=effective_conc) as pool:
        futs = [
            pool.submit(execute_single_device, awm, d, args, apk_url, apk_cache_key, out_dir, args.owner)
            for d in selected_devs
        ]
        for fut in concurrent.futures.as_completed(futs):
            device_results.append(fut.result())

    # Stage 5: 生成单文件 Base64 HTML 报告
    run_meta = {
        "branch": args.branch,
        "commitSha": git_info.get("shortSha") or "-",
        "env": args.env,
        "server": args.server,
        "buildRef": build_ref,
        "generatedAt": iso_now(),
    }
    generate_html_report(report_path, run_meta, device_results)

    summary = {
        "ok": all(d["grade"] != "FAIL" for d in device_results),
        "outDir": str(out_dir),
        "reportPath": str(report_path),
        "buildRef": build_ref,
        "devices": [{"serial": d["serial"], "grade": d["grade"], "playerId": d.get("playerId")} for d in device_results],
    }
    print(f"\n[DONE] HTML 报告已生成: {report_path}")
    print(f"RESULT: {json.dumps(summary, ensure_ascii=False)}")
    return 0 if summary["ok"] else 5


# ── 子命令 3: rebuild-report（基于已有落盘目录重建报告，不重跑真机）────────────
def _parse_existing_report_meta(existing_html: pathlib.Path) -> dict:
    meta: dict = {}
    if not existing_html.is_file():
        return meta
    try:
        head = existing_html.read_text(encoding="utf-8", errors="replace")[:4000]
    except Exception:
        return meta
    m_br = re.search(r"分支:\s*<b>([^<]+)</b>\s*\(([^)]+)\)", head)
    if m_br:
        meta["branch"] = html_lib.unescape(m_br.group(1).strip())
        meta["commitSha"] = html_lib.unescape(m_br.group(2).strip())
    m_env = re.search(r"环境/服:\s*<b>([^/]+?)\s*/\s*([^<]+?)</b>", head)
    if m_env:
        meta["env"] = html_lib.unescape(m_env.group(1).strip())
        meta["server"] = html_lib.unescape(m_env.group(2).strip())
    m_jk = re.search(r"Jenkins:\s*<b>([^<]+)</b>", head)
    if m_jk:
        meta["buildRef"] = html_lib.unescape(m_jk.group(1).strip())
    return meta


def rebuild_report_from_run_dir(
    run_dir: pathlib.Path,
    report_path: pathlib.Path | None = None,
    branch: str = "",
    commit_sha: str = "",
    env: str = "",
    server: str = "",
    build_ref: str = "",
) -> pathlib.Path:
    """从已有产物目录重建单文件 Base64 HTML 报告（不重跑真机），自动复用最新无害日志归类与图片强校验。"""
    if not run_dir.is_dir():
        raise FileNotFoundError(f"产物目录不存在: {run_dir}")

    existing_htmls = sorted(run_dir.glob("nightly_report_*.html"))
    if report_path is None:
        report_path = existing_htmls[0] if existing_htmls else (run_dir / f"nightly_report_{run_dir.name}.html")

    parsed_meta = _parse_existing_report_meta(report_path)
    device_results: list[dict] = []

    for dev_dir in sorted(run_dir.glob("dev_*")):
        if not dev_dir.is_dir():
            continue
        receipt = {}
        receipt_file = dev_dir / "receipt.json"
        if receipt_file.is_file():
            try:
                receipt = json.loads(receipt_file.read_text(encoding="utf-8", errors="replace"))
            except Exception:
                receipt = {}

        screenshots: list[dict] = []
        video_frames: list[str] = []
        log_files: list[pathlib.Path] = []
        summary_log = ""
        final_meta: dict = dict(receipt.get("meta") or {})
        fte_skipped_by_log = False

        for rdir in sorted(dev_dir.glob("round*")):
            out_sub = rdir / "fetched" / "out"
            mfile = out_sub / "meta.json"
            if mfile.is_file():
                try:
                    final_meta.update(json.loads(mfile.read_text(encoding="utf-8", errors="replace")))
                except Exception:
                    pass
            for png in sorted(out_sub.glob("*.png")):
                screenshots.append({"label": f"{rdir.name}/{png.name}", "path": str(png)})
            frames_dir = rdir / "frames"
            if frames_dir.is_dir():
                video_frames.extend(str(f) for f in sorted(frames_dir.glob("frame_*.png")))
            sfile = out_sub / "summary.txt"
            if sfile.is_file():
                summary_log = sfile.read_text(encoding="utf-8", errors="replace")
            gfile = out_sub / "game.log"
            if gfile.is_file():
                log_files.append(gfile)
            elif sfile.is_file():
                log_files.append(sfile)
            skipped, _ = detect_fte_skipped_from_logs(rdir)
            if skipped:
                fte_skipped_by_log = True

        serial = str(final_meta.get("serial") or receipt.get("serial") or dev_dir.name.removeprefix("dev_"))
        target_srv = str(server or parsed_meta.get("server") or final_meta.get("target_server") or "")
        actual_srv = str(final_meta.get("server_id") or "")
        player_id = str(final_meta.get("player_id") or receipt.get("playerId") or "")

        err_cls = classify_log_errors(
            log_files,
            fallback_error_count=int(final_meta.get("error_lines_count") or 0),
        )
        actionable_err_cnt = err_cls["actionableErrorCount"]
        harmless_noise_cnt = err_cls["harmlessNoiseCount"]

        info_notes: list[str] = []
        if fte_skipped_by_log:
            info_notes.append(
                f"日志检测到 QuarantineFTE shouldRun=False（playerId={player_id}, server={actual_srv or '-'}），该号实已跳过 FTE，无需发送跳 FTE GM"
            )
        if harmless_noise_cnt > 0:
            cat_desc = "；".join(f"{k} ×{v}" for k, v in err_cls["harmlessCategories"].items())
            info_notes.append(f"脱敏日志中 {harmless_noise_cnt} 行命中已知无害噪点（已归类为 info，不触发整机异常告警）：{cat_desc}")

        reasons: list[str] = []
        # 保留历史 receipt 中非「无害日志噪点」且未被「日志判 FTE 已跳过」消解的原始原因
        for orig_r in receipt.get("reasons") or []:
            if "Exception/Error，请展开日志确认" in orig_r and actionable_err_cnt == 0:
                continue
            if "自动跳过 FTE 失败" in orig_r and fte_skipped_by_log:
                info_notes.append(f"历史试跑注记（已由日志判 FTE 逻辑消除）：{orig_r}")
                continue
            if "实际登录服" in orig_r and "不一致" in orig_r:
                continue
            reasons.append(orig_r)

        login_ok = final_meta.get("login_ok") == 1
        srv_ok = (not target_srv) or (actual_srv == target_srv)
        if not login_ok or not screenshots:
            grade = "FAIL"
            if "未成功登录或未产出有效截图" not in reasons:
                reasons.append("未成功登录或未产出有效截图")
        elif not srv_ok or actionable_err_cnt > 0 or any("跳过 FTE 失败" in r for r in reasons):
            grade = "WARN"
            if not srv_ok:
                reasons.append(f"实际登录服 {actual_srv or '-'} 与目标服 {target_srv} 不一致")
            if actionable_err_cnt > 0:
                reasons.append(f"脱敏日志含 {actionable_err_cnt} 行有效 Exception/Error（已排除 {harmless_noise_cnt} 行已知无害噪点），请展开日志确认")
        else:
            grade = "PASS"
            if not reasons:
                reasons.append("装包/切换环境/冷启动登录/主界面原尺寸截屏全通，无有效业务日志报错")

        device_results.append({
            "serial": serial,
            "model": final_meta.get("model") or receipt.get("model") or "Unknown",
            "release": final_meta.get("release", "?"),
            "pkgVersion": final_meta.get("pkg_version", "?"),
            "playerId": player_id or "-",
            "serverId": actual_srv or "-",
            "loginElapsedSec": final_meta.get("login_elapsed_sec", "-"),
            "errorLinesCount": err_cls["totalErrorLines"],
            "actionableErrorCount": actionable_err_cnt,
            "harmlessNoiseCount": harmless_noise_cnt,
            "jobId": receipt.get("jobId", "-"),
            "grade": grade,
            "reasons": reasons,
            "infoNotes": info_notes,
            "screenshots": screenshots,
            "videoFrames": video_frames,
            "summaryLog": summary_log,
        })

    if not device_results:
        raise RuntimeError(f"在 {run_dir} 下未发现任何 dev_* 设备产物目录")

    inferred_env = env or parsed_meta.get("env") or str(device_results[0].get("target_env") or "beta")
    inferred_server = server or parsed_meta.get("server") or "330"
    inferred_branch = branch or parsed_meta.get("branch") or run_dir.name.split("_")[-1]
    run_meta = {
        "branch": inferred_branch,
        "commitSha": commit_sha or parsed_meta.get("commitSha") or "-",
        "env": inferred_env,
        "server": inferred_server,
        "buildRef": build_ref or parsed_meta.get("buildRef") or "-",
        "generatedAt": iso_now(),
    }
    return generate_html_report(report_path, run_meta, device_results)


def cmd_rebuild_report(args) -> int:
    run_dir = pathlib.Path(args.run_dir)
    out_html = pathlib.Path(args.output) if args.output else None
    report_path = rebuild_report_from_run_dir(
        run_dir=run_dir,
        report_path=out_html,
        branch=args.branch,
        commit_sha=args.commit_sha,
        env=args.env,
        server=str(args.server) if args.server else "",
        build_ref=args.build_ref,
    )
    doc = report_path.read_text(encoding="utf-8")
    check = verify_html_report_integrity(doc)
    print(f"[DONE] 已重建并验真 HTML 报告: {report_path}")
    print(f"VERIFY: {json.dumps(check, ensure_ascii=False)}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="X3 夜间 Jenkins 打包 + AWM 真机自动化编排器")
    sub = ap.add_subparsers(dest="cmd", required=True)

    pf = sub.add_parser("preflight", help="纯只读全项预检（绝不触碰共享资源）")
    pf.add_argument("--branch", default="dev_festival", help="目标客户端 Git 分支（默认 dev_festival）")
    pf.add_argument("--env", choices=("dev", "beta"), default="beta", help="目标环境（默认 beta）")
    pf.add_argument("--server", type=int, default=330, help="目标服务器 ID（默认 330）")
    pf.add_argument("--worker", default="mac13", help="AWM 宿主 worker（默认 mac13）")
    pf.add_argument("--ota-token-file", default="", help="OTA token 文件路径（可选，默认读 OTA_TOKEN / ~/.ota-token）")

    rn = sub.add_parser("run", help="执行 5 阶段全流程（支持 --dry-run 演练与 --schedule-at 定时）")
    rn.add_argument("--branch", default="dev_festival", help="客户端分支名")
    rn.add_argument("--env", choices=("dev", "beta"), default="beta", help="游戏环境")
    rn.add_argument("--server", type=int, default=330, help="目标服务器 ID")
    rn.add_argument("--worker", default="mac13", help="AWM 宿主 worker（默认 mac13）")
    src = rn.add_mutually_exclusive_group()
    src.add_argument("--apk-url", default="", help="直接传入已验证的 APK 直链（跳过 Jenkins 打包与 OTA 解析）")
    src.add_argument("--build-num", type=int, default=0, help="复用已有 Jenkins 构建号（跳过触发）")
    rn.add_argument("--devices", default="auto", help="auto 或逗号分隔的设备 serial 列表")
    rn.add_argument("--max-devices", type=int, default=2, help="最多调度设备数（受下班<=2/白天<=1 并发守卫约束）")
    rn.add_argument("--langs", default="", help="可选多语列表，如 cn,ru,de,th")
    rn.add_argument("--sim-4x3", action="store_true", help="开启 4:3 分辨率模拟截屏（带 trap 自动恢复）")
    rn.add_argument("--record", action="store_true", help="开启 AWM 真机连续录屏并本机 ffmpeg 抽帧")
    rn.add_argument("--out-dir", default="", help="产物落盘目录（默认 E:\\KB_录屏过程稿_fromD\\nightly_awm\\<日期>_<分支>）")
    rn.add_argument("--owner", default="X3夜间自动化(x3_nightly_build_and_awm)", help="租约登记 owner 标识")
    rn.add_argument("--ota-token-file", default="", help="OTA token 文件路径")
    rn.add_argument("--schedule-at", default="", help="定时开跑时间 HH:MM（北京时间，如 01:30）")
    rn.add_argument("--dry-run", action="store_true", help="只读演练，打印完整 5 阶段计划与命令，不做任何写操作")

    rb = sub.add_parser("rebuild-report", help="从已有产物目录重建单文件 Base64 HTML 报告（不重跑真机）")
    rb.add_argument("--run-dir", required=True, help="已有落盘目录（包含 dev_* 子目录）")
    rb.add_argument("--output", default="", help="输出 HTML 路径（默认覆写该目录下既有 nightly_report_*.html）")
    rb.add_argument("--branch", default="", help="覆盖分支名（默认沿用旧报告元信息）")
    rb.add_argument("--commit-sha", default="", help="覆盖提交 SHA（默认沿用旧报告元信息）")
    rb.add_argument("--env", default="", help="覆盖环境名（默认沿用旧报告元信息）")
    rb.add_argument("--server", type=int, default=0, help="覆盖目标服号（默认沿用旧报告元信息）")
    rb.add_argument("--build-ref", default="", help="覆盖 Jenkins 构建信息（默认沿用旧报告元信息）")

    args = ap.parse_args()
    if args.cmd == "preflight":
        return cmd_preflight(args)
    if args.cmd == "run":
        return cmd_run(args)
    if args.cmd == "rebuild-report":
        return cmd_rebuild_report(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
