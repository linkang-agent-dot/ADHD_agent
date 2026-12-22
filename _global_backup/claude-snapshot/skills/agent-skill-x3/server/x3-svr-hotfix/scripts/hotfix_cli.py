"""x3 服务器热更 CLI(gold/beta/dev 全流程,非交互,Windows/Linux 通用)。

子命令(按流程顺序):
  check-env      环境自检(PASS / DEGRADED / missing)
  refresh-kadmin-token  专用 profile 浏览器 + CDP 续期 X3_KADMIN_WEB_TOKEN
  state          查看本环境流程进度 + 全服门禁预演("现在能不能全服")
  apps           查询环境内运行中应用 + 目标服同主机影响面
  build-info     查最近服务器镜像构建记录(commitId 锚点,时间为 UTC)
  build          镜像构建冻结:status / freeze(关 kadmin 自动触发 + 等在途构建 + 确认成功)/ thaw  ⚠ 需 --apply
  c-prev         推导 C_prev / MAIN_BASE(部署时刻 → 当时已完成的 success 构建 + 部署后全服热更)
  plan           登记 Step 1 改动范围(门禁基准 + 表级生效校验基准;--amend-tables 补登记)
  release        提交 x3-hotupdate-flow 释放热更产物(默认 dry-run,--apply 真提交并内联等 success)
  release-status 轮询释放工作流执行状态
  oops-recent / oops-cmd / oops-recap  从 oops 核释放实际执行参数与逐主机 PLAY RECAP(铁律 7)
  task-log       kadmin 任务日志(Step 3 路径 A:--grep "md5-info" 取构建期 script_md5)
  last-md5       Step 3 路径 B:上一次经 Loki 确认真生效的 script_md5
  probe-md5      Step 3 路径 C:错误 md5 探测主机侧真实 script_md5
  parse-notify   解析钉钉「Kadmin代码Md5」通知(仅交叉验证)
  canary         试水服活跃度选服 / 校验
  reload         通过 igame 网关提交 ReloadGameServer GM(单服/全服,带门禁)并判派发;--service Center/Map/Kvk 默认 dry-run,--apply 才提交
  verify-svc     Center/Map/Kvk reload 核验(单服序列 / Map 全服覆盖率 / KVK 901~905),只写 state.<env>.svc.<Type>
  verify         Loki 日志断言单服 reload 结果 + 表级生效校验
  observe-gate   观察期哨兵(第 1/5/10 分钟;含玩家初始化异常硬检 + 观察期新号覆盖)
  newplayer-check 新号建号体检:窗口内各服新号注册 vs InitFromData error(试水/全服后/收尾抽查)
  verify-all     全服覆盖率 + 表级生效 + 失败扫描(--accept 证据化豁免假阳性)
  note-reload    登记工具外的单服 reload(人工试服),c-prev 据此解释对不上 plan 历史的 md5
  watch-errors   单次报错快照(收尾抽查)

网络说明:所有 HTTP 走 curl 子进程 —— 本机 Python 直连 kadmin-api.a3games.com
会 getaddrinfo 失败(实测),curl 正常。
"""

import argparse
import base64
import datetime
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

# Windows 控制台默认 GBK:输出 ⚠/✗/⛔ 这类符号会 UnicodeEncodeError 直接崩掉整条命令,
# 中文也会被按 GBK 编码、调用方按 UTF-8 解码而变乱码。统一强制 UTF-8。
# line_buffering:stdout 接管道/文件(agent 后台跑)时默认块缓冲,c-prev 等长命令跑完前输出文件一直为空,像卡死。
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        except Exception:
            pass


# ---------------- .env 加载(仓库根共享,init.py 生成/维护) ----------------
# skill 通过软链装到 ~/.claude/skills/ 时,__file__ 仍在原目录(软链目标),
# 向上找到 agent_skill_x3 仓库根(以有 init.py 为标志)
def _find_repo_root(start):
    p = Path(start).resolve()
    for parent in [p, *p.parents]:
        if (parent / "init.py").is_file() and (parent / "SKILL.md").is_file():
            return parent
    return None


REPO_ROOT = _find_repo_root(__file__)
ENV_FILE = REPO_ROOT / ".env" if REPO_ROOT else None


def _load_dotenv():
    """把仓库根 .env 里的键值加载到 os.environ(不覆盖已存在的环境变量)。"""
    if not ENV_FILE or not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k, v = k.strip(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
            v = v[1:-1]
        os.environ.setdefault(k, v)


_load_dotenv()

# 构建冻结与 x3-svr-deploy 共用一份实现和一份记录:kadmin 自动触发开关全局只有一个,
# 各记各的就会在对方部署 / 热更进行中把开关打开
sys.path.append(str(Path(__file__).resolve().parents[2] / "x3-svr-deploy" / "scripts"))
import build_gate as BG  # noqa: E402

BG.bind(sys.modules[__name__], tool="hotfix", job="热更", after_freeze=(
    "之后 release 提交前会核对 master 仍是这次构建;verify-all PASS(定向热更为 observe-gate PASS)后"
    "自动恢复触发,并补触发冻结期间被拦的构建",
    "▶ plan --head 用上面这个 commit;它不是 Step 1 给用户确认的 C_new 时,多出的提交先向用户补确认",
    "▶ 放弃本轮或改走发版:build thaw --env {env} --apply",
), latest_must_succeed=False)


# ---------------- kadmin 常量(内置默认;.env 里 X3_KADMIN_KEY_* 可覆盖) ----------------


def _ka_key(env, default):
    return os.environ.get(f"X3_KADMIN_KEY_{env.upper()}") or default


KA_CONF = {
    "dev": {
        "host": "https://api-kadmin-inner.tap4fun.com",
        "access_key": _ka_key("dev", "76f13089-3318-11f1-8ffb-0242ac1f0003"),
    },
    "beta": {
        "host": "https://api-kadmin-beta.tap4fun.com",
        "access_key": _ka_key("beta", "d5ba1c1a-6948-11f1-ac6a-0242ac130002"),
    },
    "gold": {
        "host": "https://kadmin-api.a3games.com",
        "access_key": _ka_key("gold", "7d76cef8-4b62-11f0-8f42-0242ac130003"),
    },
}
# 工作流一律提交到 dev inner(ka_lib.get_ka_host_and_access_key 强制 dev)
WF_SUBMIT_ENV = "dev"
WORKFLOW_NAME = "x3-hotupdate-flow"
RELEASE_TASK = {
    "taskName": "release_hotfix_files",
    "imageType": 1,
    "privateImageTag": "hotupdate",
}
BUILD_WORKFLOW_RELEASE = "Dockerfile-构建服务器镜像-Release"

SERVER_TYPES = ["PlayService", "MapService", "CenterService", "KvkMapService"]
# reload --service:名字 → (GM 指令名, 服务类型)。依据 references/multi-service.md
SVC_RELOAD = {
    "Play": ("ReloadGameServer", "PlayService"),
    "Center": ("ReloadCenterServer", "CenterService"),
    "Map": ("ReloadMapServer", "MapService"),
    "Kvk": ("ReloadKvkServer", "KvkMapService"),  # 发给 Center 61,由它经 MQ 转发给 KVK
}
SVC_LOKI_MODULE = {"KvkMapService": "MapService"}  # KVK 跑的是 Map 进程,Loki module 仍是 MapService
CENTER_SERVER_ID = "61"
KVK_SERVER_IDS = ("901", "902", "903", "904", "905")  # multi-service.md:KVK 不在 Map allServer 范围内,单列

IGAME_GATEWAY = {
    "dev": "https://ms-inner-gateway-dev.tap4fun.com",
    "beta": "https://ms-inner-gateway-qa.tap4fun.com",
    # gold 走外网 gateway(webgw-cn)。内网 ms-inner-gateway 对 bi-web SSO 签发的 token 会 401,
    # 外网 gateway 与 igame 前端 axios 一致(2026-07-16 实测)。
    "gold": "https://webgw-cn.tap4fun.com",
}

LOKI = {
    # igame env -> loki 配置;beta 与 gold(prod) 共用 endpoint,靠 env 标签区分
    "dev": {
        "addr": "https://loki-query-cn.tap4fun.com",
        "org": "1090:x3:9a0d24f0",
        "env_label": "dev",
    },
    "beta": {
        "addr": "http://47.254.84.111:3100",
        "org": "1090-x3-9a0d24f0",
        "env_label": "beta",
    },
    "gold": {
        "addr": "http://47.254.84.111:3100",
        "org": "1090-x3-9a0d24f0",
        "env_label": "prod",
    },
}

# oops 平台:release 实际在此执行(kadmin 只做转发),提供 workflow list/get + playbook ansible 逐主机日志
OOPS_HOST = "https://oops.tap4fun.com"

# ---------------- 运行状态(跨子命令的流程门禁依据) ----------------
# 背景(2026-08-14 gold 实测,Loki 复盘):当天 4 轮热更里有两处步骤错位 ——
#   ① 10:43:24 试水 2480 → 10:48:15 全服,间隔仅 4分51秒,10 分钟观察期根本没跑完;
#   ② 13:22 全服跑完(123 服 tables=1)后,13:28 又发了一次全服(125 服 tables=0),重复 STW。
# 根因:各子命令之间没有任何共享状态,"先释放 → 再试水 → 观察够 → 才全服"的顺序只写在
# SKILL.md 里,靠 agent 自觉;上下文一长/被打断就跳步,工具层拦不住。
# 故引入本状态文件:每一步把结果落盘,后一步开跑前先核前一步,不满足直接 exit 4 拒绝执行。
STATE_FILE = (
    (REPO_ROOT / ".x3_hotfix_state.json")
    if REPO_ROOT
    else Path.home() / ".x3_hotfix_state.json"
)

OBSERVE_MIN_SECONDS = (
    600  # 试水 reload → 全服 reload 的最小间隔(灰度铁律:1/5/10 三检查点)
)
ALLSERVER_COOLDOWN = 1800  # 同 env 同 md5 两次全服 reload 的最小间隔(防重复全服)
# igame page 级 status(2026-10-10 gold 近 500 条实测):4=全部成功 5=失败(全服因审核服拒收恒为 5)
# 6=部分子命令失败(gm 5468,193/194 成功) 2=未派发(detail executeTime=0)。detail 的 contents[].status
# 执行后是 bool、未派发是 None、全服派发中可能是 7 —— 派发判据以 executeTime 和 Loki 为准。
GM_DISPATCHED_STATUS = (4, 5, 6)
GATE_EXIT = 4  # 门禁拒绝的退出码(区别于 2=校验失败、3=挂审批)
FATAL_EXIT = 5  # 外部依赖(curl/Loki/kadmin)重试后仍失败
LOKI_RETRY_DELAYS = (3, 6, 12)
# 审核服:GM 主动拒绝 reload("ios audit server can not reload"),全服必然缺席。
# 9998=Play 审核服,9999=Map 审核服(multi-service.md)。.env 可用 X3_AUDIT_SERVERS_GOLD=9998,xxxx 覆盖。
AUDIT_SERVERS_DEFAULT = {"gold": "9998,9999", "beta": "", "dev": ""}
ALLSERVER_SETTLE_SECONDS = 600  # 全服逐批派发约 12 服/分钟,118 服实测 581s 跑完
ALLSERVER_SETTLE_MAX = 900

# 配置表在仓库里的根目录(git diff 路径 → 日志里 ReloadAllLoadedCfgByFilenames 的相对名)
CONFIG_PREFIX = "client/Assets/Res/Config/ProtoGen/"
HOTFIX_DIRS = [
    "server/GameServer.Hotfix",
    "server/MapServer.Hotfix",
    "server/CenterServer.Hotfix",
    "client/Assets/Scripts/CSSharedHotfix",
]
MAINLINE_DIRS = [
    "server/GameServer",
    "server/MapServer",
    "server/CenterServer",
    "server/ServerCommon",
    "server/Libs",
    "client/Assets/Scripts/CSShared",
]


def load_state():
    if not STATE_FILE.exists():
        return {}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except ValueError as e:
        # 返回 {} 会让下一次写入把全部门禁记录覆盖掉,等于门禁失忆
        raise RuntimeError(
            f"状态文件 {STATE_FILE} 解析失败({e}):先人工查看/备份再决定是否删除,不要直接重跑"
        )


def save_state(st):
    # 先写临时文件再原子替换:后台 observe-gate 与前台命令交错时,读方不会读到半截 JSON
    tmp = STATE_FILE.with_name(STATE_FILE.name + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, STATE_FILE)


def state_put(env, key, value):
    """把某一步的结果落盘到 <env>.<key>。"""
    st = load_state()
    st.setdefault(env, {})[key] = value
    save_state(st)
    return st


def state_get(env, key):
    return (load_state().get(env) or {}).get(key)


# Center/Map/Kvk 的记录放 <env>.svc.<ServiceType>.<key>,不碰 Play 的 release/canary_reload/verify 等
# (隐患 #30:同名 key 单份,非 Play 的 release 会把 Play 的覆盖掉,全服门禁对不上)。新一轮 plan 一并清掉。
def _svc_get(env, typ, key):
    return ((((load_state().get(env) or {}).get("svc") or {}).get(typ)) or {}).get(key)


def _svc_put(env, typ, key, value):
    st = load_state()
    st.setdefault(env, {}).setdefault("svc", {}).setdefault(typ, {})[key] = value
    save_state(st)


def _rel_get(env, typ="PlayService"):
    return state_get(env, "release") if typ == "PlayService" else _svc_get(env, typ, "release")


def _rel_put(env, typ, rec):
    if typ == "PlayService":
        state_put(env, "release", rec)
    else:
        _svc_put(env, typ, "release", rec)


def _dur(a, b):
    """两 epoch 间的耗时。收尾复盘看"时间花在哪一步"用;缺失 / 倒序返回 '-'。"""
    lo, hi = int(a or 0), int(b or 0)
    if not lo or not hi or hi < lo:
        return "-"
    d = hi - lo
    return f"{d // 60}分{d % 60}秒" if d >= 60 else f"{d}秒"


def _ago(ts):
    if not ts:
        return "从未"
    d = int(time.time()) - int(ts)
    if d < 90:
        return f"{d}秒前"
    if d < 5400:
        return f"{d // 60}分{d % 60}秒前"
    return f"{d // 3600}小时{(d % 3600) // 60}分前"


def gate_die(title, reasons, hints, forceable=True):
    """流程门禁拒绝:打印缺了哪一步、该怎么补,exit GATE_EXIT。"""
    print(f"\n⛔ 流程门禁拒绝:{title}")
    for r in reasons:
        print(f"   ✗ {r}")
    if hints:
        print("   ▶ 正确做法:")
        for h in hints:
            print(f"     - {h}")
    if forceable:
        print(
            '   ▶ 确因特殊情况要越过(需向用户说明理由并获同意):加 --force --force-reason "<理由>"'
        )
    sys.exit(GATE_EXIT)


def _force_ok(args, what):
    """--force 逃生口:必须同时给 --force-reason,并留痕到 state。"""
    if not getattr(args, "force", False):
        return False
    reason = (getattr(args, "force_reason", "") or "").strip()
    if not reason:
        die(
            '--force 必须同时提供 --force-reason "<越过门禁的理由>"(会记入状态文件备查)'
        )
    print(f"⚠⚠ 已用 --force 越过门禁:{what}\n   理由:{reason}")
    st = load_state()
    st.setdefault("_force_log", []).append(
        {"ts": int(time.time()), "what": what, "reason": reason}
    )
    save_state(st)
    return True


# ---------------- plan(Step 1 结论登记,后续所有门禁与生效校验的基准) ----------------


# 缺席确认 key 规范:check-env 的降级缺席 key 是 X3_KADMIN_WEB_TOKEN / X3_OOPS_COOKIE / wss。
# --degraded-ack 接受大小写不限、X3_ 前缀可省的别名(OOPS_COOKIE / KADMIN_WEB_TOKEN / WSS),
# 一律存规范形;未知 key 直接 die,避免审计留痕与 check-env 对不上。
DEGRADED_ACK_ALIASES = {
    "X3_KADMIN_WEB_TOKEN": "X3_KADMIN_WEB_TOKEN",
    "KADMIN_WEB_TOKEN": "X3_KADMIN_WEB_TOKEN",
    "X3_OOPS_COOKIE": "X3_OOPS_COOKIE",
    "OOPS_COOKIE": "X3_OOPS_COOKIE",
    "WSS": "wss",
    "X3_WSS": "wss",
}


def _normalize_degraded_ack(raw):
    out = []
    for t in (raw or "").split(","):
        t = t.strip()
        if not t:
            continue
        canon = DEGRADED_ACK_ALIASES.get(t.upper())
        if canon is None:
            die(
                f"--degraded-ack 未知 key {t!r} —— 仅允许 X3_KADMIN_WEB_TOKEN / "
                "X3_OOPS_COOKIE / wss(大小写不限,X3_ 前缀可省)"
            )
        if canon not in out:
            out.append(canon)
    return out


def _git(repo, *a):
    r = subprocess.run(
        ["git", "-C", str(repo), *a],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if r.returncode != 0:
        die(f"git {' '.join(a)} 失败:{(r.stderr or '')[:300]}")
    return r.stdout


def _plan_amend(args):
    """范围变更再确认后的补登记:只并入表清单,不动 plan.ts / release / 试水 / 观察记录。
    重跑 plan 会清空整轮进度(试水、观察期都要重来),而偏差往往在试水 verify 才暴露。"""
    reason = (getattr(args, "amend_reason", "") or "").strip()
    if not reason:
        die('--amend-tables 必须同时给 --amend-reason "<用户确认的内容>"(会记入 plan.amends)')
    st = load_state()
    env_st = st.get(args.env) or {}
    plan = env_st.get("plan")
    if not plan:
        die("本环境没有 plan,无从补登记 —— 先跑 plan 登记本轮改动范围")
    alls = env_st.get("allserver")
    if alls and int(alls.get("ts") or 0) >= int(plan.get("ts") or 0):
        die("本轮已做过全服 reload,补登记改变不了已上线的范围 —— 按新一轮热更重新 plan")
    add = sorted({t.strip() for t in args.amend_tables.split(",") if t.strip()})
    new = [t for t in add if t not in (plan.get("tables") or [])]
    plan["tables"] = sorted(set(plan.get("tables") or []) | set(add))
    plan.setdefault("amends", []).append({"ts": int(time.time()), "tables": new, "reason": reason})
    env_st["plan"] = plan
    st[args.env] = env_st
    save_state(st)
    print(f"=== plan 已补登记({args.env},本轮进度保留) ===")
    print(f"  新增 {len(new)} 张:{','.join(new) or '(均已在清单内)'};现共 {len(plan['tables'])} 张")
    print(f"  理由:{reason}")
    can = env_st.get("canary_reload") or {}
    if can:
        print(
            f"  ▶ 重跑试水 verify:verify --env {args.env} --server {can.get('server')} "
            f"--md5 {can.get('md5')} --reload-epoch {can.get('epoch')}"
        )


ROUND_HISTORY_MAX = 5  # 每个 env 保留的旧轮摘要数


def _archive_round(st, env, old):
    """新 plan 清空 <env> 前,把旧轮摘要存进顶层 _round_history。
    2026-10-16:上一轮 ABORT 后重新 plan,ABORT 原因和 verify 警告都被覆盖,只能翻对话记录。"""
    if not old.get("plan"):
        return
    plan, obs = old.get("plan") or {}, old.get("observe") or {}
    rec = {
        "env": env,
        "archived_ts": int(time.time()),
        "plan_ts": plan.get("ts"),
        "base": plan.get("base"),
        "head": plan.get("head"),
        "tables_n": len(plan.get("tables") or []),
        "release": {k: (old.get("release") or {}).get(k) for k in ("ts", "status", "servers", "image_commit")},
        "canary_reload": {k: (old.get("canary_reload") or {}).get(k) for k in ("epoch", "server", "md5")},
        "verify": {k: (old.get("verify") or {}).get(k) for k in ("result", "effect", "tables", "unload")},
        "observe": {k: obs.get(k) for k in ("result", "max_checkpoint", "hits", "infra_n", "business_n")},
        "allserver": old.get("allserver"),
        "verify_all": old.get("verify_all"),
        "verify_all_accept": old.get("verify_all_accept"),
    }
    hist = st.setdefault("_round_history", [])
    hist.append(rec)
    mine = [r for r in hist if r.get("env") == env][-ROUND_HISTORY_MAX:]
    st["_round_history"] = [r for r in hist if r.get("env") != env] + mine


def cmd_plan(args):
    """登记本次热更的改动范围(Step 1 结论)。

    作用有二:
      ① 给后续 release/reload 做门禁基准(release 必须发生在 plan 之后,否则是上一轮的旧释放);
      ② 给 verify 做**表级生效校验** —— 本次 diff 出来的配置表,必须在试水服日志的
         `ReloadAllLoadedCfgByFilenames` 里逐一出现,只看 "N tables reloaded" 的数字是不够的。
    """
    if getattr(args, "amend_tables", None):
        _plan_amend(args)
        return
    repo = args.repo or os.environ.get("X3_PROJECT_PATH")
    tables, hotfix_files, mainline_files = [], [], []
    base_clean = (args.base or "").strip() or None
    head_clean = (args.head or "").strip() or None
    if (args.base or "").strip().upper() == "UNKNOWN":
        die(
            "C_prev 未知时不传 --base,改用 --tables 显式登记"
            '(纯 Hotfix 传 --tables "" + --hotfix-changed)'
        )
    if args.tables is not None:
        tables = [t.strip() for t in args.tables.split(",") if t.strip()]
    if repo and base_clean and head_clean:
        out = _git(
            repo,
            "diff",
            "--name-only",
            f"{base_clean}..{head_clean}",
            "--",
            CONFIG_PREFIX,
        )
        for f in out.splitlines():
            f = f.strip()
            if not f.startswith(CONFIG_PREFIX):
                continue
            rel = f[len(CONFIG_PREFIX) :]
            if rel.endswith(".bytes"):
                tables.append(rel)
        hotfix_files = [
            f.strip()
            for f in _git(
                repo,
                "diff",
                "--name-only",
                f"{base_clean}..{head_clean}",
                "--",
                *HOTFIX_DIRS,
            ).splitlines()
            if f.strip()
        ]
        mainline_files = [
            f.strip()
            for f in _git(
                repo,
                "diff",
                "--name-only",
                f"{base_clean}..{head_clean}",
                "--",
                *MAINLINE_DIRS,
            ).splitlines()
            if f.strip()
        ]
    elif args.tables is None:
        die(
            "需要 --repo(或 X3_PROJECT_PATH)+ --base + --head 自动取 diff,"
            '或用 --tables 显式给出本次配置表清单(纯 Hotfix 热更传 --tables "")'
        )

    tables = sorted(set(tables))
    # C_prev 未知时走显式 --tables 登记(不传 --base),此时 diff 取不到 Hotfix,
    # 纯 Hotfix 必须靠 --hotfix-changed 显式声明,否则 verify 恒为 UNKNOWN(见 Step 1 UNKNOWN 分支)
    hotfix_changed = bool(hotfix_files) or bool(getattr(args, "hotfix_changed", False))
    degraded_ack = _normalize_degraded_ack(getattr(args, "degraded_ack", "") or "")
    plan = {
        "ts": int(time.time()),
        "base": base_clean,
        "head": head_clean,
        "service_type": args.type,
        "tables": tables,
        "hotfix_changed": hotfix_changed,
        "hotfix_files": hotfix_files[:50],
        "mainline_files": mainline_files[:50],
        "note": args.note or "",
        "degraded_ack": degraded_ack,
    }
    # 新一轮 plan = 新一轮热更:清掉上一轮的 release/试水/观察记录,避免门禁误用旧记录放行。
    # 例外:改动范围(base/head/tables/hotfix_changed/service_type)完全一致时视为"仅补
    # --degraded-ack 留痕",保留本轮已有进度(否则走到全服门禁才发现缺 ack,补救要重做全套)。
    # 此时沿用旧 plan.ts(否则 release 早于 plan 会被误判为上一轮旧释放)。
    st = load_state()
    _old_env = st.get(args.env) or {}
    _old_plan = _old_env.get("plan") or {}
    # --amend-tables 补登记过的表不算"改动范围变了":重跑原命令补 ack 时新清单里没有它们
    _amended = {t for a in _old_plan.get("amends") or [] for t in a.get("tables") or []}
    _ack_only = (
        bool(_old_plan)
        and _old_plan.get("base") == base_clean
        and _old_plan.get("head") == head_clean
        and set(_old_plan.get("tables") or []) - _amended == set(tables) - _amended
        and bool(_old_plan.get("hotfix_changed")) == hotfix_changed
        and _old_plan.get("service_type") == args.type
    )
    if _ack_only:
        plan["ts"] = _old_plan.get("ts", plan["ts"])
        # 只增不减:重跑时只写了新缺席项,不能把之前已确认的 ack 静默抹掉(全服门禁会因此误拦)
        plan["degraded_ack"] = _old_plan.get("degraded_ack") or []
        plan["degraded_ack"] += [k for k in degraded_ack if k not in plan["degraded_ack"]]
        if _old_plan.get("amends"):
            plan["tables"] = sorted(set(tables) | _amended)
            plan["amends"] = _old_plan["amends"]
        _old_env["plan"] = plan
        st[args.env] = _old_env
        save_state(st)
    else:
        _archive_round(st, args.env, _old_env)
        st[args.env] = {"plan": plan}
        # c-prev 偏名单描述线上部署状态,不是本轮进度(2026-10-21 gold:被清后 canary 推荐了偏离服 2300);
        # 鲜度由 canary 按 ts 提示
        for k in ("cprev_exclude", "cprev_exclude_by_type"):
            if _old_env.get(k):
                st[args.env][k] = _old_env[k]
        save_state(st)

    print(f"=== plan 已登记({args.env}) ===" + (" (仅补 degraded_ack,本轮进度保留)" if _ack_only else ""))
    if base_clean:
        print(f"  基线 {base_clean} .. {head_clean}")
    else:
        print(f"  显式登记(无基线) .. {head_clean}")
    print(
        f"  配置表变更 {len(tables)} 张:"
        f"{','.join(tables[:12])}{'...' if len(tables) > 12 else ''}"
        if tables
        else "  配置表变更:0 张(纯 Hotfix 代码热更)"
    )
    print(
        f"  Hotfix 代码变更:{'有 %d 个文件' % len(hotfix_files) if hotfix_files else ('有(显式声明 --hotfix-changed)' if hotfix_changed else '无')}"
        f" → md5 {'需按 Step 3 取新值(路径 A 构建日志优先)' if hotfix_changed else '可沿用上次'}"
    )
    if mainline_files:
        print(
            f"  ⚠ 主工程变更 {len(mainline_files)} 个文件(**不随热更生效**,需发版):"
            f"{','.join(mainline_files[:5])}{'...' if len(mainline_files) > 5 else ''}"
        )
    if not tables and not hotfix_changed:
        print(
            "  ⚠ 配置与 Hotfix 均无变更 —— 本次热更不会有任何生效内容,确认基线是否取错"
            "(纯 Hotfix 但 C_prev 未知时,用 --tables \"\" + --hotfix-changed 显式声明)"
        )
    print(f"  状态文件:{STATE_FILE}")


def _print_svc_state(st):
    """Center/Map/Kvk 的进度(state.<env>.svc.<Type>)。与 Play 的 [1]~[7] 分开,只在有记录时每类型打一行。"""
    for typ, rec in sorted((st.get("svc") or {}).items()):
        rel, can = rec.get("release"), rec.get("canary_reload")
        alls, vfy = rec.get("allserver"), rec.get("verify")
        parts = []
        if rel:
            parts.append(f"release {rel.get('status')}({_ago(rel.get('ts'))})")
        if can:
            parts.append(f"试水 {can.get('server')}({_ago(can.get('epoch'))})")
        if alls:
            parts.append(f"reload {_ago(alls.get('ts'))} md5={(alls.get('md5') or '')[:8]}… gm={alls.get('gm_id')}")
        parts.append(f"verify-svc {vfy.get('result')}({_ago(vfy.get('ts'))})" if vfy else "verify-svc ✗ 未验")
        print(f"  [svc] {typ}: " + " | ".join(parts))


def cmd_state(args):
    """打印本环境流程进度 + 全服门禁预演(只读,随时可跑)。"""
    env = args.env
    st = load_state().get(env) or {}
    print(f"=== x3 热更流程状态({env}) === {STATE_FILE}")
    try:
        print(f"  状态文件修改于 {_ago(int(STATE_FILE.stat().st_mtime))}")
    except OSError:
        pass
    print("  ⚠ 同 env 热更必须串行:状态文件多 worktree 共享,多窗口同跑会互覆盖")
    prev = [r for r in load_state().get("_round_history") or [] if r.get("env") == env]
    if prev:
        p, o = prev[-1], prev[-1].get("observe") or {}
        print(
            f"  上一轮(归档于 {_ago(p.get('archived_ts'))}):head={(p.get('head') or '?')[:12]} "
            f"observe={o.get('result') or '-'}"
            + (f"(挂账类 {o.get('infra_n')} / 业务类 {o.get('business_n')})" if o.get("hits") else "")
            + f" verify-all={(p.get('verify_all') or {}).get('result') or '-'} —— 详情见状态文件 _round_history"
        )
    fz = BG.frozen_for(env)  # 冻结先于 plan,state 为空时也要显示
    if fz:
        b = fz.get("build") or {}
        print(
            f"  构建冻结  {fz.get('wf_name')} 自动触发关闭  持有者 {','.join(fz.get('holders') or [])}  {_ago(fz.get('ts'))}"
            f"  确认的 {fz.get('tag')} = "
            + (f"构建 {b.get('hid')} commit {(b.get('commit') or '')[:12]}" if b else "未确认(freeze 没收尾)")
        )
        print(f"  ▶ 实时状态:build status --env {env};verify-all PASS 自动恢复,放弃本轮时 build thaw --env {env} --apply")
    if not st:
        print("  (空)—— 本环境尚未开始任何流程,从 plan 开始")
        return
    plan, rel = st.get("plan"), st.get("release")
    can, vfy = st.get("canary_reload"), st.get("verify")
    obs, alls = st.get("observe"), st.get("allserver")
    vall = st.get("verify_all")
    rel_succ = (rel or {}).get("success_ts")  # 释放 success 时刻(执行耗时与下一步间隔的锚)
    if plan:
        if plan.get("base"):
            _plan_range = f"{plan.get('base')}..{plan.get('head')}"
        else:
            _plan_range = f"显式登记(无基线)..{plan.get('head')}"
        print(
            f"  [1] plan      {_ago(plan.get('ts'))} | {_plan_range} | "
            f"配置表 {len(plan.get('tables') or [])} 张 | "
            f"Hotfix {'有改动' if plan.get('hotfix_changed') else '无改动'}"
            + (f" | 缺席确认 {','.join(plan.get('degraded_ack') or [])}" if plan.get("degraded_ack") else "")
        )
        for a in plan.get("amends") or []:
            print(f"      补登记 {_ago(a.get('ts'))}:+{','.join(a.get('tables') or [])} —— {a.get('reason')}")
    else:
        print("  [1] plan      ✗ 未登记(后续无法做生效校验)")
    if rel:
        print(
            f"  [2] release   {_ago(rel.get('ts'))} | status={rel.get('status')} | "
            f"servers={rel.get('servers')} | 主机 {rel.get('host_n')}/{rel.get('host_m')} | "
            f"historyId={rel.get('history_id')} | 提交耗时 {_dur((plan or {}).get('ts'), rel.get('ts'))}"
            f" 执行 {_dur(rel.get('ts'), rel_succ)}"
        )
    else:
        print("  [2] release   ✗ 未释放")
    if can:
        print(
            f"  [3] 试水reload {_ago(can.get('epoch'))} | server={can.get('server')} | "
            f"md5={(can.get('md5') or '')[:12]}… | epoch={can.get('epoch')} | "
            f"距释放完成 {_dur(rel_succ or (rel or {}).get('ts'), can.get('epoch'))}"
        )
    else:
        print("  [3] 试水reload ✗ 未做")
    if vfy:
        print(
            f"  [4] verify    {_ago(vfy.get('ts'))} | {vfy.get('result')} | "
            f"tables={vfy.get('tables')} | 生效={vfy.get('effect')}"
            + (
                f" | 缺表 {len(vfy.get('missing_tables') or [])} 张"
                if vfy.get("missing_tables")
                else ""
            )
            + f" | 试水→verify {_dur((can or {}).get('epoch'), vfy.get('ts'))}"
        )
    else:
        print("  [4] verify    ✗ 未验")
    if obs:
        print(
            f"  [5] observe   {_ago(obs.get('ts'))} | {obs.get('result')} | "
            f"最后检查点 {obs.get('max_checkpoint')}min | 观察时长 {_dur(obs.get('reload_epoch') or (can or {}).get('epoch'), obs.get('ts'))}"
        )
    else:
        print("  [5] observe   ✗ 未跑")
    if alls:
        print(
            f"  [6] 全服reload {_ago(alls.get('ts'))} | md5={(alls.get('md5') or '')[:12]}… | "
            f"gm_id={alls.get('gm_id')} | 距 observe {_dur((obs or {}).get('ts'), alls.get('ts'))}"
        )
    else:
        print("  [6] 全服reload ✗ 未做")
    if vall:
        print(
            f"  [7] verify-all {_ago(vall.get('ts'))} | {vall.get('result')} | "
            f"全服→核验 {_dur((alls or {}).get('ts'), vall.get('ts'))}"
            + (f" | 豁免 {','.join(vall.get('accepted') or [])}" if vall.get("accepted") else "")
        )
    end_ts = (vall or {}).get("ts") or (alls or {}).get("ts") or (obs or {}).get("ts")
    if plan and end_ts:
        print(
            f"  本轮总耗时 {_dur(plan.get('ts'), end_ts)}(plan → 已完成的最末一步;观察期固定 ≥10 分钟,"
            "其余看各步耗时定位慢在哪)"
        )
    _print_svc_state(st)

    reasons = _all_server_reasons(env, (can or {}).get("md5"))
    print()
    if reasons:
        print("  ▶ 现在能全服吗:**不能**")
        for r in reasons:
            print(f"     ✗ {r}")
    else:
        print("  ▶ 现在能全服吗:可以(前置全部满足)")
    flog = load_state().get("_force_log") or []
    if flog:
        print(
            f"\n  ⚠ 历史上有 {len(flog)} 次 --force 越过门禁,最近一次:"
            f"{_ago(flog[-1].get('ts'))} {flog[-1].get('what')} —— {flog[-1].get('reason')}"
        )


# ---------------- 基础工具 ----------------


# Windows 自带 curl 用 Schannel,拿不到吊销信息就直接握手失败(exit 35 CRYPT_E_REVOCATION_OFFLINE)。
# 2026-10-08 实测:oops 证书由 Let's Encrypt YR2 签发,LE 已停 OCSP 只剩 CRL,
# 而 CRL 地址 yr2.c.lencr.org 在办公网不可达 → oops-* 全部 exit 35,kadmin/webgw(DigiCert/Amazon)不受影响。
# best-effort 只在吊销信息拿不到时放行,证书真被吊销仍拒绝;不用 -k(会连证书链校验一起关掉)。
# curl_json 是所有 host 共用的出口(kadmin/igame/oops),故对全部 host 生效 —— 只在吊销信息拿不到时才有差别;
# 非 Schannel 后端(winget 的 LibreSSL 版)接受该参数且无副作用(实测)。
CURL_TLS_OPTS = ["--ssl-revoke-best-effort"] if sys.platform == "win32" else []
# 6=DNS 解析失败 7=连不上 28=超时:kadmin-api.a3games.com 抖动的实测形态(troubleshooting #13)。
# 只给只读查询开(retry_delays 非空才重试);提交类 POST 超时可能已生效,重试会重复释放。
CURL_TRANSIENT_RCS = {6, 7, 28}
KA_READ_RETRY_DELAYS = (3, 10)


def _curl_config(**opts):
    """curl -K - 的配置文本。凭据(Bearer/accessKey/token)走 stdin,不出现在进程命令行里。"""
    tbl = str.maketrans({"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"})
    esc = lambda v: '"' + str(v).translate(tbl) + '"'
    lines = []
    for k, vals in opts.items():
        for v in vals if isinstance(vals, list) else [vals]:
            lines.append(f"{k} = {esc(v)}")
    return "".join(line + "\n" for line in lines).encode("utf-8")


def curl_json(url, body=None, headers=None, method=None, timeout=40, retry_delays=()):
    """经 curl 发 HTTP 并解析 JSON。body 为 dict 时 POST JSON。"""
    cmd = ["curl", "-s", "--max-time", str(timeout), *CURL_TLS_OPTS, "-K", "-"]
    if method:
        cmd += ["-X", method]
    hdrs = [f"{k}: {v}" for k, v in (headers or {}).items()]
    opts = {"url": url}
    if body is not None:
        hdrs.append("Content-Type: application/json")
        opts["data-binary"] = json.dumps(body)
    opts["header"] = hdrs
    cfg = _curl_config(**opts)
    for delay in tuple(retry_delays) + (None,):
        r = subprocess.run(cmd, input=cfg, capture_output=True)
        if r.returncode not in CURL_TRANSIENT_RCS or delay is None:
            break
        time.sleep(delay)
    out = r.stdout.decode("utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError(
            f"curl failed({r.returncode}): {url}\n{r.stderr.decode(errors='replace')[:300]}"
        )
    try:
        return json.loads(out)
    except ValueError:
        raise RuntimeError(f"non-JSON response from {url}: {out[:300]}")


def ka_post(env, path, body, retry_delays=()):
    conf = KA_CONF[env]
    body.setdefault("accessKey", conf["access_key"])
    return curl_json(conf["host"] + path, body=body, retry_delays=retry_delays)


IGAME_LOGIN_URL = {
    "dev": "https://igame-dev.tap4fun.com",
    "beta": "https://igame-qa.tap4fun.com",
    "gold": "https://igame.tap4fun.com",
}


def load_igame_cred(env):
    """从仓库根 .env 读 X3_IGAME_TOKEN_<ENV> / X3_IGAME_CLIENTID_<ENV>。缺失则中断。"""
    tk = os.environ.get(f"X3_IGAME_TOKEN_{env.upper()}", "").strip()
    cid = os.environ.get(f"X3_IGAME_CLIENTID_{env.upper()}", "").strip()
    if not tk or not cid:
        note = (
            "(dev/beta 的 token 对 gold 网关无效,实测 401,gold 必须单独获取)"
            if env == "gold"
            else ""
        )
        die(
            f"缺 igame {env} 凭据。.env 中需设 X3_IGAME_TOKEN_{env.upper()} 与 X3_IGAME_CLIENTID_{env.upper()}。"
            f"获取方式:登录 {IGAME_LOGIN_URL[env]} → F12 Console → localStorage.getItem('ark_token') 取 token;"
            f"clientId 在 F12 Network 面板任意请求的 Header 里(clientid 字段)。补完运行 check-env 复验。"
            + note
        )
    return tk, cid


def igame_headers(env):
    token, client_id = load_igame_cred(env)
    # header 名大小写无关(2026-07-16 实测:webgw-cn 小写也通,beta 网关大写也通)。
    # 401 的真正根因是网关选错:bi-web SSO 签发的 token 只被 webgw-cn(外网)认,
    # 打 ms-inner-gateway(内网)一律 401"请登录"。见 IGAME_GATEWAY 注释。
    # 不发 regionid(浏览器实际会发 Regionid: 201,但实测不发也能通过)。
    return {"Authorization": f"Bearer {token}", "clientId": client_id, "gameId": "1090"}


def die(msg):
    print(f"[FATAL] {msg}", file=sys.stderr)
    sys.exit(1)


def parse_app(a):
    p = a.get("Name", "").split("_")
    if len(p) != 3 or p[1] not in SERVER_TYPES:
        return None
    host = a.get("HostInst") or {}
    return {
        "name": a["Name"],
        "type": p[1],
        "server_id": p[2],
        "tag": a.get("LastDeployTag", ""),
        # LastDeployTag 恒为可变 tag(master),无信息量;部署时刻才能定位跑的是哪次构建(c-prev)
        "deploy_ts": _parse_iso(a.get("LastDeployTime", "")),
        "status": a.get("Status", ""),
        "host": host.get("Name", ""),
        "host_id": host.get("ID", ""),
    }


def query_apps(env):
    prefixes = [f"default_{t}_" for t in SERVER_TYPES]
    try:
        res = ka_post(
            env,
            "/api/application-key/query-application-info",
            {"name": prefixes, "limit": 10000},
            retry_delays=KA_READ_RETRY_DELAYS,
        )
    except RuntimeError as e:
        raise RuntimeError(f"{e}\n(查询应用列表是只读请求,尚未提交任何释放/reload,可安全重试)") from None
    apps = []
    for a in res.get("info", {}).get("list", []):
        pa = parse_app(a)
        if pa:
            apps.append(pa)
    return apps


# ---------------- apps ----------------


def cmd_apps(args):
    apps = query_apps(args.env)
    run_apps = [a for a in apps if a["status"] == "Run"]
    down = [a for a in apps if a["status"] != "Run"]
    print(f"env={args.env}: 运行中 {len(run_apps)},非 Run {len(down)}")
    if down:
        print("非 Run(热更不会触达,重启后跑镜像旧版本,需单独跟进):")
        for a in down:
            print(f"  {a['name']} status={a['status']} host={a['host']}")
    targets = run_apps
    if args.type:
        targets = [a for a in targets if a["type"] == args.type]
    if args.server:
        wanted = set(args.server.split(","))
        targets = [a for a in targets if a["server_id"] in wanted]
        # 同主机影响面
        hosts = {a["host"] for a in targets}
        print(f"\n目标应用({len(targets)}):")
        for a in targets:
            print(f"  {a['name']} tag={a['tag']} host={a['host']}")
        same = [
            a for a in run_apps if a["host"] in hosts and a["server_id"] not in wanted
        ]
        if same:
            print(
                "\n⚠ 同主机其他应用(释放按主机共享 /data/x3/reload/Resource,"
                "它们下次 reload 会拿到本次释放的产物):"
            )
            for a in sorted(
                same,
                key=lambda x: (
                    x["host"],
                    x["type"],
                    int(x["server_id"]) if x["server_id"].isdigit() else 0,
                ),
            ):
                print(f"  {a['name']} tag={a['tag']} host={a['host']}")
    else:
        by = {}
        for a in targets:
            by.setdefault((a["type"], a["tag"]), []).append(a["server_id"])
        for (t, tag), ids in sorted(by.items()):
            ids = sorted(ids, key=lambda x: int(x) if x.isdigit() else 0)
            pv = ",".join(ids[:20]) + ("..." if len(ids) > 20 else "")
            print(f"  [{t}] tag={tag} n={len(ids)}: {pv}")
    print(
        json.dumps(
            {"run_count": len(run_apps), "down": [a["name"] for a in down]},
            ensure_ascii=False,
        )
    )


# ---------------- release ----------------


def cmd_release(args):
    apps = [
        a
        for a in query_apps(args.env)
        if a["status"] == "Run" and a["type"] == args.type
    ]
    if args.servers == "all":
        targets = apps
    else:
        wanted = set(args.servers.split(","))
        targets = [a for a in apps if a["server_id"] in wanted]
        missing = wanted - {a["server_id"] for a in targets}
        if missing:
            die(f"这些服不存在或非 Run:{sorted(missing)}(用 apps 子命令核对)")
    if not targets:
        die("筛选结果为空")
    server_ids = sorted(
        (a["server_id"] for a in targets), key=lambda x: int(x) if x.isdigit() else 0
    )
    execute_param = {
        "DeployTag": "",
        "ServerIDs": ",".join(server_ids),
        "Env": args.env,
        "ServiceType": args.type,
        "UserName": os.environ.get("USER") or os.environ.get("USERNAME") or "unknown",
        "HotUpdateTag": args.image_tag,
    }
    # 释放按主机共享目录(/data/x3/reload/Resource):同主机所有服共用,
    # 只要有一个服进入 ServerIDs 就会覆盖该主机全部服。
    # 但**没进入的主机上没有新产物**,那些服后续 reload 只会读到旧文件(tables=0)。
    all_hosts = {a["host"] for a in apps}
    target_hosts = sorted({a["host"] for a in targets})
    partial_release = len(target_hosts) < len(all_hosts) and args.servers != "all"

    print(f"释放目标:{args.env} {args.type} x{len(targets)},镜像tag={args.image_tag}")
    print(
        f"涉及主机({len(target_hosts)}/{len(all_hosts)} 全部 {args.type} 主机):"
        f"{','.join(target_hosts[:20])}{'...' if len(target_hosts) > 20 else ''}"
    )
    print(f"executeParams: {json.dumps(execute_param, ensure_ascii=False)}")
    if partial_release:
        print(
            f"\n⚠ 部分主机释放:本次只覆盖 {len(target_hosts)}/{len(all_hosts)} 主机,"
            f"其他 {len(all_hosts) - len(target_hosts)} 主机没有新产物。"
        )
        print(
            "  ▶ 标准热更流程应**一次释放到全部主机(--servers all)**:灰度由 reload 的作用域"
            "控制(试水服 vs --all-server),不靠分批释放。"
        )
        print(
            "  ▶ 只有用户明确要求「只热更这几个服、不做全服」时才该这样用。此时若后续仍要全服"
            "reload,**必须**先补跑一次 --servers all,否则其他主机的服会 reload 到旧产物"
            "(表现:verify 显示 tables reloaded=0)。"
        )
    # tag 可变:释放拉到的是"那一刻 master 指向的构建",不一定是 plan 登记的 head
    # (2026-09-24 热更期间先后出现 394063/394065,靠两者服务端产物 md5 相同才没出事)。
    image_commit, image_build = None, None
    if args.image_tag == "master":
        builds = _build_history(30)
        succ = _master_success(builds)
        latest = succ[-1] if succ else None
        running = [b for b in builds if b["target"] == "master" and b["status"] not in BUILD_TERMINAL]
        if latest:
            image_commit, image_build = latest["commit"], latest["hid"]
            print(f"tag master 当前 = 构建 {latest['hid']} {latest['commit']}(完成 {_utc(latest['finished'])} UTC)")
        head = (state_get(args.env, "plan") or {}).get("head")
        if head and (not latest or not _same_commit(head, latest["commit"])):
            if not _force_ok(args, f"{args.env} release tag≠plan.head"):
                die(
                    f"tag master 指向 {latest['commit'] if latest else '未知'},不是 plan 登记的 head {head} —— "
                    "释放出去的不是 Step 1 确认过的内容。先确认是否要把新构建纳入本轮(重跑 plan),"
                    "或等该构建产物确认等价后 --force --force-reason 说明"
                )
        if running:
            print(
                f"⚠ 有 {len(running)} 个 master 构建仍在进行("
                + ",".join(str(b["hid"]) for b in running[:5])
                + "):释放窗口内 tag 可能被覆盖,释放完成后会再核对一次"
            )
    _enforce_build_freeze(args)
    if not args.apply:
        print("[dry-run] 未提交(加 --apply 真正提交)")
        return
    res = ka_post(
        WF_SUBMIT_ENV,
        "/api/workflow-key/execute",
        {
            "name": [WORKFLOW_NAME],
            "srcType": "branch",
            "srcTarget": "hotupdate",
            "executeParams": json.dumps(execute_param),
            "executeImages": json.dumps([RELEASE_TASK]),
        },
    )
    ns = (res.get("info") or {}).get("nameStatus") or []
    if not ns or not ns[0].get("status"):
        die(f"提交失败:{json.dumps(res, ensure_ascii=False)[:500]}")
    hid = ns[0]["workflowExecuteHistoryId"]
    print(f"已提交,historyId={hid}")

    rec = {
        "ts": int(time.time()),
        "history_id": hid,
        "type": args.type,
        "servers": args.servers,
        "image_tag": args.image_tag,
        "server_ids": server_ids,
        "hosts": target_hosts,
        "host_n": len(target_hosts),
        "host_m": len(all_hosts),
        "status": "pending",
        "success_ts": None,
        "image_commit": image_commit,
        "image_build": image_build,
    }
    _rel_put(args.env, args.type, rec)

    if args.no_wait:
        print(
            f"⚠ --no-wait:未等待完成。**产物尚未到主机,此时 reload 到的还是旧产物**。"
            f"继续前必须跑:release-status --history-id {hid}"
        )
        return
    # 默认内联轮询到 success —— 不再依赖调用方"记得"去跑 release-status。
    # 2026-08-14 复盘:释放与后续步骤之间没有阻塞点,是"还没同步好就往下走"的直接诱因。
    print(f"轮询释放状态(最长 {args.timeout}s,完成前不返回)...")
    _poll_release(args.env, hid, args.timeout, args.type)


def _poll_release(env, history_id, timeout, typ="PlayService"):
    """轮询释放工作流到终态;success 时把结果写进 state,失败/超时 exit 2。"""
    deadline = time.time() + timeout
    while True:
        res = ka_post(
            WF_SUBMIT_ENV,
            "/api/workflow-key/history",
            {"page": 1, "limit": 1, "workflowExecuteHistoryIds": [history_id]},
        )
        lst = (res.get("info") or {}).get("list") or []
        if not lst:
            die("历史记录不存在")
        h = lst[0]
        task = (h.get("tasks") or [{}])[0]
        st = h.get("status")
        print(
            f"status={st} task={task.get('executeResult')} err={task.get('errorMessage', '')[:200]}",
            flush=True,
        )
        timeout_hit = time.time() > deadline
        if st in ("success", "failed", "fail", "error") or timeout_hit:
            rec = _rel_get(env, typ) or {}
            if rec.get("history_id") == history_id:
                rec["status"] = (
                    st if not timeout_hit or st in ("success",) else f"timeout({st})"
                )
                rec["success_ts"] = int(time.time()) if st == "success" else None
                if st == "success" and rec.get("image_commit"):
                    try:
                        succ = _master_success(_build_history(30))
                        now_commit = succ[-1]["commit"] if succ else None
                        if now_commit != rec["image_commit"]:
                            rec["tag_drift"] = now_commit or "unknown"
                    except RuntimeError as e:
                        rec["tag_drift"] = f"unverified: {e}"[:200]
                _rel_put(env, typ, rec)
                if rec.get("tag_drift"):
                    print(
                        f"⛔ 释放期间 tag master 已从 {rec['image_commit']} 变为 {rec['tag_drift']} —— "
                        "无法确认主机上是哪一版产物。核对两构建服务端产物是否等价;不等价就在确认 plan 后重新 release"
                    )
                    sys.exit(2)
            if st != "success":
                print(
                    "⛔ 释放未成功 —— 严禁继续 reload(主机上还是旧产物)。"
                    "先查 oops-recap / task-log 定位失败原因。"
                )
                sys.exit(2)
            print(
                "✅ 释放 success。下一步:oops-recap 逐主机核 PLAY RECAP(铁律 7,不是可选)"
            )
            return
        time.sleep(15)


def cmd_release_status(args):
    _poll_release(args.env, args.history_id, args.timeout, getattr(args, "type", None) or "PlayService")


def _enforce_build_freeze(args):
    """release 提交前的构建门禁(只管 tag=master):--apply 硬拦(可 --force),dry-run 只告警。
    只对 gold 强制:dev/beta 平时用 dev 等 tag,偶尔发 master 有 release 的 tag == plan.head 核对兜底,
    不值得为测试环境停掉全组的 master 构建。dev/beta 主动冻结了就照样核对。"""
    if args.env != "gold" and not BG.frozen_for(args.env):
        return
    BG.enforce(
        argparse.Namespace(
            env=args.env,
            tag=args.image_tag,
            apply=args.apply,
            force=getattr(args, "force", False),
            force_reason=getattr(args, "force_reason", None),
        ),
        "release",
    )


def cmd_build(args):
    BG.cmd_build(args)
    if args.action != "freeze" or not args.apply:
        return
    # 冻结晚于 Step 1:用户确认的 C_new 若已不是 master 最后一个成功构建,release 的 tag 核对也会拦,这里提前说。
    # 已 release 的 plan 是上一轮遗留(正常顺序是先冻结后 plan),不比
    b = BG.frozen_for(args.env).get("build") or {}
    st = load_state().get(args.env) or {}
    plan = st.get("plan") or {}
    head = plan.get("head")
    if b and head and not st.get("release") and not _same_commit(head, b.get("commit")):
        print(
            f"\n⚠ 冻结确认的构建 {b.get('hid')} commit {(b.get('commit') or '')[:12]} ≠ plan 登记的 head {head}"
            f"(plan 登记于 {_ago(plan.get('ts'))}):"
            "release 时镜像里会多出 Step 1 没给用户看过的提交。"
            "重跑 plan --head <该 commit>,把多出的改动向用户补确认后再 release"
        )


# ---------------- parse-notify ----------------


def cmd_parse_notify(args):
    text = open(args.file, encoding="utf-8").read() if args.file else sys.stdin.read()
    fields = {}
    m = re.search(r"代码分支名[:：]?\s*(\S+)", text)
    if m:
        fields["branch"] = m.group(1)
    m = re.search(r"GitCommitID[:：]?\s*([0-9a-f]{7,40})", text)
    if m:
        fields["commit"] = m.group(1)
    for svc in ("Game", "Map", "Center"):
        m = re.search(svc + r"-MD5信息[^{]*\{([^}]*)\}", text)
        if m:
            try:
                fields[svc.lower()] = json.loads("{" + m.group(1) + "}")
            except ValueError:
                pass
    if "game" not in fields or not fields["game"].get("script_md5"):
        die("未解析到 Game-MD5 的 script_md5,请核对贴入的通知内容是否完整")
    print(json.dumps(fields, ensure_ascii=False, indent=1))


# ---------------- probe-md5(错误 md5 探测,自动拿主机上真实 script_md5) ----------------


def cmd_probe_md5(args):
    """在指定试水服上发一次错误 md5 的 ReloadGameServer,从 Loki 抓真实 md5。
    仅 Hotfix 有改动、且 Step 3 路径 A(构建日志 md5-info)不可用时用;
    零 Hotfix diff 时直接沿用上次 md5 即可(见 Step 3 路径 B),不必 probe。
    注意:probe 读的是主机磁盘产物,同义反复永远通过,查不出旧版产物 ——
    跨主机一致性仍依赖 oops-recap(铁律 7)。
    副作用:CopyFiles 会拷贝新产物到该服容器磁盘;因 md5 不匹配 dll 未加载,内存未变(实测无害)。"""
    # fake md5:固定字符串 "md5test",一看即知是探针,方便任何人查 Loki 日志时快速识别。
    # 长度非标(7 字符 vs 真实 md5 的 32 字符),必然不等 → ValidateHotfixAssembly 走
    # "not match" 分支,日志格式 "script md5 not match md5test <真实32位hex>",从此抓真实值。
    # 不能传空:gold 传空走 "scriptMd5 is null" return,日志没真实 md5;非 gold 传空跳过
    # Validate 直接加载 dll,变真 reload 更危险。故用固定非空 sentinel。
    # 门禁:probe 读的是**主机磁盘上的产物** md5。释放没完成就 probe,拿到的是上一版的 md5,
    # 后面拿它去 reload 反而能"校验通过",于是热更了个寂寞(0 tables)。所以与试水 reload 同等门禁。
    _gate_canary_reload(args, args.server)
    fake = "md5test"
    gm = {
        "cmd": "ReloadGameServer",
        "args": [fake],
        "playerIds": "",
        "serverIds": args.server,
    }
    headers = igame_headers(args.env)
    gw = IGAME_GATEWAY[args.env]
    remark = f"probe-md5 by hotfix_cli (试水服 {args.server})"
    print(f"[1/3] {args.env}/{args.server} 发探测 reload,fake_md5={fake}")
    res = curl_json(
        f"{gw}/ark/gm-operate/add",
        headers=headers,
        body={"operateType": 3, "remark": remark, "gmCommand": [json.dumps(gm)]},
    )
    if not res.get("success"):
        die(f"igame 提交失败:{json.dumps(res, ensure_ascii=False)[:400]}")
    data = res.get("data")
    gm_id = data.get("id") if isinstance(data, dict) else data
    submit_epoch = int(time.time())
    print(f"      gm_id={gm_id}")

    # 等待 GM 派发 + 服务端执行(需要主机 CopyFiles + Validate 失败并写日志)
    print(f"[2/3] 等 {args.wait}s 让服务端处理并写 Loki...")
    time.sleep(args.wait)

    # detail 核派发状态(避免因审批未通过误抓)
    detail = curl_json(f"{gw}/ark/gm-operate/detail?id={gm_id}", headers=headers)
    contents = (detail.get("data") or {}).get("contents") or []
    if not contents or not any(c.get("executeTime") for c in contents):
        die(
            f"GM 未派发(可能挂审批 gm_id={gm_id});有权限账号审批后再跑,或换直接执行权限的账号"
        )

    # 从 Loki 找 "not match <fake> <真实md5>"
    lk_env = LOKI[args.env]["env_label"]
    q = (
        f'{{env="{lk_env}", type="app/v1", serverid="{args.server}"}} '
        f'|~ "script md5 not match {fake}"'
    )
    rows = loki_query(
        args.env, q, submit_epoch - 5, submit_epoch + args.wait + 60, limit=20
    )
    real_md5 = None
    for ts, stream, line in rows:
        m = re.search(rf"not match {re.escape(fake)}\s+([0-9a-f]{{32}})", line)
        if m:
            real_md5 = m.group(1)
            break
    if not real_md5:
        die(
            f"未在 Loki 抓到真实 md5(--wait 加大到 60s 再试;或核对 GM 是否派发到 {args.server})"
        )

    print(f"[3/3] 主机上真实 script_md5 = {real_md5}")
    # 单独一行输出,方便 shell 抓取(agent 自动化时抓最后非空行)
    print(real_md5)


# ---------------- reload 门禁(2026-08-14 步骤错位事故后加) ----------------


def _gm_reload_records(env, page_size=50, cmd="ReloadGameServer"):
    """igame GM 历史里的 <cmd> 记录(新→旧):[(id, created_epoch, md5, scope, status, remark)]。"""
    gw = IGAME_GATEWAY[env]
    r = curl_json(
        f"{gw}/ark/gm-operate/page?pageIndex=1&pageSize={page_size}",
        headers=igame_headers(env),
    )
    out = []
    for x in r.get("data") or []:
        try:
            cmds = [json.loads(c) for c in json.loads(x.get("gmCommand") or "[]")]
        except (ValueError, TypeError):
            continue
        for c in cmds:
            if c.get("cmd") != cmd or not c.get("args"):
                continue
            scope = "all" if c.get("allServer") else str(c.get("serverIds") or "")
            out.append(
                (x.get("id"), int(x.get("createdAt") or 0) // 1000, str(c["args"][0]),
                 scope, x.get("status"), x.get("remark") or "")
            )
    return out


def _gm_reload_effect(env, md5, ts, scope, module="PlayService"):
    """GM reload 之后 15 分钟内 (Reload Start 服数, not match 行数)。"""
    lk_env = LOKI[env]["env_label"]
    started = _reload_started_count(env, md5, ts, None if scope == "all" else scope, until_epoch=ts + 900,
                                    module=module)
    bad = loki_query(
        env,
        f'{{env="{lk_env}", type="app/v1", module="{module}"}} |= "not match {md5}"',
        ts - 5, ts + 900, limit=100,
    )
    return started, len(bad)


def cmd_last_md5(args):
    """Step 3 路径 B:取上一次**真生效**的 Game script_md5(零 Hotfix diff 时沿用)。
    igame status 不可信(md5 错时 GM 照样 4/5,全服因审核服拒收常是 5),
    所以每条候选都到 Loki 核:之后 15 分钟内有 Reload Start 且零 `not match <md5>` 才算数。"""
    for gm_id, ts, md5, scope, status, remark in _gm_reload_records(args.env):
        if status not in GM_DISPATCHED_STATUS or not re.fullmatch(r"[0-9a-fA-F]{32}", md5):
            continue
        started, bad = _gm_reload_effect(args.env, md5, ts, scope)
        verdict = "OK" if started and not bad else f"skip(start={started} not_match={bad})"
        print(f"  gm_id={gm_id} {_utc(ts)}Z scope={scope} md5={md5} → {verdict}  {remark[:60]}")
        if verdict == "OK":
            print(md5)
            return
    die("最近记录里没有经 Loki 确认生效的 ReloadGameServer md5 —— 改走路径 A 或 C(probe-md5)")


def _jwt_exp(tok):
    """JWT payload 的 exp(不验签);非 JWT / 无 exp 返回 None。"""
    parts = (tok or "").strip().split(".")
    if len(parts) != 3:
        return None
    try:
        seg = parts[1] + "=" * (-len(parts[1]) % 4)
        exp = json.loads(base64.urlsafe_b64decode(seg)).get("exp")
        return int(exp) if exp else None
    except (ValueError, TypeError):
        return None


def _cred_state(key):
    """凭据状态:(present, exp)。JWT exp 已过期视为缺席 —— 2026-09-24 kadmin web token
    09-23 过期,check-env 仍报 [OK]、降级门禁也当它在场,直到 task-log 401 才暴露。
    X3_OOPS_COOKIE 不按 exp 判:其 poker-uid 内嵌的 id_token 07-10 就过期了,
    09-24 oops-recap 照常可用(服务端认 poker-uid.sig 会话),按 exp 判会误报缺席。"""
    v = os.environ.get(key, "").strip()
    if not v:
        return False, None
    exp = None if key == "X3_OOPS_COOKIE" else _jwt_exp(v)
    if exp and exp < time.time():
        return False, exp
    return True, exp


def _live_degraded_absent():
    """本机当前缺席的可选能力(check-env 降级项的 key 集合,规范形)。
    与 cmd_check_env 的 degraded 口径保持一致,改了一处必须同步另一处。
    唯一有意的差异:check-env 的 oops 连通探测(_oops_probe)不进门禁 —— 全服门禁已要求
    recap_ok_ts,它本身就证明 oops 可达,门禁时再探一次只会让网络抖动翻转结论。"""
    absent = []
    if not _cred_state("X3_KADMIN_WEB_TOKEN")[0]:
        absent.append("X3_KADMIN_WEB_TOKEN")
    if not _cred_state("X3_OOPS_COOKIE")[0]:
        absent.append("X3_OOPS_COOKIE")
    if not _find_wss_curl():
        absent.append("wss")
    return absent


def _plan_ack(plan):
    """plan.degraded_ack 归一为规范形集合(老 plan 里可能存着别名)。"""
    return {
        DEGRADED_ACK_ALIASES.get(str(t).strip().upper(), str(t).strip())
        for t in (plan or {}).get("degraded_ack") or []
    }


def _degraded_ack_reasons(env):
    """降级确认门禁:本机缺席项必须被本轮 plan.degraded_ack 覆盖,否则全服拒绝。
    只在全服 gate 强制(最高风险动作);试水/释放仍靠流程自觉,见 SKILL 铁律 7。
    老 plan 里可能存着别名(OOPS_COOKIE),此处同样按别名归一后再比对。"""
    plan = state_get(env, "plan")
    if plan is None:
        return []
    ack = _plan_ack(plan)
    uncovered = [k for k in _live_degraded_absent() if k not in ack]
    if not uncovered:
        return []
    return [
        f"本机降级缺席 {','.join(uncovered)} 未被本轮 plan.degraded_ack 覆盖"
        f"(当前 ack={','.join(sorted(ack)) or '无'}) —— "
        "Step 0 须经用户确认缺席继续:补齐凭据重跑 check-env,或重跑 "
        f"plan --degraded-ack {','.join(uncovered)} 留痕"
    ]


def _check_release_ready(env, need_all=False, server=None):
    """核对"产物已经同步到主机了吗"。返回 reasons 列表(空=通过)。"""
    reasons = []
    plan = state_get(env, "plan")
    rel = state_get(env, "release")
    if not plan:
        # 没 plan 就没有"本次该生效什么"的基准:既判不出释放是不是上一轮的旧货,
        # 也做不了表级生效校验 —— 等于退回 2026-08-14 那次事故前的状态。
        reasons.append(
            "本轮未登记 plan —— 先跑 plan 子命令登记 Step 1 的改动范围"
            "(否则无法判断释放是否属于本轮,也无法校验改动是否真生效)"
        )
    if not rel:
        reasons.append(
            "本环境没有任何 release 记录 —— 产物压根没释放到主机,现在 reload 只会读到旧产物"
        )
        return reasons
    if rel.get("status") != "success":
        reasons.append(
            f"最近一次 release 状态={rel.get('status')!r},不是 success"
            f"(提交于 {_ago(rel.get('ts'))},historyId={rel.get('history_id')})"
        )
    if rel.get("tag_drift"):
        reasons.append(
            f"release 期间 tag master 被覆盖({rel.get('image_commit')} → {rel.get('tag_drift')}),"
            "主机上的产物版本不确定 —— 确认等价或重新 release"
        )
    if (
        need_all
        and rel.get("status") == "success"
        and not rel.get("recap_ok_ts")
        and "X3_OOPS_COOKIE" not in _plan_ack(plan)
    ):
        reasons.append(
            "本次 release 未经 oops-recap 核验(铁律 7:逐主机 PLAY RECAP 是跨主机一致性的唯一兜底)"
            f" —— 跑 oops-recap --env {env} --playbook-id <id>;oops cookie 缺席须 Step 0 用户确认并 --degraded-ack X3_OOPS_COOKIE"
        )
    if plan and rel.get("ts", 0) < plan.get("ts", 0):
        reasons.append(
            f"release({_ago(rel.get('ts'))})早于本轮 plan({_ago(plan.get('ts'))})"
            f" —— 这是上一轮的旧释放,本次改动的产物还没上机"
        )
    if (
        rel.get("type")
        and plan
        and plan.get("service_type")
        and rel["type"] != plan["service_type"]
    ):
        reasons.append(
            f"release 的 --type={rel['type']} 与 plan 登记的 {plan['service_type']} 不一致"
        )
    if need_all:
        if rel.get("servers") != "all":
            reasons.append(
                f"release 用的是 --servers {rel.get('servers')!r} 而非 all —— "
                f"只覆盖了 {rel.get('host_n')}/{rel.get('host_m')} 台主机,"
                f"其余主机的服 reload 会读旧产物(隐患#24)"
            )
        elif rel.get("host_n") != rel.get("host_m"):
            reasons.append(
                f"release 涉及主机 {rel.get('host_n')}/{rel.get('host_m')} 不相等,有主机被漏掉"
            )
    elif (
        server
        and rel.get("servers") != "all"
        and str(server) not in [str(x) for x in (rel.get("server_ids") or [])]
    ):
        reasons.append(
            f"最近一次 release 未覆盖 {server}(release 目标:{rel.get('servers')})"
        )
    return reasons


def _gate_canary_reload(args, server):
    """试水 reload / probe-md5 前置:产物必须已经同步到位。"""
    reasons = _check_release_ready(args.env, need_all=False, server=server)
    if not reasons:
        return
    if _force_ok(args, f"{args.env} 试水 reload {server}(释放未就绪)"):
        return
    gate_die(
        f"{args.env} 试水 reload {server} —— 产物尚未同步到主机",
        reasons,
        [
            "python hotfix_cli.py plan --env %s --base <C_prev> --head <C_new>  # 先登记本轮改动范围"
            % args.env,
            "python hotfix_cli.py release --env %s --type PlayService --servers all --image-tag master --apply"
            "  # 会内联等到 success 才返回" % args.env,
            "python hotfix_cli.py oops-recap --env %s --playbook-id <id>   # 逐主机核 PLAY RECAP(铁律 7)"
            % args.env,
        ],
    )


def _gate_canary_activity(args, servers):
    """gold 标准流程(release=all)的试水服必须达及格线:冷服 10 分钟观察期暴露不出问题(灰度铁律①)。
    定向热更(release 非 all)是用户点名的服,不按试水服要求。"""
    rel = state_get(args.env, "release") or {}
    if args.env != "gold" or rel.get("servers") != "all":
        return
    sids = [x.strip() for x in servers.split(",") if x.strip()]
    try:
        act = query_login_activity(args.env, CANARY_WINDOW)
    except RuntimeError as e:
        # 辅助检查查不到时按门禁拒绝(可 --force),不 FATAL 卡死试水
        low = [f"活跃度查询失败,无法确认试水服达标:{e}"]
    else:
        low = [
            f"服 {s} 近{CANARY_WINDOW}登录={act.get(s, 0)} < 及格线 {CANARY_LOGIN_THRESHOLD}"
            for s in sids
            if act.get(s, 0) < CANARY_LOGIN_THRESHOLD
        ]
    # 一新一老:老服验存量玩家路径,新服(正在进新号)验建号路径(2026-11-17 只试水老服 2160,漏掉导量服每个新号 NRE)
    try:
        reg = query_register_activity(args.env, CANARY_WINDOW)
    except RuntimeError as e:
        low.append(f"新号注册数查询失败,分不出试水服里有没有新服:{e}")
    else:
        lack = _canary_mix_lack(sids, reg)
        if lack:
            low.append(f"试水服 {servers} {lack}")
    if not low or _force_ok(args, f"{args.env} 试水服 {servers} 不达标(活跃度 / 一新一老)"):
        return
    gate_die(
        f"{args.env} 试水服 {servers} 不达标(活跃度 / 一新一老)",
        low,
        [f"python hotfix_cli.py canary --env {args.env}   # 推荐一新一老两个试水服(老服默认 {CANARY_PREFER})"],
    )


def _all_server_reasons(env, md5):
    """全服 reload 的前置检查,返回不满足的理由列表(空=可以全服)。

    2026-08-14 实测事故正是卡在观察期那条:试水 10:43:24、全服 10:48:15,间隔 4 分 51 秒。
    """
    reasons = []
    reasons += _check_release_ready(env, need_all=True)
    reasons += _degraded_ack_reasons(env)

    canary = state_get(env, "canary_reload")
    vfy = state_get(env, "verify")
    obs = state_get(env, "observe")
    now = int(time.time())

    if not canary:
        reasons.append("没有试水 reload 记录 —— 灰度铁律要求先热更一个活跃度达标的单服")
    else:
        # ① 试水必须验过
        if (
            not vfy
            or vfy.get("server") != canary.get("server")
            or vfy.get("reload_epoch") != canary.get("epoch")
        ):
            reasons.append(
                f"试水服 {canary.get('server')} 这次 reload 没有对应的 verify 记录 —— "
                f"GM errCode=0 不等于热更成功(铁律 2),必须 verify 过"
            )
        elif vfy.get("result") not in ("PASS", "PASS_WITH_WARNINGS"):
            reasons.append(
                f"试水服 verify 结果={vfy.get('result')},未通过"
                + (
                    "(混配:配置表已载入但未见 Hotfix dll load success,代码部分未确认已换)"
                    if vfy.get("effect") == "PARTIAL"
                    else (
                        f"(EXTRA:实际载入了 plan 未登记的表 {','.join(vfy.get('extra_tables') or [])[:120]},"
                        "经用户确认后 plan --amend-tables 补登记并重跑 verify)"
                        if vfy.get("effect") == "EXTRA"
                        else ""
                    )
                )
            )
        elif vfy.get("effect") == "MISSING":
            reasons.append(
                f"试水服 verify 显示**本次改动没有实际生效**"
                f"(缺表:{','.join(vfy.get('missing_tables') or [])[:120]}) —— "
                f"产物没到位或基线取错,全服只会把'没生效'放大到全服"
            )
        elif vfy.get("effect") == "UNKNOWN":
            reasons.append(
                f"试水服 verify 生效结论为 UNKNOWN(无生效证据,多见于 C_prev 未知或纯 Hotfix 未见 dll load) —— "
                f"需人工确认 dll 已换;确需继续加 --force --force-reason \"<理由>\""
            )
        elif vfy.get("unload") == "FAILED":
            reasons.append(
                "试水服旧程序集卸载 FAILED(引用泄漏挂账) —— 全服会让每个服都挂账一次,"
                "累计≥3 即拒绝后续热更、只能重启回收;先找程序看 BsonRegistryCleaner residual 线索"
            )
        elif vfy.get("effect") == "PARTIAL":
            # 防御性分支:当前 cmd_verify 的 PARTIAL 总是伴随 result=FAIL,走上面的
            # result 分支(带混配后缀)。此分支仅对手工构造的 PASS+PARTIAL 状态生效,保留以防退化。
            reasons.append(
                "试水服 verify 生效结论为 PARTIAL(配置表已载入但未见 Hotfix dll load success,"
                "代码部分未确认已换) —— 先查该服日志确认 dll 是否已换;确需继续加 "
                "--force --force-reason \"<理由>\""
            )
        # ② 观察期必须真的跑满
        elapsed = now - int(canary.get("epoch") or 0)
        if elapsed < OBSERVE_MIN_SECONDS:
            left = OBSERVE_MIN_SECONDS - elapsed
            reasons.append(
                f"距试水 reload 才 {elapsed // 60}分{elapsed % 60}秒,不足 "
                f"{OBSERVE_MIN_SECONDS // 60} 分钟观察期 —— 还需等待 {left} 秒"
                f"({_utc(now + left)} UTC 后可重试);"
                f"玩家在新版本上跑出的问题要时间才显现(灰度铁律②③)"
            )
        if (
            not obs
            or obs.get("server") != canary.get("server")
            or obs.get("reload_epoch") != canary.get("epoch")
        ):
            reasons.append(
                "没有本次试水对应的 observe-gate 记录 —— 三检查点哨兵没跑(或跑的是上一轮)"
            )
        elif obs.get("result") != "PASS":
            reasons.append(f"observe-gate 结果={obs.get('result')},未放行")
        elif obs.get("max_checkpoint", 0) < OBSERVE_MIN_SECONDS // 60:
            reasons.append(
                f"observe-gate 最后检查点只到 {obs.get('max_checkpoint')}min,"
                f"不足 {OBSERVE_MIN_SECONDS // 60}min"
            )
        # 新号覆盖(2026-11-17):只对 gold 标准流程;旧版工具写的 observe 记录没有该字段,不追溯
        np_ = (obs or {}).get("newplayer")
        rel_ = state_get(env, "release") or {}
        if np_ and np_.get("status") != "OK" and env == "gold" and rel_.get("servers") == "all":
            reasons.append(
                f"试水观察期新号注册 {np_.get('reg')} 个(需≥{NEWPLAYER_MIN_REG},状态 {np_.get('status')})—— "
                "新号建号路径(isNew)没被检验;2026-11-17 试水老服全过、全服后导量服每个新号 NRE。"
                "延长观察到有新号,或用户确认后 --force"
            )
        # ③ md5 必须与试水时一致(否则试水验的不是这一版)
        if md5 and canary.get("md5") and md5 != canary.get("md5"):
            reasons.append(
                f"全服用的 md5({md5[:12]}…)与试水时({canary['md5'][:12]}…)不一致 —— "
                f"试水验证的不是这一版产物"
            )

    # ④ 防重复全服(2026-08-14 13:22 全服后 13:28 又来一次,125 服白白 STW)
    prev = state_get(env, "allserver")
    if prev and md5 and prev.get("md5") == md5:
        gap = now - int(prev.get("ts") or 0)
        if gap < ALLSERVER_COOLDOWN:
            reasons.append(
                f"{_ago(prev.get('ts'))}刚用同一个 md5 做过一次全服 reload —— "
                f"重复全服只会让 100+ 服再 STW 一次且 tables=0。"
                f"要核实上次结果请跑 verify-all,不要重发"
            )
    return reasons


def _gate_all_server_reload(args):
    env = args.env
    reasons = _all_server_reasons(env, args.md5)
    if not reasons:
        return
    if _force_ok(args, f"{env} 全服 reload(前置未满足)"):
        return
    gate_die(
        f"{env} 全服 reload —— 灰度前置未满足",
        reasons,
        [
            "逐步补齐:plan → release --servers all --apply → oops-recap → canary → "
            "probe-md5/沿用 md5 → reload --servers <试水服> → verify → observe-gate → 本步",
            "observe-gate 必须 run_in_background 跑满(默认 1,5,10 分钟三检查点),"
            "**读到 exit 0 / result: PASS 之后**才能发全服",
            "只是想核对上一次全服的结果:用 verify-all,不要重发 GM",
        ],
    )


# ---------------- reload ----------------


def _reload_started_count(env, md5, since_epoch, server=None, until_epoch=None, module="PlayService"):
    """Loki 里 since_epoch 之后出现 scriptMd5=md5 的 Reload Start 的服数(派发的事实证据)。
    Loki 故障时返回 0(调用方回落到 detail 判定),不因旁证查询失败中断 reload。
    module 非 Play 时(Center/Map/Kvk)serverid 筛选再加 module 标签,避免与 Play 服号撞。"""
    lk_env = LOKI[env]["env_label"]
    ids = [x.strip() for x in str(server or "").split(",") if x.strip()]
    if ids:
        sel = f'serverid=~"{"|".join(ids)}"' + ("" if module == "PlayService" else f', module="{module}"')
    else:
        sel = f'module="{module}"'
    q = (
        f'{{env="{lk_env}", type="app/v1", {sel}}} |= "** Reload Start" '
        f'|= "scriptMd5={md5}"'
    )
    try:
        rows = loki_query(env, q, since_epoch - 5, (until_epoch or int(time.time())) + 5, limit=1000)
    except RuntimeError as e:
        print(f"  [warn] Loki 旁证查询失败,仅按 detail 判定:{e}")
        return 0
    return len({(s or {}).get("serverid") or "?" for _, s, _ in rows})


def _gate_svc_reload(args, typ, all_server):
    """Center/Map/Kvk reload 的前置检查。不碰 Play 的 release/canary_reload/verify 记录(隐患 #30):
    Center 看自己的 release(svc.CenterService.release);Map/Kvk 的产物随 Play release 一起上机,看 Play 的 release。
    Map 全服另要求本类型试水 reload 已 verify、观察期够长、md5 一致(同灰度铁律,记录放 svc.MapService)。"""
    env, reasons = args.env, []
    plan = state_get(env, "plan")
    if not plan:
        reasons.append("本轮未登记 plan —— 先跑 plan 子命令登记 Step 1 的改动范围")
    rel = _rel_get(env, "CenterService") if typ == "CenterService" else state_get(env, "release")
    who = (
        "Center release(release --type CenterService --servers 61)"
        if typ == "CenterService"
        else "Play release(Map/Kvk 产物随它上机)"
    )
    if not rel:
        reasons.append(f"没有 {who} 记录 —— 产物没释放到主机,现在 reload 只会读到旧产物")
    else:
        if rel.get("status") != "success":
            reasons.append(f"{who} 状态={rel.get('status')!r},不是 success")
        if rel.get("tag_drift"):
            reasons.append(f"{who} 期间 tag master 被覆盖({rel.get('image_commit')} → {rel.get('tag_drift')})")
        if plan and rel.get("ts", 0) < plan.get("ts", 0):
            reasons.append(f"{who} 早于本轮 plan —— 这是上一轮的旧释放")
        if typ != "CenterService" and rel.get("servers") != "all":
            reasons.append(f"Play release 用的是 --servers {rel.get('servers')!r} 而非 all,Map 主机不一定有新产物")
        if rel.get("status") == "success" and not rel.get("recap_ok_ts") and "X3_OOPS_COOKIE" not in _plan_ack(plan):
            reasons.append(f"{who} 未经 oops-recap 核验(铁律 7)")
    if typ == "MapService" and all_server:
        canary = _svc_get(env, typ, "canary_reload")
        vfy = _svc_get(env, typ, "verify")
        if not canary:
            reasons.append(
                "没有 Map 试水 reload 记录 —— 灰度铁律要求先热更一个单服"
                "(reload --service Map --servers <Play服号> --apply)"
            )
        else:
            if not vfy or vfy.get("reload_epoch") != canary.get("epoch") or vfy.get("result") != "PASS":
                reasons.append(f"Map 试水服 {canary.get('server')} 这次 reload 没有 PASS 的 verify-svc 记录")
            t_now = int(time.time())
            elapsed = t_now - int(canary.get("epoch") or 0)
            if elapsed < OBSERVE_MIN_SECONDS:
                left = OBSERVE_MIN_SECONDS - elapsed
                reasons.append(
                    f"距 Map 试水 reload 才 {elapsed // 60}分{elapsed % 60}秒,不足 {OBSERVE_MIN_SECONDS // 60} 分钟观察期"
                    f"(从 Map 试水时刻单独起算,不沿用 Play 的)—— 还需等待 {left} 秒"
                    f"({_utc(t_now + left)} UTC 后可重试)"
                )
            if canary.get("md5") and canary["md5"] != args.md5:
                reasons.append(f"全服 md5({args.md5[:12]}…)与 Map 试水时({canary['md5'][:12]}…)不一致")
    prev = _svc_get(env, typ, "allserver")
    if prev and prev.get("md5") == args.md5 and int(time.time()) - int(prev.get("ts") or 0) < ALLSERVER_COOLDOWN:
        reasons.append(f"{_ago(prev.get('ts'))}刚用同一个 md5 对 {typ} 做过 reload —— 核实结果跑 verify-svc,不要重发")
    if reasons and not _force_ok(args, f"{env} {typ} reload(前置未满足)"):
        gate_die(
            f"{env} {typ} reload —— 前置未满足",
            reasons,
            [
                "Center:release --type CenterService --servers 61 --apply → oops-recap --type CenterService",
                "Map/Kvk:产物随 release --type PlayService --servers all 上机",
                "Map 全服:先 reload --service Map --servers <Play服号> --apply → verify-svc --service Map "
                "--server <Play服号> → 观察 ≥10 分钟",
            ],
        )


def _reload_svc(args, svc):
    """Center/Map/Kvk 的 GM reload。默认 dry-run 只打印 payload,--apply 才提交(Play 路径不变)。
    GM 映射见 references/multi-service.md:Center 发 61;Kvk 发给 Center 61 由它转发;Map serverIds 填 Play 服号。"""
    cmd, typ = SVC_RELOAD[svc]
    env = args.env
    md5 = (args.md5 or "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{32}", md5):
        die(f"--md5 必须是 32 位 hex,收到 {args.md5!r}(Center/Map 各有独立 script_md5,不能混用 Play 的)")
    args.md5 = md5
    all_server = bool(args.all_server)
    if svc in ("Center", "Kvk"):
        if all_server or (args.servers and args.servers != CENTER_SERVER_ID):
            die(f"{svc} 只发给 Center {CENTER_SERVER_ID},不用 --servers/--all-server")
        servers, all_server = CENTER_SERVER_ID, False
        loki_sids = list(KVK_SERVER_IDS) if svc == "Kvk" else [CENTER_SERVER_ID]
    else:
        if all_server == bool(args.servers):
            die("Map 必须二选一:--servers <Play服号,逗号分隔>(试水)或 --all-server")
        servers = args.servers
        if not all_server and not all(x.strip().isdigit() for x in servers.split(",")):
            die(f"--servers 必须是 Play 服号(数字),收到 {servers!r}")
        # Map 的 Loki serverid = Play 服号 + 1
        loki_sids = None if all_server else [str(int(x) + 1) for x in servers.split(",")]
    _gate_svc_reload(args, typ, all_server)
    gm = {"cmd": cmd, "args": [md5], "playerIds": ""}
    if all_server:
        gm["allServer"] = True
    else:
        gm["serverIds"] = servers
    apply_ = bool(getattr(args, "apply", False))
    print(f"=== reload --service {svc}({env}){'' if apply_ else ' [dry-run]'} ===")
    print(f"  指令:{json.dumps(gm, ensure_ascii=False)}")
    if not apply_:
        print("[dry-run] 未提交(加 --apply 真正提交)")
        return
    headers, gw = igame_headers(env), IGAME_GATEWAY[env]
    submit_epoch = int(time.time())
    res = curl_json(
        f"{gw}/ark/gm-operate/add",
        headers=headers,
        body={"operateType": 3, "remark": args.remark, "gmCommand": [json.dumps(gm)]},
    )
    if not res.get("success"):
        die(f"igame 提交失败:{json.dumps(res, ensure_ascii=False)[:400]}")
    data = res.get("data")
    gm_id = data.get("id") if isinstance(data, dict) else data
    print(f"已提交 gm_id={gm_id}")
    plan = state_get(env, "plan") or {}
    if all_server or svc in ("Center", "Kvk"):
        _svc_put(env, typ, "allserver", {"ts": submit_epoch, "md5": md5, "gm_id": gm_id})
        st = load_state()
        hist = st.setdefault("_plan_history", [])
        hist.append(
            {
                "env": env,
                "service_type": typ,
                "base": plan.get("base"),
                "head": plan.get("head"),
                "tables_n": len(plan.get("tables") or []),
                "allserver_ts": submit_epoch,
                "md5": md5,
            }
        )
        st["_plan_history"] = hist[-30:]
        save_state(st)
    else:
        _svc_put(env, typ, "canary_reload", {"epoch": submit_epoch, "server": servers, "md5": md5, "gm_id": gm_id})
        st = load_state()
        for sid in loki_sids:  # c-prev --type MapService 的 note 口径:Loki serverid
            _add_reload_note(st, env, typ, sid, md5, f"{svc} 单服 reload(gm {gm_id},工具自动登记)", submit_epoch)
        save_state(st)
        print(f"  试水时刻已记录:epoch={submit_epoch}(verify-svc --reload-epoch {submit_epoch})")
    module = SVC_LOKI_MODULE.get(typ, typ)
    wait = args.wait if args.wait is not None else (90 if all_server else 30)
    step = min(10, max(1, wait))
    executed, started, contents = False, 0, []
    for _ in range(max(1, -(-wait // step))):
        time.sleep(step)
        detail = curl_json(f"{gw}/ark/gm-operate/detail?id={gm_id}", headers=headers)
        d = detail.get("data") or {}
        contents = d.get("contents") or ([d] if d else [])
        if any(c.get("executeTime") or c.get("status") in GM_DISPATCHED_STATUS for c in contents):
            executed = True
            break
        started = _reload_started_count(
            env, md5, submit_epoch, ",".join(loki_sids) if loki_sids else None, module=module
        )
        if started:
            break
    for c in contents:
        print(f"status={c.get('status')} errMsg={c.get('errMsg')} returnInfo={c.get('returnInfo')}")
    if not executed and started:
        print(f"detail 尚无 executeTime,但 Loki 已见 {started} 个服 Reload Start(scriptMd5 一致)—— 已派发")
        executed = True
    if not executed:
        print(
            f"⚠ {wait}s 内 detail 无 executeTime 且 Loki 零 Reload Start —— 疑似挂审批队列(gm_id={gm_id}),"
            f"通知用户找有权限的人审批;放弃则撤回:POST {gw}/ark/gm-operate/recall/{gm_id}"
        )
        sys.exit(3)
    print(
        "⚠ GM errCode=0 只代表指令送达,md5 错误 / reload 被拒同样返回成功。"
        f"结果必须跑 verify-svc --service {svc} 核日志。"
    )


def cmd_reload(args):
    svc = getattr(args, "service", None) or "Play"
    if svc != "Play":
        return _reload_svc(args, svc)
    if not args.all_server and not args.servers:
        die("必须给 --servers <serverId> 或 --all-server")
    if args.all_server:
        _gate_all_server_reload(args)
    else:
        _gate_canary_reload(args, args.servers)
        _gate_canary_activity(args, args.servers)
    gm = {"cmd": "ReloadGameServer", "args": [args.md5], "playerIds": ""}
    if args.all_server:
        gm["allServer"] = True
    else:
        gm["serverIds"] = args.servers
    headers = igame_headers(args.env)
    gw = IGAME_GATEWAY[args.env]
    submit_epoch = int(time.time())
    res = curl_json(
        f"{gw}/ark/gm-operate/add",
        headers=headers,
        body={"operateType": 3, "remark": args.remark, "gmCommand": [json.dumps(gm)]},
    )
    if not res.get("success"):
        die(f"igame 提交失败:{json.dumps(res, ensure_ascii=False)[:400]}")
    data = res.get("data")
    # gold(webgw) 返回完整对象 {"id":...},beta(inner) 返回裸 id(2026-07-16 实测)
    gm_id = data.get("id") if isinstance(data, dict) else data
    print(f"已提交 gm_id={gm_id},指令:{json.dumps(gm, ensure_ascii=False)}")
    # 落盘:全服门禁要靠 canary_reload.epoch 算观察期、靠 allserver.ts 防重复全服
    if args.all_server:
        state_put(
            args.env, "allserver", {"ts": submit_epoch, "md5": args.md5, "gm_id": gm_id}
        )
        # 跨轮历史:下一轮 plan 会整体覆盖 <env>,c-prev 靠它知道"部署后最后一次全服热更"是哪一版
        st = load_state()
        plan = (st.get(args.env) or {}).get("plan") or {}
        hist = st.setdefault("_plan_history", [])
        hist.append(
            {
                "env": args.env,
                "service_type": plan.get("service_type") or "PlayService",
                "base": plan.get("base"),
                "head": plan.get("head"),
                "tables_n": len(plan.get("tables") or []),
                "allserver_ts": submit_epoch,
                "md5": args.md5,
            }
        )
        st["_plan_history"] = hist[-30:]
        save_state(st)
    else:
        state_put(
            args.env,
            "canary_reload",
            {
                "epoch": submit_epoch,
                "server": args.servers,
                "md5": args.md5,
                "gm_id": gm_id,
            },
        )
        # 下一轮 plan 会覆盖 canary_reload;不留痕的话 c-prev 会把这次 reload 报成「无法由 plan 历史解释」
        st = load_state()
        for sid in [s.strip() for s in args.servers.split(",") if s.strip()]:
            _add_reload_note(st, args.env, "PlayService", sid, args.md5, f"单服 reload(gm {gm_id},工具自动登记)",
                             submit_epoch)
        save_state(st)
        print(
            f"  试水时刻已记录:epoch={submit_epoch}"
            f"(observe-gate 用 --reload-epoch {submit_epoch})"
        )
    # igame status 落后于真实派发:全服逐批派发,detail 在全部服跑完前常是 status=None/7、
    # executeTime 为空(2026-09-11 status=7、09-24 status=None,两次 Loki 都已有 Reload Start)。
    # 所以派发与否以 Loki 为准,detail 只作辅证;超时两者都无才判挂审批。
    wait = args.wait if args.wait is not None else (90 if args.all_server else 30)
    step = min(10, max(1, wait))
    executed, started = False, 0
    for _ in range(max(1, -(-wait // step))):
        time.sleep(step)
        detail = curl_json(f"{gw}/ark/gm-operate/detail?id={gm_id}", headers=headers)
        data = detail.get("data") or {}
        contents = data.get("contents") or ([data] if data else [])
        for c in contents:
            # status 7/None 不能单独说明派发与否(全服派发中也会是 7),交给下面的 Loki 判
            if c.get("executeTime") or c.get("status") in GM_DISPATCHED_STATUS:
                executed = True
        if executed:
            break
        started = _reload_started_count(
            args.env, args.md5, submit_epoch, None if args.all_server else args.servers
        )
        if started:
            break
    for c in contents:
        print(
            f"status={c.get('status')} errMsg={c.get('errMsg')} returnInfo={c.get('returnInfo')}"
        )
    if not executed and started:
        print(
            f"detail 尚无 executeTime,但 Loki 已见 {started} 个服 Reload Start(scriptMd5 一致)"
            " —— 已派发(以日志为准),不是挂审批"
        )
        executed = True
    if not executed:
        # 提交账号无直接 GM 执行权限:记录挂在审批队列(page 里 status=1/2),不会自动派发。
        # 处置:告知用户"该找有权限的人审批了",等审批通过后再 verify(用 --reload-epoch 锚定实际执行时刻)。
        # 长期不派发的记录要用 POST /ark/gm-operate/recall/{id} 撤回,避免他人误审批触发计划外 reload。
        print(
            f"⚠ {wait}s 内 detail 无 executeTime 且 Loki 零 Reload Start —— 指令未派发,"
            "当前账号无 GM 直接执行权限,已进入审批队列。"
        )
        print(
            f"  请通知用户:该找有权限的人审批了(igame 后台 gm_id={gm_id})。审批通过后跑 verify。"
        )
        print(
            f"  若放弃本次提交,撤回:curl -X POST {gw}/ark/gm-operate/recall/{gm_id} (带 igame headers)"
        )
        sys.exit(3)
    print(
        "⚠ 注意:GM errCode=0 只代表指令送达并执行完,md5 错误/reload 被拒时同样返回"
        '"reload game server finished"。结果必须用 verify 子命令核日志。'
    )


# ---------------- verify ----------------


def _loki_json(cmd):
    # 2026-09-24 gold:verify-all 遇 Loki 空 stdout 直接 JSONDecodeError 抛栈,立刻重跑即正常。
    # 空响应/网关 HTML/status!=success 都按瞬时故障重试,最终失败给可读报错(main 统一 [FATAL])。
    last = ""
    for delay in LOKI_RETRY_DELAYS + (None,):
        r = subprocess.run(cmd, capture_output=True)
        out = r.stdout.decode("utf-8", errors="replace")
        try:
            d = json.loads(out) if r.returncode == 0 else None
        except ValueError:
            d = None
        if isinstance(d, dict) and d.get("status") == "success":
            return d
        last = f"exit={r.returncode} stdout={out[:200]!r}"
        if delay is None:
            raise RuntimeError(
                f"loki query failed after {len(LOKI_RETRY_DELAYS) + 1} tries: {last}"
            )
        time.sleep(delay)


def loki_query(env, query, start, end, limit=500):
    lk = LOKI[env]
    cmd = [
        "curl",
        "-s",
        "--max-time",
        "90",
        "-G",
        f"{lk['addr']}/loki/api/v1/query_range",
        "-H",
        f"X-Scope-OrgID: {lk['org']}",
        "--data-urlencode",
        f"query={query}",
        "--data-urlencode",
        f"start={start}000000000",
        "--data-urlencode",
        f"end={end}000000000",
        "--data-urlencode",
        f"limit={limit}",
    ]
    d = _loki_json(cmd)
    rows = []
    for s in d.get("data", {}).get("result", []):
        stream = s.get("stream", {})
        for ts, line in s.get("values", []):
            rows.append((int(ts), stream, line.strip()))
    rows.sort(key=lambda x: x[0])
    return rows


def _verify_query(lk_env, server, module=None):
    # 收紧到 reload 生命周期关键行,避免匹配到含 "reload" 的 10KB 级 GM 通知大行。
    # ReloadAllLoadedCfgByFilenames = 本次实际重载了**哪几张表**(逗号分隔,无 ** 前缀),
    # 是"改动到底生效没有"的唯一表级证据 —— 只看 "N tables reloaded" 的数字看不出是不是你要的那几张。
    mod = f', module="{module}"' if module else ""
    return (
        f'{{env="{lk_env}", type="app/v1"{mod}, serverid="{server}"}}'
        f' |~ "[*][*] (Reload|CopyFiles|Validate|Check CanReload|OnPre|OnReload|ReloadTable|ReloadScript)'
        f"|ValidateHotfixAssembly|Reload rejected|ReloadDir not exists|reload\\\\[[0-9]+\\\\]"
        f'|ReloadAllLoadedCfgByFilenames|LoadHotfixAssembly"'
    )


def _parse_reload_rows(rows, md5):
    """解析单服 reload 生命周期日志(纯函数,不读写 state)。
    返回 (seq, problems, notes, reload_start_ts);verify 与 verify-all 逐服复核共用。"""
    seq = {}
    reload_start_ts = None
    collecting = False  # True=正在采集目标 reload 的行;遇到下一个 Reload Start 停止(避免混入 reloadTest)
    problems, notes = [], []
    for ts, stream, line in rows:
        if "** Reload Start" in line:
            if f"scriptMd5={md5}" in line and "reloadTest=False" in line:
                reload_start_ts = ts
                seq = {"start": line}
                problems, notes = [], []
                collecting = True
            else:
                collecting = False  # 后续 reloadTest / 其它 reload,只保留 unload 追踪
            continue
        if reload_start_ts is None:
            continue
        if not collecting:
            # 目标 reload 完成后(有 Reload Finished)才追踪卸载结果(60s 内出现,早于下一轮 reloadTest);
            # reload 被取消时不会产生新 ALC,不追踪,避免误归属他次 reload 的卸载行
            m = re.search(r"reload\[\d+\] (success|FAILED)", line)
            if m and "unload" not in seq and "used_ms" in seq:
                seq["unload"] = m.group(1)
                if m.group(1) == "FAILED":
                    problems.append(
                        "旧热更程序集卸载超时(疑似引用泄漏),已挂账。挂账≥3 会拒绝后续热更"
                    )
            continue
        if "** CopyFiles finished" in line:
            seq["copy"] = line
        if "** ValidateHotfixAssembly finished" in line:
            seq["validate"] = line
        if "ValidateHotfixAssembly failed" in line or "md5 not match" in line:
            problems.append(f"md5 校验失败:{line[-180:]}")
        if "Reload rejected" in line:
            problems.append(f"reload 被拒:{line[-180:]}")
        if "ReloadDir not exists" in line:
            problems.append(f"释放目录不存在(挂载路径问题):{line[-180:]}")
        m = re.search(r"\*\* ReloadTable finished, (\d+) tables reloaded", line)
        if m:
            seq["tables"] = int(m.group(1))
        if "ReloadAllLoadedCfgByFilenames:" in line:
            part = line.split("ReloadAllLoadedCfgByFilenames:", 1)[1].strip()
            seq.setdefault("cfg_files", set()).update(
                x.strip() for x in part.split(",") if x.strip()
            )
        if "LoadHotfixAssembly: load success" in line:
            seq["dll_loaded"] = True
        m = re.search(r"\*\* Reload Finished, usedTime: (\d+)ms", line)
        if m:
            seq["used_ms"] = int(m.group(1))
        m = re.search(r"reload\[\d+\] (success|FAILED)", line)
        if m:
            seq["unload"] = m.group(1)
            if m.group(1) == "FAILED":
                problems.append(
                    "旧热更程序集卸载超时(疑似引用泄漏),已挂账。挂账≥3 会拒绝后续热更"
                )
    return seq, problems, notes, reload_start_ts


def _verify_one(args):
    lk_env = LOKI[args.env]["env_label"]
    now = int(time.time())
    if args.reload_epoch:
        # 事后核查(审批异步派发/他人代跑):窗口锚定实际执行时刻,而非 now
        start = args.reload_epoch - 60
        now = min(now, args.reload_epoch + args.since)
    else:
        start = now - args.since
    rows = loki_query(args.env, _verify_query(lk_env, args.server), start, now)
    md5 = args.md5
    seq, problems, notes, reload_start_ts = _parse_reload_rows(rows, md5)

    if reload_start_ts is None:
        die(
            f"时间窗口({args.since}s)内未找到 scriptMd5={md5} 的 Reload Start —— "
            f"GM 可能未送达该服,或窗口不对。先用 reload 子命令确认 returnInfo。"
        )

    ok = True
    if "validate" not in seq and not any("md5" in p for p in problems):
        notes.append(
            "未见 ValidateHotfixAssembly finished(若未传 md5 属正常,gold 必传)"
        )
    if "used_ms" not in seq:
        problems.append("未见 Reload Finished —— reload 未完成或中途取消")
        ok = False
    else:
        if seq["used_ms"] > 3000:
            problems.append(
                f"usedTime={seq['used_ms']}ms 超过 3000ms 阈值(STW 过长,服务端已打 error)"
            )
    if "tables" in seq:
        if args.expect_tables and seq["tables"] == 0:
            problems.append(
                "预期有配置改动但 0 tables reloaded —— 配置可能没进镜像/该服已是此版本"
            )
        notes.append(f"{seq['tables']} tables reloaded")
    if "unload" not in seq:
        notes.append(
            "窗口内未观察到 reload[N] success/FAILED(卸载最长 60s,可稍后加大 --since 复查)"
        )

    # ---- 生效校验:本次 plan 登记的表,是否真的出现在该服的 ReloadAllLoadedCfgByFilenames 里 ----
    # 只看 "N tables reloaded" 不够:N 是"该服自上次 reload 起累积的全部差异表数",
    # 既可能大于 plan(C_prev 偏晚,试水阶段按 EXTRA 拦下),也可能因为产物没到位而完全不含你要的那几张。
    plan = state_get(args.env, "plan")
    got_files = set(seq.get("cfg_files") or [])
    effect, missing = "UNKNOWN", []
    # 偏离的导量服当新服试水(用户 2026-11-17 定):它起在更新的镜像上、基线与主组不同,表级对账(缺表/多表)只提示;
    # Reload Finished / md5 / usedTime / Hotfix dll / 卸载照样严格。老服不受影响。
    _can0 = state_get(args.env, "canary_reload") or {}
    dev = str(args.server) in _sids(_can0.get("server")) and str(args.server) in {
        str(x) for x in ((state_get(args.env, "cprev_exclude") or {}).get("servers") or [])
    }
    if dev:
        notes.append("该服在 c-prev 偏离名单里(版本与主组不同),作为新服试水:表级对账只提示,其余照常严格")
    if plan is None:
        notes.append(
            "未登记 plan,跳过生效校验(建议 Step 1 后跑 plan 子命令,否则无法判断改动是否真生效)"
        )
    else:
        want = set(plan.get("tables") or [])
        # 同一轮里该服此前已确认载过的表,不因"第二次 reload 自然 0 tables"而误判
        seen_before = set(
            (state_get(args.env, "effect_seen") or {}).get(str(args.server)) or []
        )
        if want:
            missing = sorted(want - got_files - seen_before)
            if missing and dev:
                effect = "DEVIATED"
                notes.append(
                    f"[偏离服,仅提示] plan 登记 {len(want)} 张表,该服日志里缺 {len(missing)} 张"
                    f"({','.join(missing[:8])}{'...' if len(missing) > 8 else ''}) —— 它可能更早已载过等价配置"
                )
                if plan.get("hotfix_changed") and not seq.get("dll_loaded"):
                    effect = "PARTIAL"
                    problems.append(
                        "未见 LoadHotfixAssembly load success —— Hotfix 代码无法确认已换(偏离服也照样严格)"
                    )
                    ok = False
            elif missing:
                effect = "MISSING"
                problems.append(
                    f"**本次改动未实际生效**:plan 登记 {len(want)} 张表,该服日志里缺 {len(missing)} 张"
                    f"({','.join(missing[:8])}{'...' if len(missing) > 8 else ''})。"
                    f"常见原因:产物还没释放到该主机 / 配置没进这次镜像 / 基线取错"
                )
                ok = False
            else:
                effect = "OK"
                if plan.get("hotfix_changed") and not seq.get("dll_loaded"):
                    # 混配:表 OK 但 dll 没换 —— effect 不能再写 OK,否则日志里
                    # "result: FAIL | 生效=OK" 会被只看生效字段的人误读为通过。
                    effect = "PARTIAL"
                    notes.append(
                        f"生效校验 PARTIAL:plan 的 {len(want)} 张表已全部载入,"
                        "但未见 LoadHotfixAssembly load success(Hotfix 代码部分未确认)"
                        + (
                            "(其中部分表在本轮更早一次 reload 已载入)"
                            if want & seen_before
                            else ""
                        )
                    )
                    problems.append(
                        "混配热更:配置表已全部载入,但未见 LoadHotfixAssembly load success —— "
                        "Hotfix 代码部分无法确认已换,本次 verify 按代码未生效处理"
                    )
                    notes.append(
                        "若本轮确实改了 Hotfix 代码,先查该服日志确认 dll 是否已换;"
                        "若 Hotfix 实际无改动,重跑 plan 去掉 --hotfix-changed 后再 verify"
                    )
                    ok = False
                else:
                    notes.append(
                        f"生效校验 OK:plan 的 {len(want)} 张表已全部载入"
                        + (
                            "(其中部分在本轮更早一次 reload 已载入)"
                            if want & seen_before
                            else ""
                        )
                    )
        elif plan.get("hotfix_changed"):
            effect = "OK" if seq.get("dll_loaded") else "UNKNOWN"
            notes.append(
                "plan 无配置变更(纯 Hotfix 热更):"
                + (
                    "Hotfix dll 已 load success,0 tables 属预期"
                    if seq.get("dll_loaded")
                    else "未见 LoadHotfixAssembly load success,存疑"
                )
            )
            if effect == "UNKNOWN":
                problems.append(
                    "纯 Hotfix 热更但未见 dll load success —— 无法确认代码已换"
                )
                # 与混配 PARTIAL 一致 fail-fast:verify 即 exit 2,避免跑完 10 分钟
                # observe 才在全服门禁被拦。若 dll 行只是来得晚,加大 --since 复查即可。
                ok = False
        else:
            notes.append("plan 里配置与 Hotfix 都无变更,本次热更没有可生效的内容")
    # ---- 范围偏差:试水服实际载入 > plan 登记 = C_prev 偏晚,多出来的表未经 Step 1 确认 ----
    # 2026-09-24 gold:plan 22 张、试水实际 23 张,多出的 UnionResearchCfg 来自 C_prev 取晚了的那段 diff。
    # 只在试水阶段(全服前的试水服)判 FAIL:全服后各服累积状态可能不同,多载只作 note。
    canary = state_get(args.env, "canary_reload") or {}
    alls = state_get(args.env, "allserver") or {}
    canary_phase = str(args.server) in _sids(canary.get("server")) and not (
        alls and int(alls.get("ts") or 0) >= int(canary.get("epoch") or 0)
    )
    extra = []
    if plan is not None and got_files:
        extra = sorted(got_files - set(plan.get("tables") or []) - seen_before)
        if extra and canary_phase and dev:
            notes.append(f"[偏离服,仅提示] 实际载入比 plan 多 {len(extra)} 张:{','.join(extra[:8])}")
        elif extra and canary_phase:
            effect = "EXTRA"
            problems.append(
                f"**实际载入比 plan 多 {len(extra)} 张**:{','.join(extra[:8])}"
                f"{'...' if len(extra) > 8 else ''} —— C_prev 可能偏晚(跑 c-prev 核对),"
                "这些表的改动未经 Step 1 确认。向用户说明后:确认上线则 "
                f'plan --amend-tables {",".join(extra)} --amend-reason "<用户确认>" 补登记再重跑本 verify;'
                "否则停止热更"
            )
            ok = False
        elif extra:
            notes.append(f"实际载入比 plan 多 {len(extra)} 张(非试水阶段,仅提示):{','.join(extra[:8])}")
    if got_files:
        notes.append(
            f"实际载入的表:{','.join(sorted(got_files)[:10])}"
            f"{'...(共 %d 张)' % len(got_files) if len(got_files) > 10 else ''}"
        )

    if problems and any(
        ("md5" in p or "未完成" in p or "被拒" in p or "不存在" in p) for p in problems
    ):
        ok = False

    print(f"=== verify server {args.server} ({args.env}) ===")
    for k in ("start", "copy", "validate"):
        if k in seq:
            print("  " + seq[k][-160:])
    for n in notes:
        print(f"  [note] {n}")
    for p in problems:
        print(f"  [problem] {p}")
    stale = _stale_host_hint(args.env, problems)
    if stale:
        print(f"  ▶ {stale}")
    result = "PASS" if ok and not problems else ("PASS_WITH_WARNINGS" if ok else "FAIL")
    print(
        f"result: {result}"
        f" | tables={seq.get('tables')} 生效={effect} usedTime={seq.get('used_ms')}ms "
        f"unload={seq.get('unload')}"
    )

    # 落盘:全服门禁要据此判断"试水到底验过没有、内容有没有真生效"
    canary = state_get(args.env, "canary_reload") or {}
    anchor = args.reload_epoch or (
        canary.get("epoch") if str(args.server) in _sids(canary.get("server")) else None
    )
    state_put(
        args.env,
        "verify",
        {
            "ts": int(time.time()),
            "server": args.server,
            "reload_epoch": anchor,
            "md5": args.md5,
            "result": result,
            "tables": seq.get("tables"),
            "effect": effect,
            "missing_tables": missing,
            "extra_tables": extra,
            "unload": seq.get("unload"),
        },
    )
    if got_files:
        st = load_state()
        seen = st.setdefault(args.env, {}).setdefault("effect_seen", {})
        seen[str(args.server)] = sorted(set(seen.get(str(args.server), [])) | got_files)
        save_state(st)

    if not ok:
        sys.exit(2)


def cmd_verify(args):
    """单服直接核;多个试水服(一新一老)逐服核,再写一条合并记录(server 与 canary_reload 同串,全服门禁按此对账)。"""
    sids = _sids(args.server)
    if len(sids) <= 1:
        return _verify_one(args)
    recs, codes = [], {}
    for sid in sids:
        sub = argparse.Namespace(**dict(vars(args), server=sid))
        try:
            _verify_one(sub)
            codes[sid] = 0
        except SystemExit as e:
            codes[sid] = e.code if isinstance(e.code, int) else 1
        v = state_get(args.env, "verify") or {}
        recs.append(v if str(v.get("server")) == sid and codes[sid] in (0, 2) else
                    {"server": sid, "result": "FAIL", "effect": "UNKNOWN", "missing_tables": [], "extra_tables": []})
        print()
    order = {"PASS": 0, "PASS_WITH_WARNINGS": 1, "FAIL": 2}
    worst = max(recs, key=lambda r: order.get(r.get("result"), 2))
    effects = {r.get("effect") for r in recs} - {"DEVIATED"}  # 偏离的新服表级对账只提示,以老服为准
    if effects == {"OK"}:
        effect = "OK"
    else:
        effect = next((e for e in ("EXTRA", "MISSING", "PARTIAL", "UNKNOWN") if e in effects), "UNKNOWN")
    canary = state_get(args.env, "canary_reload") or {}
    anchor = args.reload_epoch or (canary.get("epoch") if str(canary.get("server")) == str(args.server) else None)
    state_put(args.env, "verify", {
        "ts": int(time.time()),
        "server": args.server,
        "reload_epoch": anchor,
        "md5": args.md5,
        "result": worst.get("result"),
        "tables": {r["server"]: r.get("tables") for r in recs},
        "effect": effect,
        "missing_tables": sorted({t for r in recs for t in (r.get("missing_tables") or [])}),
        "extra_tables": sorted({t for r in recs for t in (r.get("extra_tables") or [])}),
        # 全服门禁按 unload == "FAILED" 判挂账,合并时任一服 FAILED 即 FAILED
        "unload": "FAILED" if any(r.get("unload") == "FAILED" for r in recs) else recs[0].get("unload"),
        "unload_by_server": {r["server"]: r.get("unload") for r in recs},
        "per_server": {r["server"]: r.get("result") for r in recs},
    })
    print(f"=== verify 合并({args.server}) ===")
    for r in recs:
        print(f"  {r['server']}: {r.get('result')} 生效={r.get('effect')}")
    print(f"result: {worst.get('result')} | 生效={effect}")
    if any(c != 0 for c in codes.values()):
        sys.exit(2)


def _audit_servers(env):
    raw = os.environ.get(f"X3_AUDIT_SERVERS_{env.upper()}", AUDIT_SERVERS_DEFAULT.get(env, ""))
    return {x.strip() for x in raw.split(",") if x.strip()}


def _finished_sids(env, start, end):
    """窗口内出现 Reload Finished 的服 → 最大 usedTime(ms)。"""
    lk_env = LOKI[env]["env_label"]
    q_fin = f'{{env="{lk_env}", type="app/v1", module="PlayService"}} |= "** Reload Finished"'
    finished = {}
    for ts, stream, line in loki_query(env, q_fin, start, end, limit=2000):
        sid = stream.get("serverid")
        m = re.search(r"usedTime: (\d+)ms", line)
        if sid:
            finished[sid] = max(finished.get(sid, 0), int(m.group(1)) if m else 0)
    return finished


def _wait_allserver_converge(env, start, alls):
    """全服逐批派发(2026-09-24 实测约 12 服/分钟,118 服 581s 跑完):提交未满
    ALLSERVER_SETTLE_SECONDS 时每 90s 重查 Finished 数,连续两次不增长或到上限才返回。
    查早了会把还没轮到的服报成缺服,诱发重发全服 GM(隐患 #34)。"""
    t0 = int(alls.get("ts") or 0)
    if int(time.time()) - t0 >= ALLSERVER_SETTLE_SECONDS:
        return
    print(
        f"全服提交于 {_ago(t0)},逐批派发约 10 分钟才跑完 —— 每 90s 重查,等 Reload Finished 数收敛",
        flush=True,
    )
    counts = []
    for _ in range(ALLSERVER_SETTLE_MAX // 90 + 2):
        counts.append(len(_finished_sids(env, start, int(time.time()))))
        print(f"  Reload Finished: {counts[-1]}", flush=True)
        if len(counts) >= 3 and counts[-1] == counts[-2] == counts[-3]:
            break
        if int(time.time()) - t0 >= ALLSERVER_SETTLE_MAX:
            break
        time.sleep(90)
    print(f"  已收敛:{'→'.join(map(str, counts))}")


def _recheck_server(env, sid, md5, start, end, want, seen):
    """单服精确复核(serverid 标签查询,不写 state)。返回 (ok, 说明)。"""
    rows = loki_query(env, _verify_query(LOKI[env]["env_label"], sid), start, end)
    seq, problems, _, reload_start_ts = _parse_reload_rows(rows, md5)
    if reload_start_ts is None:
        return False, f"单服复核仍未见 scriptMd5={md5[:12]}… 的 Reload Start"
    if "used_ms" not in seq:
        return False, "单服复核仍未见 Reload Finished"
    miss = want - set(seq.get("cfg_files") or []) - seen
    if miss:
        return False, f"单服复核仍缺 {len(miss)} 张(本轮 tables={seq.get('tables')}):{','.join(sorted(miss)[:5])}"
    if problems:
        return False, problems[0][:160]
    if seq["used_ms"] > 3000:
        return False, f"usedTime={seq['used_ms']}ms 超过 3000ms"
    return True, f"tables={seq.get('tables')} usedTime={seq['used_ms']}ms unload={seq.get('unload')}"


VERIFY_ALL_RECHECK_MAX = 20  # 缺失超过这个数属系统性问题,逐服复核无意义
PRIOR_RELOAD_LOOKBACK = 86400


def _prior_reload(env, sid, start):
    """该服本轮窗口之前最近一次真实 reload:(epoch, md5) 或 None。
    2026-10-16:2770/2860 本轮 0 表,原因是上一轮已载过等价配置;没有这行要靠人逐服翻 Loki 自证。"""
    q = (
        f'{{env="{LOKI[env]["env_label"]}", type="app/v1", serverid="{sid}"}} '
        f'|= "** Reload Start" |= "reloadTest=False"'
    )
    best = None
    for ts, _, line in loki_query(env, q, start - PRIOR_RELOAD_LOOKBACK, start, limit=200):
        m = re.search(r"scriptMd5=([0-9a-fA-F]{32})", line)
        if m and (best is None or int(ts) > best[0]):
            best = (int(ts), m.group(1).lower())
    return (best[0] // 10**9, best[1]) if best else None


def _md5_origin(env, md5):
    """md5 在 state 里的出处:本轮 / 历史全服 / 单服登记 / 未登记。"""
    st = load_state()
    if md5 == (((st.get(env) or {}).get("allserver") or {}).get("md5") or "").lower():
        return "本轮 md5"
    for e in reversed(st.get("_plan_history") or []):
        if e.get("env") == env and (e.get("md5") or "").lower() == md5:
            return f"历史全服 {_bj(e.get('allserver_ts'))} head={(e.get('head') or '?')[:10]}"
    for n in reversed(st.get("_reload_notes") or []):
        if n.get("env") == env and n.get("md5") == md5:
            return f"已登记:{n.get('reason')}"
    return "未登记(上一轮试水 / 人工 reload?可用 note-reload 补登记)"


def _stale_host_hint(env, problems):
    """not match A B 的 B 是本 env 以前某轮全服用过的 md5 → 主机拉到了旧产物(troubleshooting #31 ①')。"""
    olds = {}
    for e in load_state().get("_plan_history") or []:
        if e.get("env") == env and e.get("md5"):
            olds[e["md5"].lower()] = e
    for p in problems:
        m = re.search(r"not match ([0-9a-f]{32})\s+([0-9a-f]{32})", p)
        if m and m.group(2) in olds:
            e = olds[m.group(2)]
            return (
                f"主机产物 {m.group(2)[:8]} 是以前一轮全服的 md5(head={(e.get('head') or '?')[:10]},"
                f"{_bj(e.get('allserver_ts'))}):主机还是旧产物,不是取值错。"
                "build-info 核 release 拉到的就是 C_new 后,用同一个构建重新 release(oops-recap 重跑)再试水;"
                "不要用 B 重发,也不必回 Step 1。见 troubleshooting #31 ①'"
            )
    return None


def _accept_arg(args):
    """--accept 的服号列表;缺 --accept-reason 立即拒绝(在 Loki 查询与收敛等待之前)。"""
    new = [s.strip() for s in (getattr(args, "accept", None) or "").split(",") if s.strip()]
    if new and not (getattr(args, "accept_reason", None) or "").strip():
        die('--accept 必须同时给 --accept-reason "<核实结论与证据;谁确认的>"(落 state,解冻依据)')
    return new


def _verify_all_accepts(args, alls, flagged, rechecked):
    """--accept 证据化豁免:须带理由、只能豁免本次问题名单里的服、必须做过逐服复核;
    按本轮全服(allserver.ts)沿用,新一轮作废。"""
    st = load_state()
    rec = (st.get(args.env) or {}).get("verify_all_accept") or {}
    if rec.get("allserver_ts") != alls.get("ts"):
        rec = {"allserver_ts": alls.get("ts"), "items": []}
    new = _accept_arg(args)
    if new:
        reason = args.accept_reason.strip()
        if not rechecked:
            die("本次没做逐服复核(无本轮 md5,或问题服 >20 属系统性问题),不接受 --accept —— 先查清根因")
        stray = sorted(set(new) - set(flagged))
        if stray:
            die(f"--accept 的 {','.join(stray)} 不在本次问题名单里({','.join(sorted(flagged)) or '空'}),不能预先豁免")
        rec["items"].append({"ts": int(time.time()), "sids": sorted(new), "reason": reason})
        st.setdefault(args.env, {})["verify_all_accept"] = rec
        save_state(st)
    return {s: it["reason"] for it in rec["items"] for s in it["sids"]}


# 只认真实失败行(与 verify-all ④ / _parse_reload_rows 同口径)。2026-10-28 gold:旧正则里裸 ValidateHotfixAssembly
# 命中成功行「** ValidateHotfixAssembly finished」,裸 not match 命中 Map 常驻日志「skill scene not match」,
# Map / Kvk 的 verify-svc 恒 FAIL、全服门禁只能 --force
SVC_FAIL_SIG = r"ValidateHotfixAssembly failed|script md5 not match|Reload rejected|reload\[[0-9]+\] FAILED|ReloadDir not exists"


def _svc_bad_query(lk_env, module, server=None):
    sid = f', serverid="{server}"' if server else ""
    # 反引号原始串:正则含反斜杠,双引号写法会 parse error 或静默 0 命中(multi-service.md)
    return f'{{env="{lk_env}", type="app/v1", module="{module}"{sid}}} |~ `{SVC_FAIL_SIG}`'


def cmd_verify_svc(args):
    """Center/Map/Kvk reload 结果核验(只读 Loki,只写 <env>.svc.<Type>.verify,不碰 Play 的 verify/observe 记录 —— 隐患 #30)。
    单服(Center 固定 61;Map --server <Play服号>,Loki serverid=服号+1):reload 序列 + 失败签名 + reload[N] 卸载。
    Map --all / Kvk:期望集 − 实际 Finished 集 = 覆盖率(审核服 9999 豁免;KVK 901~905 不在 Map allServer 范围内,单列)。
    报错对比用 level 标签(不用正文正则)，基线=reload 前同长窗口。"""
    env, svc = args.env, args.service
    typ = SVC_RELOAD[svc][1]
    module = SVC_LOKI_MODULE.get(typ, typ)
    lk_env = LOKI[env]["env_label"]
    now = int(time.time())
    canary = _svc_get(env, typ, "canary_reload") or {}
    alls = _svc_get(env, typ, "allserver") or {}
    whole = svc == "Kvk" or (svc == "Map" and args.all_server)
    rec = alls if (whole or svc == "Center") else canary  # Center 的 reload 记在 allserver(固定 61),Map 单服记 canary_reload
    epoch = args.reload_epoch or int(rec.get("epoch") or rec.get("ts") or 0)
    if not epoch:
        die(f"找不到 {svc} 的 reload 时刻(state 里没有对应记录)—— 用 --reload-epoch <unix秒> 指定")
    md5 = (args.md5 or rec.get("md5") or "").lower()
    if not re.fullmatch(r"[0-9a-f]{32}", md5):
        die("缺少 32 位 hex 的 --md5(state 里也没有这次 reload 的记录)")
    end = min(now, epoch + args.since)
    problems, notes = [], []
    start_q = (
        f'{{env="{lk_env}", type="app/v1", module="{module}"}} |= "** Reload Start" '
        f'|= "scriptMd5={md5}" |= "reloadTest=False"'
    )
    fin_q = f'{{env="{lk_env}", type="app/v1", module="{module}"}} |= "** Reload Finished"'
    started = {(s or {}).get("serverid") for _, s, _ in loki_query(env, start_q, epoch - 5, end, limit=2000)}
    finished = {}
    for _, stream, line in loki_query(env, fin_q, epoch - 5, end, limit=2000):
        sid = (stream or {}).get("serverid")
        m = re.search(r"usedTime: (\d+)ms", line)
        if sid:
            finished[sid] = max(finished.get(sid, 0), int(m.group(1)) if m else 0)
    started.discard(None)

    if whole:
        audit = _audit_servers(env)
        if svc == "Kvk":
            expected = set(KVK_SERVER_IDS)
        else:
            maps = {a["server_id"] for a in query_apps(env) if a["type"] == "MapService" and a["status"] == "Run"}
            expected = maps - set(KVK_SERVER_IDS) - audit
        bad = [r for r in loki_query(env, _svc_bad_query(lk_env, module), epoch - 5, end, limit=500)
               if (r[1] or {}).get("serverid") in expected]
        missing = sorted(expected - set(finished), key=lambda x: int(x) if x.isdigit() else 0)
        # 聚合查询会静默少返回(verify-all 4b 同源;2026-10-28 gold Map 全服报缺 1461/2221,单服查都有 Reload Finished)
        if len(missing) <= VERIFY_ALL_RECHECK_MAX:
            for s in missing:
                one_q = f'{{env="{lk_env}", type="app/v1", module="{module}", serverid="{s}"}} |= "** Reload Finished"'
                for _, _, line in loki_query(env, one_q, epoch - 5, end, limit=50):
                    m = re.search(r"usedTime: (\d+)ms", line)
                    finished[s] = max(finished.get(s, 0), int(m.group(1)) if m else 0)
            missing = [s for s in missing if s not in finished]
        absent = sorted(audit & (set(started) | set(finished)))
        print(f"=== verify-svc {svc} 全服覆盖({env}) reload@{_utc(epoch)} UTC md5={md5[:12]}… ===")
        print(f"期望 {len(expected)} 服,Reload Finished {len(set(finished) & expected)},Start {len(started & expected)}"
              + ("(审核服按预期缺席已豁免)" if svc == "Map" else ""))
        if missing:
            problems.append(f"缺 {len(missing)} 服未见 Reload Finished:{','.join(missing[:20])}{'…' if len(missing) > 20 else ''}")
        if absent:
            notes.append(f"审核服 {','.join(absent)} 竟然有 reload 记录,核对审核服名单")
        slow = {k: v for k, v in finished.items() if v > 3000}
        if slow:
            problems.append(f"{len(slow)} 服 usedTime>3000ms:{','.join(sorted(slow)[:10])}")
        sid_show = None
    else:
        sid = CENTER_SERVER_ID if svc == "Center" else str(int(args.server) + 1) if args.server and args.server.isdigit() else None
        if sid is None:
            die("Map 单服核验必须给 --server <Play服号>(Loki serverid=服号+1);全服用 --all-server")
        if svc == "Map":
            print(f"  Map 单服:--server {args.server}(Play 服号)→ Loki serverid={sid}")
        rows = loki_query(env, _verify_query(lk_env, sid, module), epoch - 60, end)
        bad = loki_query(env, _svc_bad_query(lk_env, module, sid), epoch - 5, end, limit=500)
        seq, p, n, rs = _parse_reload_rows(rows, md5)
        problems += p
        notes += n
        print(f"=== verify-svc {svc} 单服 {sid}({env}) reload@{_utc(epoch)} UTC md5={md5[:12]}… ===")
        if rs is None:
            problems.append(
                f"窗口内未找到 scriptMd5={md5} 的 Reload Start(GM 未送达 / 窗口不对 / md5 混用)"
                + (f";--server 要填 Play 服号而非 Loki serverid(误填 {args.server} 会去查 {sid})" if svc == "Map" else "")
            )
        else:
            if "used_ms" not in seq:
                problems.append("未见 Reload Finished —— reload 未完成或中途取消")
            elif seq["used_ms"] > 3000:
                problems.append(f"usedTime={seq['used_ms']}ms 超过 3000ms 阈值")
            if "dll_loaded" not in seq:
                notes.append("未见 LoadHotfixAssembly load success(纯配置热更属预期)")
            if "tables" in seq:
                notes.append(f"{seq['tables']} tables reloaded:{','.join(sorted(seq.get('cfg_files') or []))[:300]}")
            if "unload" not in seq:
                notes.append("窗口内未观察到 reload[N] success/FAILED(卸载最长 60s,可稍后加大 --since)")
        sid_show = sid

    for _, stream, line in bad:
        problems.append(f"失败签名 [{(stream or {}).get('serverid')}]:{line[-160:]}")
    # 报错对比:基线 = reload 前同长窗口,观察 = reload 后(level 标签,不用正文正则)
    span = max(end - epoch, 60)
    # Kvk 与 Map 同为 MapService 模块:不限 901~905 会把紧挨着的 Map 全服 reload 的 warn 算成 Kvk 激增(2026-10-28 gold)
    err_sid = "|".join(KVK_SERVER_IDS) if svc == "Kvk" else sid_show
    base, base_n, _ = _collect_errors(env, err_sid, epoch - span, epoch, module=module)
    obs, obs_n, _ = _collect_errors(env, err_sid, epoch, end, module=module)
    err_p, surged, lowfreq = _diagnose(base, obs, span / 60.0, span / 60.0)
    _print_diagnosis(err_p, surged, lowfreq)
    if err_p or surged:
        problems.append(f"报错对比:新增 {len(err_p)} 类 / 激增 {len(surged)} 类(基线 {base_n} 条 → 观察 {obs_n} 条)")
    for n in notes:
        print(f"  [note] {n}")
    result = "FAIL" if problems else "PASS"
    for p in problems:
        print(f"  [problem] {p}")
    print(f"result: {result}")
    _svc_put(env, typ, "verify", {
        "ts": now, "result": result, "reload_epoch": epoch, "md5": md5, "server": sid_show or "all",
        "problems": problems[:10],
    })
    if problems:
        sys.exit(2)


def cmd_verify_all(args):
    _accept_arg(args)
    lk_env = LOKI[args.env]["env_label"]
    now = int(time.time())
    alls = state_get(args.env, "allserver") or {}
    canary = state_get(args.env, "canary_reload") or {}
    md5_arg = (getattr(args, "md5", None) or "").lower()
    if md5_arg:
        rec = (alls.get("md5") or "").lower()
        print(
            f"[note] verify-all 不按 --md5 过滤,已忽略;按 state 本轮全服记录核对(全服 md5={rec or '无记录'})"
            + (";⚠ 与给的 --md5 不一致,先核实全服用的是哪一版" if rec and rec != md5_arg else "")
        )
    if args.since is not None:
        start = now - args.since
    elif alls.get("ts"):
        start = int(alls["ts"]) - 60
    else:
        start = now - 900
    if alls.get("ts") and not args.no_wait:
        _wait_allserver_converge(args.env, start, alls)
        now = int(time.time())
    # 1) Reload Finished 覆盖率 + usedTime
    finished = _finished_sids(args.env, start, now)
    # 2) 逐服 tables reloaded 数量(核心兜底:抓"reload 成功但读的是旧产物")
    q_tbl = (
        f'{{env="{lk_env}", type="app/v1", module="PlayService"}} '
        f'|~ "\\\\*\\\\* ReloadTable finished, [0-9]+ tables reloaded"'
    )
    rows_tbl = loki_query(args.env, q_tbl, start, now, limit=2000)
    tables_by_sid = {}
    for ts, stream, line in rows_tbl:
        sid = stream.get("serverid")
        m = re.search(r"ReloadTable finished, (\d+) tables reloaded", line)
        if sid and m:
            # 窗口内可能多次 reload;取最大值反映"读到过新产物"的最好情况
            tables_by_sid[sid] = max(tables_by_sid.get(sid, 0), int(m.group(1)))
    # 2b) 逐服**实际载入了哪几张表**(生效校验的表级证据,比 tables 数字可靠)
    q_cfg = (
        f'{{env="{lk_env}", type="app/v1", module="PlayService"}} '
        f'|= "ReloadAllLoadedCfgByFilenames"'
    )
    rows_cfg = loki_query(args.env, q_cfg, start, now, limit=2000)
    files_by_sid = {}
    for ts, stream, line in rows_cfg:
        sid = stream.get("serverid")
        if not sid or "ReloadAllLoadedCfgByFilenames:" not in line:
            continue
        part = line.split("ReloadAllLoadedCfgByFilenames:", 1)[1].strip()
        files_by_sid.setdefault(sid, set()).update(
            x.strip() for x in part.split(",") if x.strip()
        )
    # 并入本轮更早(试水阶段)已确认载入的表:试水服在全服批次里自然是 0 tables,不算漏
    effect_seen = state_get(args.env, "effect_seen") or {}
    for sid, fl in effect_seen.items():
        files_by_sid.setdefault(sid, set()).update(fl)

    # 3) 失败扫描
    q_bad = (
        f'{{env="{lk_env}", type="app/v1", module="PlayService", level=~"error|warn|warning"}}'
        f' |~ "ValidateHotfixAssembly|Reload rejected|ReloadDir|FAILED"'
    )
    bad_rows = loki_query(args.env, q_bad, start, now, limit=1000)
    # 4) 在线服清单 + 预期缺席(审核服 GM 拒收,必然无 Reload Finished)
    apps = [
        a
        for a in query_apps(args.env)
        if a["type"] == "PlayService" and a["status"] == "Run"
    ]
    all_ids = {a["server_id"] for a in apps}
    sid_to_host = {a["server_id"]: a["host"] for a in apps}
    all_hosts = {a["host"] for a in apps}
    audit = _audit_servers(args.env) & all_ids
    canary_sids = set(_sids(canary.get("server")))  # 一新一老可能是两个
    _k = lambda x: int(x) if x.isdigit() else 0
    got = set(finished)
    missing = sorted(all_ids - got - audit, key=_k)
    slow = {k: v for k, v in finished.items() if v > 3000}

    plan = state_get(args.env, "plan")
    want = set((plan or {}).get("tables") or [])
    lack = {}
    if want:
        for sid in all_ids - audit:
            miss = want - files_by_sid.get(sid, set())
            if miss:
                lack[sid] = sorted(miss)

    # 4b) 聚合查询会静默少返回(2026-09-24:4 服被报缺表,单服查全部 PASS;重跑聚合 118/118)。
    #     缺失名单逐服用 serverid 精确复核,复核仍失败才算 problem。
    suspects = sorted(set(missing) | set(lack), key=_k)
    md5 = alls.get("md5") or canary.get("md5")
    recheck_ok, recheck_bad = [], {}
    recheck_note = None
    if suspects and not md5:
        recheck_note = "state 无本轮全服/试水 md5,跳过逐服复核"
    elif len(suspects) > VERIFY_ALL_RECHECK_MAX:
        recheck_note = (
            f"缺失 {len(suspects)} 服 > {VERIFY_ALL_RECHECK_MAX},属系统性问题,不逐服复核"
        )
    elif suspects:
        for sid in suspects:
            ok, why = _recheck_server(
                args.env, sid, md5, start, now, want, set(effect_seen.get(sid) or [])
            )
            if ok:
                recheck_ok.append((sid, why))
            else:
                recheck_bad[sid] = why
        ok_ids = {s for s, _ in recheck_ok}
        missing = [s for s in missing if s not in ok_ids]
        lack = {s: m for s, m in lack.items() if s not in ok_ids}
    # 4c) 复核仍失败的服附自证上下文:本轮之前最近一次 reload 是哪个 md5、出处是什么
    for sid in recheck_bad:
        try:
            prior = _prior_reload(args.env, sid, start)
        except RuntimeError as e:  # 辅助上下文,查不到也不能吞掉 CHECK_REQUIRED
            recheck_bad[sid] += f";本轮之前的 reload 查询失败({str(e)[:80]})"
            continue
        recheck_bad[sid] += (
            f";本轮之前最近一次 reload {_bj(prior[0])}(北京时间)scriptMd5={prior[1][:12]}…"
            f"[{_md5_origin(args.env, prior[1])}]"
            if prior
            else f";本轮之前 {PRIOR_RELOAD_LOOKBACK // 3600}h 内无 reload(若部署版本较新,c-prev 看分组)"
        )

    # 4d) 证据化豁免(--accept):人工核实过的服从问题名单里剔除,豁免与理由落 state,作为解冻依据
    flagged = set(missing) | set(lack) | set(slow)
    flagged |= {s for s, n in tables_by_sid.items() if n == 0 and s not in canary_sids}
    flagged |= {(stream or {}).get("serverid") for _, stream, _ in bad_rows}
    flagged.discard(None)
    accepted = _verify_all_accepts(args, alls, flagged, rechecked=recheck_note is None)
    acc_used = {s: accepted[s] for s in flagged if s in accepted}
    if acc_used:
        missing = [s for s in missing if s not in acc_used]
        lack = {s: m for s, m in lack.items() if s not in acc_used}
        slow = {s: v for s, v in slow.items() if s not in acc_used}
        bad_rows = [r for r in bad_rows if (r[1] or {}).get("serverid") not in acc_used]

    # 5) tables reloaded 分布分析(试水服在全服批次 0 表属预期,不参与)
    tbl_eval = {s: n for s, n in tables_by_sid.items() if s not in canary_sids and s not in acc_used}
    tables_zero = sorted([sid for sid, n in tbl_eval.items() if n == 0], key=_k)
    tables_gt0 = {sid: n for sid, n in tbl_eval.items() if n > 0}
    problems = []
    if args.expect_tables > 0:
        below = sorted(
            [sid for sid, n in tbl_eval.items() if n < args.expect_tables], key=_k
        )
        if below:
            problems.append(
                f"tables reloaded < 预期 {args.expect_tables} 的服 {len(below)}/{len(tbl_eval)}:"
                f"{','.join(below[:30])}{'...' if len(below) > 30 else ''}"
            )
    elif tables_zero and tables_gt0:
        # 智能检测:0 表与 >0 表同时出现 → 逐主机核对,能定位到"哪些主机没释放到位"
        hosts_all_zero = set(sid_to_host.get(s) for s in tables_zero) - set(
            sid_to_host.get(s) for s in tables_gt0
        )
        hosts_all_zero.discard(None)
        if hosts_all_zero:
            problems.append(
                f"tables reloaded 分布异常:{len(tables_zero)} 服=0, {len(tables_gt0)} 服>0。"
                f"以下 {len(hosts_all_zero)} 台主机下的服全部 tables=0(强烈怀疑这些主机没释放到位,"
                f"回去检查上次 release 的 --servers 是否为 all):"
                f"{','.join(sorted(hosts_all_zero)[:15])}{'...' if len(hosts_all_zero) > 15 else ''}"
            )

    # 5b) 表级生效校验:plan 登记的表,必须在**每个在线服**上都载入过(审核服除外)
    if want and lack:
        by_host = {}
        for sid in lack:
            by_host.setdefault(sid_to_host.get(sid, "?"), []).append(sid)
        problems.append(
            f"**生效校验失败**:plan 的 {len(want)} 张表未在 {len(lack)}/{len(all_ids - audit)} 个服上载入"
            f"(已逐服复核)。涉及主机 {len(by_host)} 台:"
            + ",".join(f"{h}({len(v)}服)" for h, v in sorted(by_host.items())[:10])
            + (" ..." if len(by_host) > 10 else "")
            + "。强烈怀疑这些主机没释放到位"
        )
    elif plan is None:
        print("[note] 未登记 plan,跳过表级生效校验(建议 Step 1 后跑 plan 子命令)")

    # 5c) 玩家 meta 初始化异常(2026-11-17:全服后导量服每个新号 FurnitureMeta.OnInit NRE,
    #     Reload 覆盖率/表级生效全 PASS,36 分钟后才由线上告警发现)。全 PlayService,不看基线
    init_errs, _ = _collect_init_errors(args.env, None, start, now)
    init_errs = {s: c for s, c in init_errs.items() if s not in acc_used}
    if init_errs:
        problems.append(
            f"**玩家 meta 初始化异常** {sum(c['n'] for c in init_errs.values())} 条 / {len(init_errs)} 服"
            "(新号/玩家加载时抛异常被 catch,存档残缺;细节跑 newplayer-check):"
            + ";".join(_fmt_init_errors(init_errs, 5))
        )

    expect_n = len(all_ids - audit)
    print(f"=== verify-all ({args.env}) 窗口起点 {_ago(start)} ===")
    print(
        f"在线 PlayService: {len(all_ids)}(共 {len(all_hosts)} 台主机);"
        f"Reload Finished: {len(got)};采到 ReloadTable 数据: {len(tables_by_sid)}"
    )
    exp = [f"{s}(审核服)" for s in sorted(audit, key=_k)]
    for cs in sorted(canary_sids & set(all_ids), key=_k):
        exp.append(f"{cs}(试水服,本轮 0 表属预期)")
    exp += [f"{s}(人工豁免:{r[:60]})" for s, r in sorted(acc_used.items(), key=lambda x: _k(x[0]))]
    if exp:
        print(f"预期缺席/豁免:{','.join(exp)}")
    if recheck_ok:
        print(
            f"[note] 聚合查询少返回,单服复核 PASS {len(recheck_ok)} 服:"
            + ",".join(s for s, _ in recheck_ok[:20])
        )
    if recheck_note:
        print(f"[note] {recheck_note}")
    if want:
        print(
            f"生效校验:plan {len(want)} 张表 → 已全部载入的服 "
            f"{expect_n - len(lack)}/{expect_n}"
        )
        for sid, miss in sorted(lack.items(), key=lambda x: _k(x[0]))[:10]:
            print(
                f"  [缺] sid={sid} host={sid_to_host.get(sid)} 缺 {len(miss)} 张:"
                f"{','.join(miss[:5])}{'...' if len(miss) > 5 else ''}"
                + (f"({recheck_bad[sid]})" if sid in recheck_bad else "")
            )
        if len(lack) > 10:
            print(f"  ...另有 {len(lack) - 10} 个服缺表")
    if tables_by_sid:
        avg = sum(tables_gt0.values()) / max(1, len(tables_gt0))
        print(
            f"tables reloaded 分布:>0 共 {len(tables_gt0)} 服(平均 {avg:.1f} 张),"
            f"=0 共 {len(tables_zero)} 服"
        )
    if missing:
        print(
            f"[problem] 未见 Reload Finished 的在线服({len(missing)},已逐服复核):"
            f"{','.join(missing[:30])}{'...' if len(missing) > 30 else ''}"
        )
        for sid in missing[:10]:
            if sid in recheck_bad:
                print(f"  sid={sid}:{recheck_bad[sid]}")
    if slow:
        print(f"[problem] usedTime>3000ms 的服:{slow}")
    for p in problems:
        print(f"[problem] {p}")
    if bad_rows:
        print(f"[problem] 失败/异常日志 {len(bad_rows)} 条,样例:")
        seen = set()
        for ts, stream, line in bad_rows[:50]:
            key = (stream.get("serverid"), line[-100:])
            if key in seen:
                continue
            seen.add(key)
            t = datetime.datetime.fromtimestamp(ts / 1e9, datetime.timezone.utc).strftime("%H:%M:%S")
            print(f"  {t} sid={stream.get('serverid')} {line[-160:]}")
            if len(seen) >= 10:
                break
    ok = not missing and not bad_rows and not slow and not problems
    state_put(args.env, "verify_all", {
        "ts": int(time.time()), "allserver_ts": alls.get("ts"), "result": "PASS" if ok else "CHECK_REQUIRED",
        "flagged": sorted(flagged, key=_k), "accepted": acc_used,
    })
    if ok:
        print("result: PASS" + (f"(accepted {len(acc_used)} 服:{','.join(sorted(acc_used, key=_k))})" if acc_used else ""))
        if acc_used:
            print(f"  豁免依据已落 state.{args.env}.verify_all_accept(也是构建解冻的依据)")
        BG.auto_release(args.env)
    else:
        print("result: CHECK_REQUIRED")
        if recheck_bad:
            print(
                f"  ▶ 核实为假阳性(如本轮之前已载过等价配置),把证据给用户、**用户确认后**:verify-all --env {args.env} "
                '--accept <服,逗号分隔> --accept-reason "<结论、证据、谁确认>",豁免落 state 并按 PASS 收尾(会自动解冻构建)'
            )
        BG.remind(args.env)  # 补救可能要补释放,仍需同一份镜像
        sys.exit(2)


# ---------------- canary(试水服选定) ----------------

CANARY_LOGIN_THRESHOLD = 50  # 及格线:近1h登录数(运维定,2026-07-15)
CANARY_WINDOW = "1h"
CANARY_PREFER = "2300"  # 默认优先试水服(文档惯例,长期活跃达标)
CPREV_EXCLUDE_MAX_AGE = 12 * 3600  # c-prev 偏名单的保鲜期,超了仍排除但提示重跑
# 新号建号路径(isNew)覆盖 —— 2026-11-17 gold 事故:试水服 2160 是老服、观察期 0 个新号,
# 三检查点全过;全服后导量服 3140 每个新号都在 FurnitureMeta.OnInit 抛 NRE(默认家具/皮肤没建全),
# 36 分钟后才由线上告警发现。试水服必须正在进新号,观察期必须真有新号建出来。
CANARY_REG_THRESHOLD = 10  # 试水服近 1h 新号注册及格线(BI user_register)
NEWPLAYER_MIN_REG = 3  # 观察期内试水服至少要有几个新号注册,才算建号路径被检验过
INIT_ERR_KEY = "ServerPlayer.InitFromData error"  # 玩家 meta 初始化异常(被 catch 后只写日志,存档残缺)


def _bi_count_by_sid(env, tb, window="1h", at=None):
    """BI 表 tb 在 [at-window, at] 内按服计数(at 缺省=now)。返回 {sid: count} 降序。"""
    lk = LOKI[env]
    q = (
        f'sum by (sid) (count_over_time({{env="{lk["env_label"]}", type="bi/v1", '
        f'tbName="{tb}"}} | pattern "<_>|<_>|<sid>|<_>" [{window}]))'
    )
    cmd = [
        "curl",
        "-s",
        "--max-time",
        "120",
        "-G",
        f"{lk['addr']}/loki/api/v1/query",
        "-H",
        f"X-Scope-OrgID: {lk['org']}",
        "--data-urlencode",
        f"query={q}",
    ]
    if at:
        cmd += ["--data-urlencode", f"time={int(at)}"]
    d = _loki_json(cmd)
    out = {}
    for item in d.get("data", {}).get("result", []):
        sid = item.get("metric", {}).get("sid", "")
        if sid.isdigit():
            out[sid] = int(float(item.get("value", [0, "0"])[1]))
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


def _sids(servers):
    """试水服字段可能是 "2300" 或 "2300,3140"(一新一老),统一拆成字符串列表。"""
    return [x.strip() for x in str(servers or "").split(",") if x.strip()]


def _canary_mix_lack(sids, reg):
    """一新一老是否齐全:新服 = 近 1h 新号 ≥ CANARY_REG_THRESHOLD,老服 = 其余。返回缺什么(空串 = 齐全)。"""
    new = [s for s in sids if reg.get(s, 0) >= CANARY_REG_THRESHOLD]
    old = [s for s in sids if s not in new]
    if new and old:
        return ""
    got = ",".join(f"{s}(新号{reg.get(s, 0)})" for s in sids)
    if not new:
        return (f"缺新服:{got} 都不是近{CANARY_WINDOW}新号≥{CANARY_REG_THRESHOLD} 的服,观察期测不到新号建号路径"
                "(2026-11-17 试水老服漏掉导量服每个新号 NRE)—— 加一个正在导量的服")
    return f"缺老服:{got} 都在进新号,存量玩家路径没人验 —— 加一个老服"


def query_login_activity(env, window="1h"):
    """各服近 window 登录数(BI user_login 计数),代理 CCU 活跃度。返回 {sid: count} 降序。"""
    return _bi_count_by_sid(env, "user_login", window)


def query_register_activity(env, window="1h", at=None):
    """各服 window 内新号注册数(BI user_register)。返回 {sid: count} 降序。"""
    return _bi_count_by_sid(env, "user_register", window, at)


def query_register_between(env, start, end):
    """[start, end] 内各服新号注册数。窗口按秒取整,不足 60s 按 60s。"""
    return query_register_activity(env, f"{max(int(end - start), 60)}s", at=end)


def _collect_init_errors(env, server, start, end):
    """窗口内 PlayService 的玩家 meta 初始化异常,按服聚合。
    server:None=全部服;"a|b"=多服正则。返回 ({sid: {n, metas{meta/phase: n}, players[], sample}}, 是否截断)。"""
    lk_env = LOKI[env]["env_label"]
    sid = f', serverid{"=~" if server and "|" in server else "="}"{server}"' if server else ""
    q = f'{{env="{lk_env}", type="app/v1", module="PlayService"{sid}}} |= "{INIT_ERR_KEY}"'
    rows, truncated = _loki_rows_bisect(env, q, start, end)
    out = {}
    for _ts, stream, line in rows:
        s = str(stream.get("serverid") or "?")
        c = out.setdefault(s, {"n": 0, "metas": {}, "players": [], "sample": line})
        c["n"] += 1
        m = re.search(r"meta: (\w+), phase: (\w+)", line) or re.search(r"data for meta (\w+)", line)
        key = "/".join(g for g in m.groups() if g) if m else "?"
        c["metas"][key] = c["metas"].get(key, 0) + 1
        p = re.search(r"ID\[(\d+)\]", line)
        if p and p.group(1) not in c["players"]:
            c["players"].append(p.group(1))
    return out, truncated


def _fmt_init_errors(errs, limit=10):
    lines = []
    for s, c in sorted(errs.items(), key=lambda kv: -kv[1]["n"])[:limit]:
        metas = ",".join(f"{k}x{v}" for k, v in sorted(c["metas"].items(), key=lambda kv: -kv[1]))
        lines.append(f"服 {s}: {c['n']} 条 / {len(c['players'])} 个玩家  meta={metas}")
    return lines


def cmd_newplayer_check(args):
    """新号建号体检:窗口内各服新号注册数 vs 玩家 meta 初始化异常(InitFromData error)。
    有任何初始化异常 → FAIL exit 2;点名了服但窗口内新号不足 --min-reg → INCONCLUSIVE exit 3。
    用途:试水后/全服后/收尾抽查;observe-gate 内置同一检查。"""
    now = int(time.time())
    start = args.reload_epoch or now - args.minutes * 60
    end = min(now, start + args.minutes * 60) if args.reload_epoch else now
    server = None if args.server in (None, "", "all") else args.server.replace(",", "|")
    fmt = lambda e: datetime.datetime.fromtimestamp(e, datetime.timezone.utc).strftime("%m-%d %H:%M:%S")
    print(f"=== newplayer-check ({args.env}) 服={args.server or 'all'} 窗口 [{fmt(start)}~{fmt(end)}] UTC ===")
    try:
        reg = query_register_between(args.env, start, end)
    except RuntimeError as e:
        reg, reg_err = {}, str(e)
    else:
        reg_err = None
    if server:
        reg = {s: n for s, n in reg.items() if re.fullmatch(server, s)}
    errs, trunc = _collect_init_errors(args.env, server, start, end)
    reg_total = sum(reg.values())
    print(f"新号注册 {reg_total} 个" + (f"(查询失败:{reg_err})" if reg_err else "")
          + (":" + ",".join(f"{s}={n}" for s, n in list(reg.items())[:10]) if reg else ""))
    if errs:
        print(f"[problem] 玩家 meta 初始化异常 {sum(c['n'] for c in errs.values())} 条" + ("(已截断)" if trunc else "") + ":")
        for ln in _fmt_init_errors(errs):
            print("  " + ln)
        s0 = next(iter(errs.values()))["sample"]
        print("  样例: " + s0[:400].replace("\n", " | "))
        print("result: FAIL —— 新号/玩家加载时 meta 初始化抛异常(被 catch 后存档残缺),"
              "与本次热更相关则回滚或修复;不可继续全服")
        sys.exit(2)
    if server and (reg_err or reg_total < args.min_reg):
        print(f"result: INCONCLUSIVE —— 窗口内新号注册 {reg_total} < {args.min_reg},建号路径没被检验到"
              "(换正在导量的服,或延长窗口)")
        sys.exit(3)
    print(f"result: PASS —— 新号 {reg_total} 个,初始化异常 0 条")


def cmd_canary(args):
    act = query_login_activity(args.env, args.window)
    if not act:
        die("未取到任何服的登录活跃度(BI user_login 无数据?检查环境/时间)")
    # c-prev 报版本不一致 / 偏离的服不能当试水服:试水 verify 以主组版本为基线。
    # 2026-10-16 gold:偏离 44 个服而 c-prev 的 CHECK 只列得下 10 个,默认试水服 2300 正在没列出的那些里
    # —— 名单由 c-prev 全量落 state.cprev_exclude,这里默认自动排除,不再靠人照抄 CHECK 行。
    manual = {s.strip() for s in (getattr(args, "exclude", None) or "").split(",") if s.strip()}
    audit = _audit_servers(args.env)  # 审核服不再进 cprev_exclude,这里单独兜住,不能成为试水服
    rec = state_get(args.env, "cprev_exclude") or {}
    if rec and (rec.get("type") or "PlayService") != "PlayService":
        print(
            f"[warn] state 里的 c-prev 偏名单是 {rec.get('type')} 的,不用作 Play 试水服排除 "
            "—— 重跑 c-prev --type PlayService"
        )
        rec = {}
    auto = {str(s) for s in (rec.get("servers") or [])} if rec else set()
    if auto:
        shown = ",".join(sorted(auto)[:10]) + (f",…(共 {len(auto)} 个)" if len(auto) > 10 else "")
        print(f"已按 c-prev 排除 {len(auto)} 个偏离服({_ago(rec.get('ts'))}落 state):{shown}")
        if int(time.time()) - int(rec.get("ts") or 0) > CPREV_EXCLUDE_MAX_AGE:
            print(
                f"[warn] 该名单已超 {CPREV_EXCLUDE_MAX_AGE // 3600}h,期间新偏离服没覆盖 "
                "—— 本次仍按它排除(排除只缩候选,不会选错),但先重跑 c-prev 刷新名单"
            )
    # c-prev 偏离服只能当新服(用户 2026-11-17 定:导量服常因开服晚起在更新的镜像上而被判偏离;
    # 作新服试水时 verify 的表级对账只提示)。--exclude 与审核服一律不能当试水服。
    hard = manual | audit
    excluded = manual | auto | audit
    picked = _sids(args.server)
    for s in picked:
        if s not in hard:
            continue
        which, why = ("--exclude", "(版本与主组不一致?)") if s in manual else ("审核服名单", "(审核服 GM 拒收 reload)")
        print(f"[拦截] 服 {s} 在{which}里{why},不能作试水服")
        sys.exit(2)
    if manual:
        print(f"已排除 {len(manual)} 个服(--exclude):{','.join(sorted(manual))}")
    act_new = {s: v for s, v in act.items() if s not in hard}  # 新服候选:偏离服也可以
    act = {s: v for s, v in act.items() if s not in excluded}  # 老服候选
    if not act_new:
        die("排除后没有剩余候选服")
    qualified = {s: v for s, v in act.items() if v >= args.threshold}
    qualified_new = {s: v for s, v in act_new.items() if v >= args.threshold}
    # 一新一老(2026-11-17 事故后,用户定):老服验存量玩家路径,新服(正在进新号)验 isNew 建号路径
    try:
        reg = query_register_activity(args.env, args.window)
    except RuntimeError as e:
        print(f"[warn] 新号注册数查询失败({e}),分不出新服/老服;reload 门禁会再核一次")
        reg = None
    new_q = {} if reg is None else {s: reg.get(s, 0) for s in qualified_new if reg.get(s, 0) >= CANARY_REG_THRESHOLD}
    old_q = {s: v for s, v in qualified.items() if s not in new_q}
    act_all = {**act, **act_new}
    total = len(act_all)
    vals = sorted(act_all.values())
    median = vals[len(vals) // 2]
    print(
        f"=== canary 选服 ({args.env}) 窗口={args.window} 一新一老:登录≥{args.threshold};"
        f"新服=近{args.window}新号≥{CANARY_REG_THRESHOLD} ==="
    )
    print(f"在线活跃服 {total},登录合格 {len(set(qualified) | set(new_q))}(新服 {len(new_q)} / 老服 {len(old_q)}),全服登录中位={median}")
    if args.threshold < CANARY_LOGIN_THRESHOLD or args.window != CANARY_WINDOW:
        print(
            f"[warn] gold 标准流程试水 reload 门禁固定按近{CANARY_WINDOW}登录≥{CANARY_LOGIN_THRESHOLD}校验,"
            "这里调过的阈值/窗口选出的服可能在 reload 被拦"
        )

    if picked:
        # 校验指定的试水服组合
        for s in picked:
            v = act_all.get(s)
            if v is None:
                die(f"服 {s} 无登录活跃度数据(可能非在线/无流量),不可作试水服")
            if v < args.threshold:
                print(
                    f"[拦截] 服 {s} 登录={v} < 及格线 {args.threshold},不达标,不能作试水服。"
                    f"换一个达标服,或用 --list 看候选。"
                )
                sys.exit(2)
        if reg is not None:
            lack = _canary_mix_lack(picked, reg)
            if lack:
                print(f"[拦截] 试水服 {args.server} {lack},或用 --list 看候选。")
                sys.exit(2)
        for s in picked:
            if s in auto and (reg is None or reg.get(s, 0) < CANARY_REG_THRESHOLD):
                print(f"[拦截] 服 {s} 在 c-prev 偏名单里(版本与主组不一致?),只能当新服(近{args.window}新号≥{CANARY_REG_THRESHOLD}),不能当老服")
                sys.exit(2)
        rank = sorted(act_all, key=lambda x: -act_all[x])
        for s in picked:
            kind = "" if reg is None else ("新服" if reg.get(s, 0) >= CANARY_REG_THRESHOLD else "老服")
            print(
                f"[OK] 试水服 {s} {kind} 登录={act_all[s]}/{args.window}"
                + (f"、新号={reg.get(s, 0)}" if reg is not None else "")
                + ("(c-prev 偏离:verify 表级对账只提示)" if s in auto else "")
                + f"(排名 {rank.index(s) + 1}/{total})"
            )
        return

    if args.list:
        print("合格候选服(登录降序;新 = 正在进新号的新服,其余为老服):")
        for s, v in sorted({**qualified, **{k: qualified_new[k] for k in new_q}}.items(), key=lambda kv: -kv[1]):
            tag = f"  新号={reg.get(s, 0)}{'  新' if s in new_q else ''}" if reg is not None else ""
            print(f"  {s}: {v}{tag}{'  (c-prev 偏离,只能当新服)' if s in auto else ''}")
        return

    # 自动推荐:老服优先 CANARY_PREFER,否则老服池中位活跃度(避开最高活跃,降低试水冲击);新服取新号最多的(当前导量服)。
    # 新号查询失败时只能按旧规则推荐一个服,由 reload 门禁兜底。
    if reg is None:
        if not qualified:
            die(f"无任何服达到及格线 {args.threshold}(全服活跃度偏低?降低 --threshold 或人工指定)")
        rec = CANARY_PREFER if CANARY_PREFER in qualified else list(qualified)[len(qualified) // 2]
        print(f"推荐试水服: {rec}(登录={qualified[rec]};新号查询失败,无法配新服,先重试 canary)")
        return
    if not new_q:
        die(
            f"登录合格的服里没有近{args.window}新号≥{CANARY_REG_THRESHOLD} 的新服(c-prev 偏离服也算过了)"
            " —— 新号建号路径无法在试水期检验(导量停了?);告知用户后由用户决定"
            "(指定试水服 + reload --force --force-reason)"
        )
    if not old_q:
        die("登录合格的服全都在进新号,没有老服可配 —— 告知用户后由用户决定(指定试水服 + reload --force --force-reason)")
    new = max(new_q, key=lambda s: new_q[s])
    if CANARY_PREFER in old_q:
        old, why = CANARY_PREFER, "默认优先服"
    else:
        old, why = list(old_q)[len(old_q) // 2], "默认服不可用,取老服池中位活跃度"
    print(
        f"推荐试水服: {old},{new}(老服 {old} 登录={qualified[old]},{why};"
        f"新服 {new} 登录={qualified_new[new]}、近{args.window}新号={new_q[new]},新号最多"
        + (";在 c-prev 偏离名单里,verify 表级对账只提示" if new in auto else "") + ")"
    )
    print("覆盖方式: reload/verify/observe-gate 都用 --server(s) <老服>,<新服>;先用 canary --server <老服>,<新服> 校验")


# ---------------- watch-errors(观察期异常检查) ----------------


def _err_signature(line):
    """错误签名:去数字/GUID 后归一化,用于聚类(对齐 x3-beta-err split_body.build_dedup_key)。"""
    s = re.sub(r"[0-9a-fA-F]{8}-[0-9a-fA-F-]{20,}", "", line)  # GUID
    s = re.sub(r"\d+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:200]


# 热更固有噪声白名单:命中即跳过,不计入异常判定。
#   - reload[N] success:旧程序集卸载成功,用 error 级打点触发钉钉(非故障)
#   - AsyncCall / ErrCodeAsyncCallTimeout:热更会取消所有 AsyncCall,逻辑层收到 timeout ack,
#     这是《方案介绍.md》明示的热更正常副作用("不应立即重试")
# ⚠ 首次真实 gold 全流程跑通后,按实际观察到的热更固有噪声补充此表。
HOTFIX_NOISE = [
    lambda s: "reload[" in s and "success" in s,
    lambda s: "ErrCodeAsyncCallTimeout" in s,
    lambda s: "AsyncCall" in s and ("Timeout" in s or "timeout" in s),
    # reload 的 STW tick 尖峰,每服 1~2 条(2026-10-28 gold Map 全服 56 服各 1 条,均在该服 Reload Finished 后 40s 内)。
    # 用户 10-28 裁定全局忽略,代价:观察期对持续卡顿不再敏感。原文 "Thread[N:] maybe too busy",中间有 [N:]
    lambda s: "maybe too busy" in s,
]


def _loki_rows_bisect(env, q, start, end, limit=1000, min_span=30):
    """命中数触顶即对半拆窗口重查(隐患#40:服务端静默截断)。返回 (rows, 拆到最小窗口仍触顶)。
    observe-gate 的观察窗被截断会少算报错 → 误 PASS,所以不能只打印"达上限"了事。"""
    rows = loki_query(env, q, start, end, limit=limit)
    if len(rows) < limit:
        return rows, False
    if end - start <= min_span:
        return rows, True
    mid = (start + end) // 2
    a, ta = _loki_rows_bisect(env, q, start, mid, limit, min_span)
    b, tb = _loki_rows_bisect(env, q, mid, end, limit, min_span)
    return a + b, ta or tb


def _collect_errors(env, server, start, end, module=None):
    """采集窗口内 error/warn(过滤热更固有噪声),按签名聚类。
    返回 ({sig: {cnt, sample, has_error}}, 总条数, 是否截断)。module 非空时加 module 标签(Center/Map 服号与 Play 会撞)。"""
    lk_env = LOKI[env]["env_label"]
    mod = f'module="{module}", ' if module else ""
    # server=None:整个 module(全服覆盖核验);"a|b|c":多服正则
    sid = f'serverid{"=~" if "|" in server else "="}"{server}", ' if server else ""
    q = (
        f'{{env="{lk_env}", type="app/v1", {mod}{sid}'
        f'level=~"error|warn|warning"}}'
    )
    rows, truncated = _loki_rows_bisect(env, q, start, end)
    clusters = {}
    for ts, stream, line in rows:
        if any(f(line) for f in HOTFIX_NOISE):
            continue
        sig = _err_signature(line)
        if not sig:
            continue
        is_err = stream.get("level") == "error"
        c = clusters.setdefault(sig, {"cnt": 0, "sample": line, "has_error": False})
        c["cnt"] += 1
        c["has_error"] = c["has_error"] or is_err
    return clusters, len(rows), truncated


# 只认挂账日志原文(troubleshooting #4 `Reload rejected: N leaked context(s) parked`、#8 `reload[N] FAILED`)
INFRA_ERR_RE = re.compile(r"reload\[\d+\] FAILED|Reload rejected|leaked context\(s\) parked")


def _err_category(sample):
    """infra = 热更自身的挂账 / 泄漏 / 被拒(只用于记录与汇报;判定不变,照样 ABORT)。"""
    return "infra" if INFRA_ERR_RE.search(sample or "") else "business"


def _diagnose(base, obs, obs_min, base_min):
    """对比基线与观察期聚类,返回 (problems, surged, lowfreq)。
    problems:基线无 + (error级 或 warn≥5次) → 阻断
    surged  :基线有但观察速率≥3倍且绝对量≥5 → 阻断
    lowfreq :基线无 + warn级少量(<5) → 底噪提示,不阻断
    (warn 阈值 2→5:2026-07-16 gold 实测 \"Thread maybe too busy\" 之类 tick 底噪
     偶发 2 次即误报 CHECK_REQUIRED;不加噪声白名单以保留 tick 恶化的激增检测)"""
    problems, surged, lowfreq = [], [], []
    for sig, c in obs.items():
        b = base.get(sig)
        if b is None:
            if c["has_error"] or c["cnt"] >= 5:
                problems.append(
                    (c["cnt"], c["sample"], "error" if c["has_error"] else "warn")
                )
            else:
                lowfreq.append((c["cnt"], c["sample"]))
        else:
            obs_rate = c["cnt"] / obs_min
            base_rate = b["cnt"] / base_min
            if obs_rate >= base_rate * 3 and c["cnt"] >= 5:
                surged.append((c["cnt"], round(base_rate * obs_min, 1), c["sample"]))
    problems.sort(reverse=True)
    surged.sort(reverse=True)
    lowfreq.sort(reverse=True)
    return problems, surged, lowfreq


def _print_diagnosis(problems, surged, lowfreq):
    if problems:
        print(
            f"  [problem] 新出现 error/warn {len(problems)} 类(基线无,error级或多次):"
        )
        for cnt, sample, lv in problems[:15]:
            print(f"    x{cnt} [{lv}]  {sample[-160:]}")
    if surged:
        print(f"  [problem] 激增 {len(surged)} 类(观察速率≥基线3倍):")
        for cnt, base_expect, sample in surged[:15]:
            print(f"    期望~{base_expect}→实际{cnt}  {sample[-150:]}")
    if lowfreq:
        print(f"  [note] 偶发新增 warn(<5次,视为底噪){len(lowfreq)} 类:")
        for cnt, sample in lowfreq[:6]:
            print(f"    x{cnt}  {sample[-160:]}")


def cmd_watch_errors(args):
    now = int(time.time())
    if args.reload_epoch:
        obs_start = args.reload_epoch
        obs_end = min(args.reload_epoch + args.observe * 60, now)
    else:
        obs_start = now - args.observe * 60
        obs_end = now
    obs_len = max(obs_end - obs_start, 60)
    base_end = obs_start
    base_start = base_end - obs_len * args.baseline_mult
    base_min = obs_len * args.baseline_mult / 60.0
    obs_min = obs_len / 60.0

    sid_re = "|".join(_sids(args.server))
    base, base_n, _ = _collect_errors(args.env, sid_re, base_start, base_end)
    obs, obs_n, obs_trunc = _collect_errors(args.env, sid_re, obs_start, obs_end)

    fmt = lambda e: datetime.datetime.fromtimestamp(e, datetime.timezone.utc).strftime("%H:%M:%S")
    print(f"=== watch-errors server {args.server} ({args.env}) ===")
    print(
        f"基线 [{fmt(base_start)}~{fmt(base_end)}] {base_min:.0f}min {base_n}条{len(base)}类 | "
        f"观察 [{fmt(obs_start)}~{fmt(obs_end)}] {obs_min:.0f}min {obs_n}条{len(obs)}类"
        + ("(已截断)" if obs_trunc else "")
    )

    problems, surged, lowfreq = _diagnose(base, obs, obs_min, base_min)
    _print_diagnosis(problems, surged, lowfreq)
    if not problems and not surged:
        print(
            f"result: PASS{'(仅底噪 warn)' if lowfreq else ''} —— 无 error 级新增/激增"
        )
    else:
        print("result: CHECK_REQUIRED —— 异常需人工确认;相关则回滚或发版,不可继续全服")
        sys.exit(2)


def cmd_observe_gate(args):
    """灰度观察哨兵:热更后在 checkpoints(默认 1/5/10 分钟)各查一次报错。
    任一检查点发现 error 级新增/激增 → 立即打印告警并 exit 2(停止后续热更);
    全部检查点通过 → exit 0(调用方据此自动全服,无需再问用户)。"""
    # 门禁要求 observe 的 server / reload_epoch 与 canary_reload 一致,缺省直接取它,省得照抄还抄错
    can = state_get(args.env, "canary_reload") or {}
    if not args.server:
        if not can.get("server"):
            die(f"缺 --server,且 state 里没有 {args.env} 本轮试水 reload 记录 —— "
                "补上 --server <试水服> --reload-epoch <试水 reload 输出的 epoch>")
        args.server = str(can["server"])
    if not args.reload_epoch and can.get("epoch") and str(can.get("server")) == str(args.server):
        args.reload_epoch = int(can["epoch"])
        print(f"[note] 试水服 {args.server} / 试水时刻 epoch={args.reload_epoch} 取自 state 的 canary_reload")
    reload_epoch = args.reload_epoch or int(time.time())
    sid_re = "|".join(_sids(args.server))  # 一新一老两个试水服合并成一个 serverid 正则
    checkpoints = sorted(int(x) for x in args.checkpoints.split(","))
    obs_total = checkpoints[-1]
    # 基线固定:热更前 obs_total*baseline_mult 分钟(三个检查点共用同一基线)
    base_end = reload_epoch
    base_start = base_end - obs_total * 60 * args.baseline_mult
    base_min = obs_total * args.baseline_mult
    base, base_n, _ = _collect_errors(args.env, sid_re, base_start, base_end)
    fmt = lambda e: datetime.datetime.fromtimestamp(e, datetime.timezone.utc).strftime("%H:%M:%S")
    print(
        f"=== observe-gate server {args.server} ({args.env}) 检查点={checkpoints}min ==="
    )
    print(
        f"基线 [{fmt(base_start)}~{fmt(base_end)}] {base_min}min {base_n}条{len(base)}类,"
        f"热更时刻 {fmt(reload_epoch)}",
        flush=True,
    )

    for cp in checkpoints:
        target = reload_epoch + cp * 60
        wait = target - int(time.time())
        if wait > 0:
            print(f"[{cp}min] 等待 {wait}s 到检查点...", flush=True)
            time.sleep(wait)
        obs_end = int(time.time())
        obs_min = max((obs_end - reload_epoch) / 60.0, 1.0)
        obs, obs_n, obs_trunc = _collect_errors(
            args.env, sid_re, reload_epoch, obs_end
        )
        problems, surged, lowfreq = _diagnose(base, obs, obs_min, base_min)
        if obs_trunc:
            problems.append(
                (obs_n, "观察窗拆到 30s 仍触顶 1000 条,报错量无法完整统计,按异常处理、人工看该服日志", "truncated")
            )
        # 玩家 meta 初始化异常一律阻断,不看基线:被 catch 后只写一行 error,存档已残缺(2026-11-17)
        init_errs, _ = _collect_init_errors(args.env, sid_re, reload_epoch, obs_end)
        for ln in _fmt_init_errors(init_errs):
            problems.append((0, f"{INIT_ERR_KEY}(不看基线,一律阻断){ln}", "error"))
        print(
            f"\n[{cp}min 检查] 观察 {obs_min:.0f}min {obs_n}条{len(obs)}类"
            + ("(已截断)" if obs_trunc else ""),
            flush=True,
        )
        _print_diagnosis(problems, surged, lowfreq)
        if problems or surged:
            # 原因落 state:2026-10-16 上一轮只记了 ABORT@5min,要再翻 Loki 才知道是 reload[1] FAILED 挂账
            hits = [{"n": n, "sample": s[-200:], "lv": lv, "cat": _err_category(s)} for n, s, lv in problems[:10]]
            hits += [{"n": n, "sample": s[-200:], "lv": "surge", "cat": _err_category(s)} for n, _, s in surged[:5]]
            infra_n = sum(1 for x in hits if x["cat"] == "infra")
            state_put(
                args.env,
                "observe",
                {
                    "ts": int(time.time()),
                    "server": args.server,
                    "reload_epoch": reload_epoch,
                    "result": f"ABORT@{cp}min",
                    "max_checkpoint": cp,
                    "hits": hits,
                    "infra_n": infra_n,
                    "business_n": len(hits) - infra_n,
                },
            )
            if infra_n:
                print(
                    f"  其中基础设施型(挂账 / 泄漏 / reload 被拒){infra_n} 类:仍按铁律停,见 troubleshooting #4/#8;"
                    f"业务类 {len(hits) - infra_n} 类"
                )
            print(
                f"\nresult: ABORT @ {cp}min —— 观察期出现异常,已停止,不得全服。"
                f"立即通知用户人工确认;与本次热更相关则回滚(重发上一版镜像+reload)或走发版。",
                flush=True,
            )
            BG.remind(args.env)
            sys.exit(2)
        print(f"[{cp}min] PASS", flush=True)

    # 新号覆盖:观察期内试水服要真有新号建出来,上面的初始化异常检查才有意义
    obs_end = int(time.time())
    try:
        reg = query_register_between(args.env, reload_epoch, obs_end)
    except RuntimeError as e:
        newplayer = {"status": "QUERY_FAIL", "reg": None, "err": str(e)[:200]}
    else:
        n = sum(v for s, v in reg.items() if re.fullmatch(sid_re, s))
        newplayer = {"status": "OK" if n >= NEWPLAYER_MIN_REG else "NONE", "reg": n}
    print(
        f"新号覆盖:观察期试水服新号注册 {newplayer['reg']} 个(需≥{NEWPLAYER_MIN_REG})→ {newplayer['status']}",
        flush=True,
    )
    state_put(
        args.env,
        "observe",
        {
            "ts": int(time.time()),
            "server": args.server,
            "reload_epoch": reload_epoch,
            "result": "PASS",
            "max_checkpoint": checkpoints[-1],
            "newplayer": newplayer,
        },
    )
    if newplayer["status"] != "OK":
        print(
            "[warn] 报错层面 PASS,但观察期没有足够新号,建号路径未经检验 —— gold 标准流程全服门禁会拦;"
            "延长观察(重跑 observe-gate 同一 --reload-epoch、加大检查点)或告知用户后 --force",
            flush=True,
        )
    print(
        f"\nresult: PASS —— {checkpoints}min 全部检查点无 error 级异常,"
        + ("观察期通过,可全服" if newplayer["status"] == "OK" else "但新号建号路径未覆盖(见上方 warn)"),
        flush=True,
    )
    rel = state_get(args.env, "release") or {}
    if rel and rel.get("servers") != "all":  # 定向热更没有全服这一步,observe PASS 即收尾
        BG.auto_release(args.env)


# ---------------- build-info ----------------


# ---------------- check-env(环境自检) ----------------

# 需要哪些 env 才能跑对应 igame 环境;kadmin key 内置默认,不算必需
IGAME_ENV_REQUIRED = {
    "dev": ["X3_IGAME_TOKEN_DEV", "X3_IGAME_CLIENTID_DEV"],
    "beta": ["X3_IGAME_TOKEN_BETA", "X3_IGAME_CLIENTID_BETA"],
    "gold": ["X3_IGAME_TOKEN_GOLD", "X3_IGAME_CLIENTID_GOLD"],
}


def _find_wss_curl():
    """找一个支持 wss 的 curl,没有则返回 None。

    curl 的 WebSocket 是**编译期特性**(--enable-websockets),与版本号无因果关系 ——
    本机 Git for Windows curl 8.7.1 与 System32 curl 8.4.0 的 Protocols 行里都没有
    ws/wss(2026-09-04 实测)。故按 Protocols 探测,不看版本号。
    winget 官方包 cURL.cURL(8.11 起默认开启 WebSocket)带 ws/wss(2026-09-24 实测 8.22.0),
    装法:winget install --id cURL.cURL --exact --scope user;它只把 bin 目录加进用户 PATH。

    裸 "curl" 不可靠:Windows 上 CreateProcess 先查 System32 再查 PATH,永远解析到 8.4.0;
    shutil.which 在 Git Bash 下又先命中 /mingw64/bin。故逐目录遍历 PATH 探测。
    再补查注册表里的 PATH:winget 装完之前已启动的终端继承的是旧 PATH,看不到新目录。

    候选顺序:X3_WSS_CURL(.env 可配,手动指定)→ 固定路径 → 进程 PATH → 注册表 PATH。

    `task-log`(Step 3 路径 A 依赖)与 `check-env` 共用本函数,判据只此一处 ——
    否则两边各写一份,改了一处忘了另一处,自检会说"环境 OK"而实际跑不通。
    """
    for cand in _wss_curl_candidates():
        try:
            out = subprocess.run(
                [cand, "--version"], capture_output=True, timeout=5
            ).stdout.decode(errors="replace")
            if re.search(r"^Protocols:.*\bwss?\b", out, re.M):
                return cand
        except Exception:
            continue
    return None


def _wss_curl_candidates():
    exe_name = "curl.exe" if sys.platform == "win32" else "curl"
    fixed = [
        os.environ.get("X3_WSS_CURL", "").strip(),
        r"C:\Program Files\Git\mingw64\bin\curl.exe",
        os.path.join(
            os.environ.get("SystemRoot", r"C:\Windows"), "System32", "curl.exe"
        ),
    ]
    dirs = os.environ.get("PATH", "").split(os.pathsep)
    if sys.platform == "win32":
        import winreg

        for root, sub in (
            (winreg.HKEY_CURRENT_USER, "Environment"),
            (
                winreg.HKEY_LOCAL_MACHINE,
                r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
            ),
        ):
            try:
                with winreg.OpenKey(root, sub) as k:
                    dirs += winreg.QueryValueEx(k, "Path")[0].split(os.pathsep)
            except OSError:
                pass
    from_path = [
        os.path.join(os.path.expandvars(d.strip().strip('"')), exe_name)
        for d in dirs
        if d.strip()
    ]
    seen = set()
    for i, exe in enumerate(fixed + from_path):
        key = os.path.normcase(os.path.normpath(exe)) if exe else ""
        if not exe or key in seen:
            continue
        seen.add(key)
        # 固定路径不判存在:不存在时 --version 抛错被上层跳过;PATH 目录多,先过滤省探测
        if i < len(fixed) or os.path.isfile(exe):
            yield exe


def _shell_check(cmd, ok_substr=None):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=8)
    except Exception as e:
        return False, str(e)[:60]
    out = (r.stdout + r.stderr).strip()
    if r.returncode != 0:
        return False, out[:80] or f"exit {r.returncode}"
    if ok_substr and ok_substr not in out:
        return False, f"unexpected: {out[:80]}"
    return True, out.splitlines()[0][:80] if out else "OK"


def _oops_probe():
    """oops 实际连通探测,与 _oops_call 同一个 curl 同一组 TLS 参数;可达返回 None,否则返回原因。
    只看 cookie 在不在会误报 PASS:2026-10-08 本机 exit 35 时 check-env 仍 PASS,到 Step 2 oops-recap 才炸。"""
    try:
        r = subprocess.run(
            ["curl", "-sS", "-o", os.devnull, "-w", "%{http_code}", "--max-time", "10",
             *CURL_TLS_OPTS, OOPS_HOST + "/"],
            capture_output=True, timeout=20, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as e:
        return str(e)[:120]
    code = r.stdout.decode(errors="replace").strip()
    if r.returncode == 0 and code not in ("", "000"):
        return None
    err = r.stderr.decode(errors="replace").strip().splitlines()
    return f"curl exit {r.returncode}: {(err[-1] if err else code)[:160]}"


def _exp_note(exp):
    return f"(exp {_utc(exp)} UTC)" if exp else ""


def cmd_check_env(args):
    """列出跑当前 skill 需要的 env 变量与工具,缺什么、怎么补都说清。"""
    env_target = args.env or "gold"
    missing_keys, present_keys = [], []
    warnings, info = [], []
    degraded = []  # [(key, message), ...] 缺席项;展示时直接取,不反查子串

    if not ENV_FILE:
        warnings.append(
            "未找到仓库根 .env(agent_skill_x3/.env);先跑 `python init.py` 生成模板"
        )
    else:
        info.append(f".env 位置: {ENV_FILE}")
        if not ENV_FILE.exists():
            warnings.append(".env 文件不存在;跑 `python init.py` 生成")

    # 1) igame 凭据(必需,按目标 env)
    for k in IGAME_ENV_REQUIRED[env_target]:
        v = os.environ.get(k, "").strip()
        exp = _jwt_exp(v)
        if v and exp and exp < time.time():
            warnings.append(f"{k} 已过期(exp {_utc(exp)} UTC),GM 提交会被拒")
            missing_keys.append(k)
        elif v:
            present_keys.append(
                (k, (v[:6] + "***" + v[-4:] if len(v) > 12 else v[:2] + "***") + _exp_note(exp))
            )
        else:
            missing_keys.append(k)

    # 2) x3-project 仓库路径(改动范围 diff 用,非核心必需,缺失时只警告)
    x3p = os.environ.get("X3_PROJECT_PATH", "").strip()
    if x3p and (Path(x3p) / ".git").exists():
        present_keys.append(("X3_PROJECT_PATH", x3p))
    elif x3p:
        warnings.append(
            f"X3_PROJECT_PATH={x3p} 但该路径无 .git 目录 —— 改动范围 diff(Step 1)不可用"
        )
    else:
        warnings.append(
            "X3_PROJECT_PATH 未设 —— 改动范围 diff(Step 1)不可用,建议指向本地 x3-project clone"
        )

    # 3) kadmin key(可选覆盖,内置默认)
    for env_ in ("dev", "beta", "gold"):
        k = f"X3_KADMIN_KEY_{env_.upper()}"
        if os.environ.get(k, "").strip():
            info.append(f"{k} 已从 .env 覆盖内置默认")

    # 3.5) kadmin 前端登录态 token(task-log 用,可选;缺失只影响 release 核验/构建溯源)
    kweb = os.environ.get("X3_KADMIN_WEB_TOKEN", "").strip()
    kweb_ok, kweb_exp = _cred_state("X3_KADMIN_WEB_TOKEN")
    if kweb_ok:
        present_keys.append(("X3_KADMIN_WEB_TOKEN", kweb[:8] + "***" + kweb[-6:] + _exp_note(kweb_exp)))
        if kweb_exp and kweb_exp - time.time() < 86400:
            warnings.append(
                f"X3_KADMIN_WEB_TOKEN 将于 {_utc(kweb_exp)} UTC 过期,热更中途可能失效,"
                "建议先跑 refresh-kadmin-token 续期"
            )
    else:
        msg = (
            ("X3_KADMIN_WEB_TOKEN 已过期(exp " + _utc(kweb_exp) + " UTC)" if kweb else "X3_KADMIN_WEB_TOKEN 未设")
            + " —— task-log(kadmin 任务日志)不可用。"
            "补:python hotfix_cli.py refresh-kadmin-token(自动拉起浏览器取 token 写 .env);"
            "或手工 登录 https://kadmin.tap4fun.com → F12 → localStorage.getItem('token')"
        )
        warnings.append(msg)
        degraded.append(("X3_KADMIN_WEB_TOKEN", msg))

    # 3.6) oops session cookie(oops-recent/oops-cmd/oops-recap,拿 release 实际执行详情;可选)
    oops = os.environ.get("X3_OOPS_COOKIE", "").strip()
    oops_err = _oops_probe() if oops else None
    if oops and not oops_err:
        present_keys.append(("X3_OOPS_COOKIE", oops[:20] + "***" + oops[-10:]))
    elif oops:
        msg = (
            f"X3_OOPS_COOKIE 已设,但本机连不上 {OOPS_HOST}({oops_err})"
            " —— oops-recent/oops-cmd/oops-recap 实际不可用。这是网络问题不是 cookie 问题,重取 cookie 无用:"
            "先按 troubleshooting #47 手工复核并重跑 check-env,确实连不通才问缺席"
            "(缺席 ack 会豁免本轮全服门禁的 recap_ok_ts,一次网络抖动不值得丢掉这道兜底)"
        )
        warnings.append(msg)
        degraded.append(("X3_OOPS_COOKIE", msg))
    else:
        msg = (
            "X3_OOPS_COOKIE 未设 —— oops-recent/oops-cmd/oops-recap 不可用(拿 release 实际"
            "参数+逐主机 PLAY RECAP,是「部分主机没释放」的直接兜底)。"
            "获取:登录 https://oops.tap4fun.com → F12 → Application → Cookies → "
            "复制 poker-uid 和 poker-uid.sig 拼成 'poker-uid=<值>; poker-uid.sig=<值>'"
        )
        warnings.append(msg)
        degraded.append(("X3_OOPS_COOKIE", msg))

    # 4) 系统工具
    tool_ok = True
    for name, cmd in [
        ("curl", ["curl", "--version"]),
        ("logcli", ["logcli", "--version"]),
        ("python", ["python", "--version"]),
        ("git", ["git", "--version"]),
    ]:
        ok, msg = _shell_check(cmd)
        if ok:
            info.append(f"{name}: {msg}")
        else:
            warnings.append(f"{name} 不可用: {msg}")
            if name in ("curl", "python", "git"):
                tool_ok = False

    # curl 的 wss 支持:单独查,因为 `curl --version` 的版本号不蕴含 wss(编译期特性)。
    # 不查的话自检会显示"curl 8.4.0 [OK]"而 task-log 实际跑不通 —— 等到 Step 3 才暴露,
    # 那时 Step 2 释放(有副作用,产物已上全部主机)早就做完了。
    wss_curl = _find_wss_curl()
    manual_curl = os.environ.get("X3_WSS_CURL", "").strip()
    if manual_curl and wss_curl != manual_curl:
        why = "不带 wss" if os.path.isfile(manual_curl) else "文件不存在"
        warnings.append(
            f"X3_WSS_CURL={manual_curl} {why},已忽略(实际选用:{wss_curl or '无'})"
        )
    if wss_curl:
        info.append(f"curl wss: 支持({wss_curl})")
    else:
        msg = (
            "本机未找到支持 wss 的 curl(编译期特性,与版本号无关;Git for Windows 与 System32 的都不带)"
            " —— `task-log` 跑不通,Step 3 **路径 A**(构建日志取 md5)需改走 "
            "references/task-log-browser.md;不影响其余步骤,路径 B/C 照常可用。"
            "修复:winget install --id cURL.cURL --exact --scope user(或 .env 设 X3_WSS_CURL=<curl.exe 路径>)"
        )
        warnings.append(msg)
        degraded.append(("wss", msg))

    print(f"=== check-env (目标 env={env_target}) ===")
    print(f"仓库根: {REPO_ROOT}")
    for k, v in present_keys:
        print(f"  [OK] {k} = {v}")
    for w in warnings:
        print(f"  [warn] {w}")
    for i in info:
        print(f"  [info] {i}")
    if missing_keys:
        print(f"\n[missing] 缺 {len(missing_keys)} 个必需 env:")
        for k in missing_keys:
            print(f"  - {k}")
        env_short = env_target.upper()
        print(f"\n获取方式(igame {env_target}):")
        print(f"  1. 浏览器登录 {IGAME_LOGIN_URL[env_target]}")
        print(
            f"  2. F12 Console 执行: localStorage.getItem('ark_token')  → X3_IGAME_TOKEN_{env_short}"
        )
        print(
            f"  3. F12 Network 任意请求 Header 里的 clientid 字段值    → X3_IGAME_CLIENTID_{env_short}"
        )
        print(
            f"  4. 写入 {ENV_FILE}(注意:X3_IGAME_TOKEN_{env_short}=<值>,一行一个,不加引号)"
        )
        print("  5. 重新运行 check-env 复验")
        sys.exit(2)
    if not tool_ok:
        print("\n[fail] 核心工具缺失,skill 无法运行")
        sys.exit(2)
    if degraded:
        keys = [k for k, _ in degraded]
        fixable = [k for k in keys if k in ("X3_KADMIN_WEB_TOKEN", "X3_OOPS_COOKIE")]
        print("\n[degraded] igame 主凭据齐备,但以下能力缺席(exit 0,可继续,但须按分项处理):")
        if fixable:
            print("  【可补，需 Step 0 AskUserQuestion 问补还是缺席】:")
            for k, m in degraded:
                if k in ("X3_KADMIN_WEB_TOKEN", "X3_OOPS_COOKIE"):
                    print(f"  - {m}")
        if "wss" in keys:
            print("  【仅告知，无需问补(装 wss curl 后重跑 check-env 即消失)】:")
            for k, m in degraded:
                if k == "wss":
                    print(f"  - {m}")
            print("  wss 缺席只走 Step 3 路径 B/C + task-log-browser，不影响其余步骤。")
        print("  缺席代偿: oops-recap 缺席→跨主机一致性只剩 gold 强制 md5 + verify-all 覆盖率; task-log 缺席→Step 3 路径 A 不可用,走 B/C。")
        print("  用户选缺席继续才可往下,且以 --degraded-ack <缺席key,逗号分隔> 记进 plan(例 --degraded-ack X3_OOPS_COOKIE,wss;大小写不限,X3_ 前缀可省)，并在最终汇报复述。")
        print(f"\nresult: DEGRADED(缺席{len(degraded)}项:{','.join(keys)}，需 Step 0 经用户确认缺席继续)")
        print("  注意:判读须锚定行首 ^result: ,禁止裸 grep 关键字(会把降级误判为干净通过)。")
    else:
        print("\nresult: PASS —— 环境齐备,可以开跑")


# ---------------- oops(release 实际执行平台;拿 workflow/playbook 逐主机结果) ----------------


def _oops_call(route, body):
    """调 oops gate:POST /api/gate?project=x3&route=<route>,body=JSON。
    需 X3_OOPS_COOKIE(F12 拿 poker-uid+poker-uid.sig 两个 cookie 值,格式:'poker-uid=...; poker-uid.sig=...')。"""
    cookie = os.environ.get("X3_OOPS_COOKIE", "").strip()
    if not cookie:
        die(
            "缺 X3_OOPS_COOKIE。获取:登录 https://oops.tap4fun.com → F12 → Application → Cookies → "
            "复制 poker-uid 和 poker-uid.sig 两个 cookie 拼成 'poker-uid=<值>; poker-uid.sig=<值>' 写入 .env。"
            "cookie 有效期未知(Keycloak SSO),过期后重取。"
        )
    url = f"{OOPS_HOST}/api/gate?project=x3&route={route}"
    headers = {
        "Cookie": cookie,
        "content-type": "application/json; charset=utf-8",
        "origin": OOPS_HOST,
        "referer": f"{OOPS_HOST}/x3/desktop",
    }
    r = curl_json(url, body=body, headers=headers, timeout=30)
    return r


def _strip_ansi(s):
    return re.sub(r"\x1b\[[0-9;]*m", "", s).rstrip()


def _extract_hot_update_cmd(cmd_str):
    """从 context.cmd(如 x3/hot-update env_prod -e '{"ids":[...],"image_tag":"...","per_nodeid_dir":false}' -f 15)
    抽出 ids/image_tag/per_nodeid_dir/env 结构化。解析失败返回 None。"""
    if not cmd_str or "hot-update" not in cmd_str:
        return None
    out = {"raw": cmd_str}
    m = re.search(r"hot-update\s+(\w+)", cmd_str)
    if m:
        out["env"] = m.group(1)  # env_prod / env_beta 等
    m = re.search(r"-e\s+'(\{[^']+\})'", cmd_str)
    if m:
        try:
            d = json.loads(m.group(1))
            out.update(
                {
                    "ids": d.get("ids"),
                    "image_tag": d.get("image_tag"),
                    "per_nodeid_dir": d.get("per_nodeid_dir"),
                }
            )
        except ValueError:
            pass
    return out


def cmd_oops_recent(args):
    """列 x3 项目近期的 hot-update workflows(按 context.cmd 含 hot-update 过滤)。"""
    if getattr(args, "env", None):
        print(f"[note] oops-recent 按 x3 项目扫、不分环境,--env {args.env} 已忽略(看输出每行的 env= 列)")
    print(f"扫描 x3 项目最近 {args.scan} 个 workflow...")
    res = _oops_call(
        "ali.composer.workflows.list",
        {"context": {"__project__": "x3"}, "page_size": args.scan, "page": 1},
    )
    docs = res.get("docs", [])
    print(f"总 x3 workflows: {res.get('total')},本次扫 {len(docs)} 个")
    hot_updates = []
    for i, doc in enumerate(docs):
        wf_id = (
            doc.get("_id", {}).get("$oid")
            if isinstance(doc.get("_id"), dict)
            else doc.get("_id")
        )
        if not wf_id:
            continue
        detail = _oops_call("ali.composer.workflows.get", {"_id": wf_id})
        ctx = detail.get("context", {})
        cmd = ctx.get("cmd", "")
        if "hot-update" in cmd:
            parsed = _extract_hot_update_cmd(cmd)
            hot_updates.append(
                {
                    "wf_id": wf_id,
                    "playbook_id": ctx.get("playbook_id"),
                    "creator": ctx.get("creator"),
                    "state": (detail.get("current") or {}).get("state"),
                    "ts": (detail.get("logs") or [{}])[0].get("date", {}).get("$date")
                    if detail.get("logs")
                    else None,
                    "ids_n": len(parsed.get("ids") or []) if parsed else None,
                    "image_tag": parsed.get("image_tag") if parsed else None,
                    "per_nodeid_dir": parsed.get("per_nodeid_dir") if parsed else None,
                    "env": parsed.get("env") if parsed else None,
                }
            )
            if len(hot_updates) >= args.limit:
                break
    print(f"\n=== hot-update workflows ({len(hot_updates)}) ===")
    for h in hot_updates:
        ts = h.get("ts")
        t = (
            datetime.datetime.fromtimestamp(ts / 1000, datetime.timezone.utc).strftime("%m-%d %H:%M")
            if ts
            else "?"
        )
        print(
            f"  wf_id={h['wf_id']} state={h['state']:8} creator={h['creator']:20} at={t} "
            f"env={h.get('env')} image={h.get('image_tag')} ids={h['ids_n']}服 "
            f"per_srv_dir={h['per_nodeid_dir']}"
        )
    if not hot_updates:
        print("  (未在扫描范围内找到 hot-update 记录;加大 --scan)")


def cmd_oops_cmd(args):
    """按 workflow _id 展示 hot-update 执行 cmd 参数(ids/image_tag/per_nodeid_dir)+ 状态机日志。
    用途:Step 2 释放后核对"我下发的参数是否真的到了 playbook 层"。"""
    detail = _oops_call("ali.composer.workflows.get", {"_id": args.wf_id})
    ctx = detail.get("context", {})
    logs = detail.get("logs") or []
    parsed = _extract_hot_update_cmd(ctx.get("cmd", ""))
    if not parsed:
        die("该 workflow 不含 hot-update 命令,或 cmd 解析失败")
    print(
        f"=== workflow {args.wf_id} ({(detail.get('current') or {}).get('state')}) ==="
    )
    print(f"creator: {ctx.get('creator')}  playbook_id: {ctx.get('playbook_id')}")
    print(f"env: {parsed.get('env')}  image_tag: {parsed.get('image_tag')}")
    print(
        f"per_nodeid_dir: {parsed.get('per_nodeid_dir')} (false=按主机共享目录, true=按serverID目录)"
    )
    ids = parsed.get("ids") or []
    print(f"ids: {len(ids)}服")
    if args.show_ids:
        # 按 100 一行
        ids_sorted = sorted(ids)
        for i in range(0, len(ids_sorted), 20):
            print(f"    {','.join(str(x) for x in ids_sorted[i : i + 20])}")
    print("\n状态机日志:")
    for lg in logs:
        ts = lg.get("date", {}).get("$date", 0)
        t = (
            datetime.datetime.fromtimestamp(ts / 1000, datetime.timezone.utc).strftime("%m-%d %H:%M:%S")
            if ts
            else "?"
        )
        print(
            f"  {t}  {lg.get('from', '?'):16} -> {lg.get('to', '?'):16}  "
            f"by {lg.get('operator', '?')}  ({lg.get('comment', '')[:60]})"
        )


OOPS_RECAP_SCAN = 20


def _oops_playbook_ts(playbook_id, scan=OOPS_RECAP_SCAN):
    """按 playbook_id 在最近 scan 个 x3 workflow 里找回所属 workflow 的创建时刻(epoch 秒);找不到返回 None。"""
    res = _oops_call(
        "ali.composer.workflows.list",
        {"context": {"__project__": "x3"}, "page_size": scan, "page": 1},
    )
    for doc in res.get("docs", []):
        wf_id = doc.get("_id", {}).get("$oid") if isinstance(doc.get("_id"), dict) else doc.get("_id")
        if not wf_id:
            continue
        detail = _oops_call("ali.composer.workflows.get", {"_id": wf_id})
        if (detail.get("context") or {}).get("playbook_id") != playbook_id:
            continue
        logs = detail.get("logs") or []
        ms = (logs[0].get("date") or {}).get("$date") if logs else None
        return int(ms / 1000) if ms else None
    return None


def cmd_oops_recap(args):
    """按 playbook_id 拉 wk.output,提取逐主机 PLAY RECAP + 关键 TASK 汇总。
    用途:Step 2 释放后**逐主机核对是否到位**(failed/unreachable>0 直接暴露没释放的主机)。"""
    # 2026-09-24:kadmin release 返回 success 时 oops workflow 仍在 processing、解压任务还在跑,
    # PLAY RECAP 为空 —— 旧逻辑照样判 "[OK] 全部 0 主机"。未见 PLAY RECAP 即视为未跑完,轮询等待。
    deadline = time.time() + max(0, args.wait)
    while True:
        res = _oops_call(
            "aws.playbook_agent_service.wk.output",
            {"playbook_id": args.playbook_id, "start": 1},
        )
        total = res.get("total", 0)
        lines_str = res.get("lines", "") or ""
        if "PLAY RECAP" in lines_str or time.time() >= deadline:
            break
        print(f"  未见 PLAY RECAP(已输出 {total} 行,playbook 仍在执行),15s 后重查...", flush=True)
        time.sleep(15)
    if "PLAY RECAP" not in lines_str:
        print(
            f"[PENDING] playbook {args.playbook_id} 在 {args.wait}s 内未出现 PLAY RECAP"
            "(仍在执行 / 输出不完整 / 权限不足)—— **不能判释放到位**,稍后重跑 oops-recap"
        )
        sys.exit(3)
    lines = [_strip_ansi(l) for l in lines_str.split("\n")]
    print(f"=== playbook {args.playbook_id} 输出 {total} 行 ===")

    # 抽 TASK 名(逐 TASK 有多少 host 是 changed/ok/skipping/failed)
    task_stats = []
    cur_task, cur = (
        None,
        {"changed": [], "ok": [], "skipping": [], "failed": [], "unreachable": []},
    )
    for l in lines:
        m = re.match(r"TASK \[(.+?)\]", l)
        if m:
            if cur_task:
                task_stats.append((cur_task, cur))
            cur_task, cur = (
                m.group(1),
                {
                    "changed": [],
                    "ok": [],
                    "skipping": [],
                    "failed": [],
                    "unreachable": [],
                },
            )
            continue
        m = re.match(
            r"(changed|ok|skipping|failed|unreachable|fatal):\s*\[([^\]]+?)\]", l
        )
        if m and cur_task:
            status = "failed" if m.group(1) == "fatal" else m.group(1)
            host = m.group(2).split()[0]
            cur[status].append(host)
    if cur_task:
        task_stats.append((cur_task, cur))

    # 逐主机 PLAY RECAP
    recap = {}
    in_recap = False
    for l in lines:
        if "PLAY RECAP" in l:
            in_recap = True
            continue
        if in_recap and l.strip():
            m = re.match(
                r"(\S+)\s*:\s*ok=(\d+)\s+changed=(\d+)\s+unreachable=(\d+)\s+failed=(\d+)",
                l,
            )
            if m:
                recap[m.group(1)] = {
                    "ok": int(m.group(2)),
                    "changed": int(m.group(3)),
                    "unreachable": int(m.group(4)),
                    "failed": int(m.group(5)),
                }

    rel_typ = getattr(args, "type", None) or "PlayService"
    rel = _rel_get(args.env, rel_typ) or {}
    # host_n = 本次释放涉及的主机数(定向释放 < host_m 全部主机数)
    expect = args.expect_hosts or rel.get("host_n")
    print(f"\n主机数: {len(recap)}" + (f"(预期 {expect})" if expect else ""))
    bad = {h: r for h, r in recap.items() if r["failed"] > 0 or r["unreachable"] > 0}
    problems = []
    if bad:
        problems.append(f"有 {len(bad)}/{len(recap)} 主机未到位(failed 或 unreachable > 0)")
    if not recap:
        problems.append("PLAY RECAP 下未解析出任何主机行")
    elif expect and len(recap) < expect:
        # RECAP 另含取 docker 凭据的固定机器等控制节点(2026-09-24 实测 36 台 vs 目标 34),只有少于才可疑;
        # 目标主机数以解压 TASK 的 changed 为准
        problems.append(f"PLAY RECAP 主机数 {len(recap)} < 预期 {expect}(有主机没进 playbook)")
    unzip = [(n, s) for n, s in task_stats if "解压" in n]
    if not unzip:
        problems.append("未找到「从镜像解压」TASK,无法确认产物已写入 reload 目录")
    elif expect:
        for n, s in unzip:
            if len(set(s["changed"])) != expect:
                problems.append(f"TASK「{n}」changed={len(set(s['changed']))} ≠ 预期主机数 {expect}")
    # recap_ok_ts 是全服门禁依据,必须证明这个 playbook 属于本次 release:
    # 拿上一轮的旧 playbook 跑也会全绿,不校验就等于门禁可被旧结果蒙混。
    pb_ts = None
    if rel and not problems:
        pb_ts = _oops_playbook_ts(args.playbook_id)
        if pb_ts is None:
            problems.append(
                f"最近 {OOPS_RECAP_SCAN} 个 oops workflow 里找不到 playbook {args.playbook_id},"
                "无法确认它属于本次 release —— 用 oops-recent 取本次的 playbook_id"
            )
        elif pb_ts < int(rel.get("ts") or 0) - 60:
            problems.append(
                f"playbook 创建于 {_utc(pb_ts)} UTC,早于本次 release({_utc(rel.get('ts'))} UTC)"
                " —— 这是上一轮的释放结果,不能作为本次核验"
            )
    for p in problems:
        print(f"\n[problem] {p}")
    for h, r in sorted(bad.items()):
        print(f"  {h}: {r}")
    if not problems:
        print(f"\n[OK] 全部 {len(recap)} 主机 failed=0 unreachable=0,解压 TASK changed 齐 —— 释放到位")
        if rel:
            rel["recap_ok_ts"] = int(time.time())
            rel["recap_playbook_id"] = args.playbook_id
            rel["recap_playbook_ts"] = pb_ts
            _rel_put(args.env, rel_typ, rel)

    # TASK 汇总
    print(f"\n关键 TASK({len(task_stats)}):")
    for name, s in task_stats:
        parts = []
        for k in ("changed", "ok", "skipping", "failed", "unreachable"):
            if s[k]:
                parts.append(f"{k}={len(s[k])}")
        flag = " ⚠ FAILED" if s["failed"] or s["unreachable"] else ""
        print(f"  {name}: {' '.join(parts)}{flag}")

    if args.raw:
        print("\n=== raw stdout(strip ANSI)===")
        for l in lines:
            print(l)
    if problems:
        sys.exit(2)


# ---------------- build-info ----------------


BUILD_TERMINAL = ("success", "failure", "failed", "stopped", "error")


def _utc(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%m-%d %H:%M:%S") if ts else "-"


def _bj(ts):
    """北京时间,与 Loki 页面 / 日志行的时间口径一致(kadmin 构建时间是 UTC,state 是 epoch)。"""
    tz = datetime.timezone(datetime.timedelta(hours=8))
    return datetime.datetime.fromtimestamp(ts, tz).strftime("%m-%d %H:%M:%S") if ts else "-"


RELOAD_NOTES_MAX = 50


def _add_reload_note(st, env, svc, server, md5, reason, at=None):
    """登记一次非全服 reload(试水 / 人工试服),c-prev 据此解释 Loki 里 plan 历史对不上的 md5。
    按 env 各留最近 RELOAD_NOTES_MAX 条:gold 的登记要活到下次部署,不能被 dev 频繁试水挤掉。"""
    notes = st.setdefault("_reload_notes", [])
    notes.append({"env": env, "service_type": svc, "server": str(server), "md5": md5.lower(),
                  "at": at, "reason": reason, "noted_ts": int(time.time())})
    mine = [n for n in notes if n.get("env") == env][-RELOAD_NOTES_MAX:]
    st["_reload_notes"] = [n for n in notes if n.get("env") != env] + mine


def cmd_note_reload(args):
    md5 = (args.md5 or "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{32}", md5):
        die(f"--md5 必须是 32 位 hex,收到 {args.md5!r}")
    reason = (args.reason or "").strip()
    if not reason:
        die('--reason 必填:说明这次 reload 是谁、为什么做的(如 "人工试服验证 ab6ca7a 修复")')
    st = load_state()
    for sid in [s.strip() for s in args.server.split(",") if s.strip()]:
        _add_reload_note(st, args.env, args.type, sid, md5, reason, args.at)
    save_state(st)
    print(f"[OK] 已登记 {args.env} {args.type} 服 {args.server} 的 reload scriptMd5={md5}:{reason}")
    print("  c-prev 将据此解释这次 reload:最后一次全服之前的视为已解释,之后的按偏离服提示(勿作试水服)")


def _build_history(limit=100):
    """服务器镜像构建记录(新→旧)。finished 取 task.updatedAt,仅终态有意义。
    tag=master 每次 success 构建覆盖,所以"某时刻 master 指向谁" = 该时刻前最后完成的 success。"""
    res = ka_post(WF_SUBMIT_ENV, "/api/workflow-key/query", {"page": 1, "limit": 100})
    wf_id = None
    for w in (res.get("info") or {}).get("list", []):
        if w.get("name") == BUILD_WORKFLOW_RELEASE:
            wf_id = w["id"]
            break
    if wf_id is None:
        die(f"未找到工作流 {BUILD_WORKFLOW_RELEASE}")
    res = ka_post(
        WF_SUBMIT_ENV,
        "/api/workflow-key/history",
        {"page": 1, "limit": limit, "workflowId": wf_id},
    )
    out = []
    for h in (res.get("info") or {}).get("list", []):
        task = (h.get("tasks") or [{}])[0]
        st = h.get("status")
        out.append(
            {
                "hid": h.get("workflowExecuteHistoryId"),
                "status": st,
                "target": h.get("sign"),
                "commit": (h.get("commitId") or "")[:12],
                "created": task.get("createdAt") or 0,
                "finished": (task.get("updatedAt") or 0) if st in BUILD_TERMINAL else None,
            }
        )
    return out


def _master_success(builds):
    return sorted(
        [b for b in builds if b["status"] == "success" and b["target"] == "master" and b.get("finished")],
        key=lambda b: b["finished"],
    )


def _same_commit(a, b):
    a, b = (a or "").lower(), (b or "").lower()
    n = min(len(a), len(b))
    return n >= 7 and a[:n] == b[:n]


def cmd_build_info(args):
    for b in _build_history(args.limit):
        print(
            f"historyId={b['hid']} status={b['status']} srcTarget={b['target']} "
            f"commit={b['commit']} at={_utc(b['created'])} finished={_utc(b['finished'])}(UTC)"
        )


# ---------------- c-prev(线上当前生效版本推导) ----------------


def _parse_iso(s):
    if not s:
        return None
    try:
        return int(datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())
    except ValueError:
        return None


def _deploy_groups(apps, builds):
    """按"应用部署时刻前最后完成的 success master 构建"分组。返回 [(build|None, [sid], min_ts, max_ts)],大组在前。"""
    succ = _master_success(builds)
    groups = {}
    for a in apps:
        ts = a.get("deploy_ts")
        b = None
        if ts:
            cand = [x for x in succ if x["finished"] <= ts]
            b = cand[-1] if cand else None
        key = b["hid"] if b else None
        g = groups.setdefault(key, [b, [], ts or 0, ts or 0])
        g[1].append(a["server_id"])
        if ts:
            g[2] = min(g[2] or ts, ts)
            g[3] = max(g[3], ts)
    return sorted((tuple(g) for g in groups.values()), key=lambda g: -len(g[1]))


def _reload_md5s_since(env, svc, start, end):
    """[start,end] 内真实 reload(reloadTest=False)的 scriptMd5 → {(serverid, epoch秒)}。分段 ≤6h(服务端 limit 钳 1000)。"""
    lk_env = LOKI[env]["env_label"]
    q = (
        f'{{env="{lk_env}", type="app/v1", module="{svc}"}} |= "** Reload Start" '
        f'|= "reloadTest=False"'
    )
    out, truncated = {}, False
    s = start
    while s < end:
        e = min(end, s + 21600)
        rows = loki_query(env, q, s, e, limit=1000)
        truncated |= len(rows) >= 1000
        for ts, stream, line in rows:
            m = re.search(r"scriptMd5=([0-9a-fA-F]{32})", line)
            if m:
                out.setdefault(m.group(1).lower(), set()).add(
                    ((stream or {}).get("serverid") or "?", int(ts) // 10**9)
                )
        s = e
    return out, truncated


C_PREV_LOKI_MAX_DAYS = 14
C_PREV_LIMIT_MAX = 400  # 主组部署早于回看窗口时自动翻倍 --limit 的上限
C_PREV_REVERSE_MAX = 5  # C 源反查最多拉几个构建日志(每个约 72s)
C_PREV_TASK_LOG_TIMEOUT = 300  # 构建日志推完实测约 72s,反查不能因被掐断误判,留足余量
C_PREV_GM_PAGE = 200  # GM 一页含全部 GM 操作(gold 约 14 条/天),200 条约盖住 C_PREV_LOKI_MAX_DAYS


def _attribute_reloads(hist, reloads, noted):
    """部署后 reload 归因 → (unexplained {md5: {sid}}, deviated {md5: {sid: reason}})。
    按时间窗归因,不按 md5:纯配置轮次 md5 不变(C 源盲区),一轮只做了试水就中止,
    md5 与历史某轮相同也会被误当成"已解释"。规则:最后一次全服收敛(allserver_ts+ALLSERVER_SETTLE_MAX)
    之后的 reload 一律未解释;之前的 reload 须 md5 能对上某轮历史,或该服之后又跑过最后一轮全服的 md5(已被覆盖)。
    note-reload / 单服 reload 登记过的 (服, md5):全服之前的视为已解释;全服之后的服跑着比主组新的内容,
    是偏离服而不是「C_prev 未知」—— 主组的 C_prev 仍成立。"""
    if hist:
        settled = int(hist[-1].get("allserver_ts") or 0) + ALLSERVER_SETTLE_MAX
        known = {(e.get("md5") or "").lower() for e in hist}
        last_md5 = (hist[-1].get("md5") or "").lower()
    else:
        settled, known, last_md5 = 0, set(), ""
    # 2026-11-03 gold:最后一次全服之后零 reload,更早 4 轮他人全服 GM 认不出 → 整体 UNKNOWN、不反查
    last_seen = {}
    for sid, t in reloads.get(last_md5, ()):
        last_seen[sid] = max(last_seen.get(sid, 0), t)
    unexplained, deviated = {}, {}
    for m, evs in reloads.items():
        for sid, t in evs:
            late = t > settled if hist else True
            if not late and (m in known or last_seen.get(sid, 0) > t):
                continue
            if (sid, m) in noted:
                if late:
                    deviated.setdefault(m, {})[sid] = noted[(sid, m)]
                continue
            unexplained.setdefault(m, set()).add(sid)
    return unexplained, deviated


# c-prev 按类型认「全服轮次」:(GM 指令, 构建日志 md5-info 的程序集, Loki 核实范围)。
# Center / Kvk 只发 Center 61(Kvk 由它转给 901~905),每条 GM 记录都是全量;Kvk 的 Loki module 是 MapService
C_PREV_GM_ROUND = {
    "PlayService": ("ReloadGameServer", "GameServer.Hotfix", "all"),
    "MapService": ("ReloadMapServer", "MapServer.Hotfix", "all"),
    "CenterService": ("ReloadCenterServer", "CenterServer.Hotfix", CENTER_SERVER_ID),
    "KvkMapService": ("ReloadKvkServer", "MapServer.Hotfix", ",".join(KVK_SERVER_IDS)),
}


def _gm_allserver_rounds(env, after_ts, md5s, hist, typ="PlayService"):
    """igame GM 里部署后、md5 属于未解释集合、经 Loki 核实生效(同 last-md5 口径)的全服 reload
    → 合成全服轮次(head 待 C 源反查)。2026-10-21 gold:别的机器做的 4 次全服热更不在本机
    _plan_history,c-prev 只能判 UNKNOWN,靠手工 last-md5 + task-log 补。"""
    cmd, _, effect_scope = C_PREV_GM_ROUND[typ]
    out = []
    for gm_id, ts, md5, scope, status, _ in _gm_reload_records(env, page_size=C_PREV_GM_PAGE, cmd=cmd):
        md5 = md5.lower()
        if effect_scope == "all" and scope != "all":
            continue
        if status not in GM_DISPATCHED_STATUS or ts <= after_ts or md5 not in md5s:
            continue
        # 本机 plan 的那次全服在 GM 里也有一条,不重复造轮次(否则 C3c 那类全服后试水中止会被它盖掉)
        if any(
            (e.get("md5") or "").lower() == md5 and abs(int(e.get("allserver_ts") or 0) - ts) <= ALLSERVER_SETTLE_MAX
            for e in hist
        ):
            continue
        started, bad = _gm_reload_effect(env, md5, ts, effect_scope, module=SVC_LOKI_MODULE.get(typ, typ))
        if started and not bad:
            out.append({"env": env, "service_type": typ, "head": None,
                        "allserver_ts": ts, "md5": md5, "gm_id": gm_id})
    return out


def _md5_info(logs, asm="GameServer.Hotfix"):
    """构建日志 `[md5-info] <asm> {"script_md5": ...}` 的 md5;无则 None。"""
    for l in logs:
        m = re.search(re.escape(asm) + r'\b.*?"script_md5"\s*:\s*"([0-9a-fA-F]{32})"', l.get("log", ""))
        if m:
            return m.group(1).lower()
    return None


def _reverse_cprev(rnd, builds, check):
    """C 源反查:全服 reload 前已完成的 success 构建从新到旧拉 md5-info,首个对应程序集(Play 为 GameServer.Hotfix,
    见 C_PREV_GM_ROUND)script_md5 一致的就是 C_prev,写回 rnd["head"];查不到 head 留空(→ UNKNOWN)。
    纯配置差异的构建 md5 相同,取最后完成的那个,配置基线留给试水 verify 的 EXTRA/MISSING 兜底。"""
    asm = C_PREV_GM_ROUND[rnd["service_type"]][1]
    at, md5 = rnd["allserver_ts"], rnd["md5"]
    what = f"部署后最后一次全服 {_utc(at)} UTC 是本机未登记的 GM {rnd['gm_id']}(scriptMd5={md5},他人 / 其他机器所做)"
    rnd["basis"] = what
    cands = [b for b in reversed(_master_success(builds)) if b["finished"] <= at][:C_PREV_REVERSE_MAX]
    tried = []
    try:
        for b in cands:
            print(f"  [c-prev] C 源反查:拉构建 {b['hid']} {b['commit']} 的 md5-info"
                  f"(通常约 1 分钟,最多 {C_PREV_TASK_LOG_TIMEOUT // 60} 分钟)…", flush=True)
            _, _, _, logs, rc = _task_log_fetch(b["hid"], timeout=C_PREV_TASK_LOG_TIMEOUT)
            got = _md5_info(logs, asm)
            # 没收完就零命中不代表 md5 不同:往更老的构建找会拿错的构建顶替(审查 2026-10-21 离线复现)
            if got is None and rc != 0:
                check.append(
                    f"{what};构建 {b['hid']} 的日志没收完(curl exit={rc}),停止 C 源反查,不拿更老的构建顶替 —— "
                    f"手工复核:task-log --history-id {b['hid']} --grep md5-info --timeout 300"
                )
                return
            tried.append(f"{b['hid']}={got[:8] if got else '无 md5-info'}")
            if got == md5:
                rnd["head"] = b["commit"]
                rnd["basis"] = f"{what};C 源反查:该时刻前最后完成且 {asm} script_md5 一致的构建 {b['hid']}"
                check.append(
                    f"C_prev={b['commit']} 由 C 源反查得出(构建 {b['hid']}),只对齐了 Hotfix 代码:纯配置差异的构建 md5 相同,"
                    "配置基线以试水 verify 的 EXTRA/MISSING 为准"
                )
                return
    except SystemExit:
        check.append(f"{what};task-log 不可用(缺凭据或 wss curl,见上方 [FATAL]),没做 C 源反查 —— 补齐后重跑 c-prev")
        return
    except RuntimeError as e:
        check.append(f"{what};task-log 外部依赖失败({str(e)[:200]}),没做 C 源反查 —— 稍后重跑 c-prev")
        return
    if not cands:
        check.append(f"{what};回看窗口内没有它之前完成的 success 构建,无法 C 源反查 —— 加大 --limit 重跑")
        return
    check.append(
        f"{what};C 源反查未命中(查了 {', '.join(tried)})—— 零命中可能是日志没收完,"
        f"手工复核:task-log --history-id {cands[0]['hid']} --grep md5-info --timeout 300;"
        "更早的构建从 build-info 里找"
    )


def _svc_version_line(env, typ, builds, play_prev):
    """Center/Map/Kvk 当前版本粗推导(c-prev 的「各服务版本对照」):部署时刻前最后一个完成的 success 构建,
    再叠加部署后 plan 历史里该类型的全服 / 单服 reload。只给对照,不做 UNKNOWN 归因。
    返回 (一行文本, 是否落后于 Play)。"""
    apps = [a for a in query_apps(env) if a["type"] == typ and a["status"] == "Run"
            and a["server_id"] not in _audit_servers(env)]
    if not apps:
        return None, False
    groups = _deploy_groups(apps, builds)
    b, sids, _, dmax = groups[0]
    base = b["commit"] if b else None
    hist = [e for e in (load_state().get("_plan_history") or [])
            if e.get("env") == env and e.get("service_type") == typ and int(e.get("allserver_ts") or 0) > dmax]
    cur = hist[-1].get("head") if hist else base
    # 部署后该类型有 reload 而本机 plan 历史里没有 → 是别人做的,版本未知(不猜)
    unknown = False
    if not hist:
        try:
            unknown = bool(_reload_md5s_since(env, SVC_LOKI_MODULE.get(typ, typ), dmax, int(time.time()))[0])
        except (RuntimeError, SystemExit):
            unknown = False
    behind = bool(cur and play_prev and play_prev != "UNKNOWN" and not _same_commit(cur, play_prev))
    shown = "UNKNOWN(部署后有未登记的 reload)" if unknown else (cur or "未知构建")
    return f"{typ}={shown}(部署构建 {base or '未知'},{len(sids)} 服)", behind or unknown


def _print_svc_versions(env, play_prev, builds):
    """c-prev --type PlayService 末尾追加各服务版本对照。落后只打 [note],不进 CHECK / 不改 exit code:
    铁律 6 默认只热更 Play,每轮 Play-only 热更后 Center/Map 都会落后,报 CHECK 会变成每轮假警报。
    真正的作用域提醒在 Step 1 汇报里,这里给它实证依据。"""
    print("\n各服务版本对照(Play 当前 C_prev=" + str(play_prev) + "):")
    for typ in ("CenterService", "MapService", "KvkMapService"):
        try:
            line, behind = _svc_version_line(env, typ, builds, play_prev)
        # SystemExit:内部 query_apps/die() 会 sys.exit;对照只是附加信息,不能把 c-prev 本身带崩
        except (RuntimeError, SystemExit) as e:
            print(f"  [note] {typ} 版本推导失败({str(e)[:100]}),跳过")
            continue
        if line is None:
            print(f"  {typ}: 无 Run 应用,跳过")
            continue
        print(f"  {line}" + ("  ← 与 Play 不一致" if behind else ""))
        if behind:
            print(
                f"  [note] {typ} 与 Play 的 C_prev 不一致:Play 侧已生效的配置 / Common Hotfix 改动在 {typ} 未生效。"
                "本轮 diff 若涉及它消费的表或 CenterServer.Hotfix / MapServer.Hotfix / CSSharedHotfix/Common,"
                f"Step 1 汇报要点名,并问用户是否加做(multi-service.md);其 C_prev 以此行为准 plan --type {typ}"
            )


def cmd_c_prev(args):
    """C_prev = 线上当前生效版本。2026-09-24 gold 复盘:三源交叉里 Loki 只能证明"今天没热更",
    md5→commit 只对齐 Hotfix 代码(纯配置差异两构建 md5 相同,分不出),维护确认靠人记忆
    ——执行者把"昨晚部署"补成"最后一个成功构建"(393916),实际跑的是 393824。
    kadmin 应用信息自带 LastDeployTime:部署时刻前最后完成的 success 构建就是镜像内容,可机械推导。"""
    apps = [a for a in query_apps(args.env) if a["type"] == args.type and a["status"] == "Run"]
    # 审核服 GM 拒绝 reload、不参与热更;它随发版部署但部署时刻常与主组不同,版本天然不一致:不进版本不一致 CHECK / MAIN_BASE_OLDEST / cprev_exclude
    audit = _audit_servers(args.env)
    audit_apps = [a for a in apps if a["server_id"] in audit]
    apps = [a for a in apps if a["server_id"] not in audit]
    if not apps:
        die(f"{args.env} 无 Run 状态的 {args.type}(审核服已忽略)")
    check = []
    print(f"=== c-prev({args.env} {args.type},{len(apps)} 个 Run 应用)===")
    limit = args.limit
    builds = _build_history(limit)
    groups = _deploy_groups(apps, builds)
    # 2026-10-21 gold:主组部署于 6 天前,默认 100 条 FATAL,手工 --limit 150 才通。少数组落在窗口外同理
    # (否则 MAIN_BASE_OLDEST=UNKNOWN)。返回条数不满说明历史已到头(或接口有上限),不再翻倍
    while (
        any(b is None and t0 for b, _, t0, _ in groups) and limit < C_PREV_LIMIT_MAX and len(builds) >= limit
    ):
        limit = min(limit * 2, C_PREV_LIMIT_MAX)
        print(f"  [note] 有服的部署早于回看的构建窗口,自动扩到 --limit {limit} 重拉")
        builds = _build_history(limit)
        groups = _deploy_groups(apps, builds)
    for b, sids, t0, t1 in groups:
        label = f"构建 {b['hid']} {b['commit']}(完成 {_utc(b['finished'])})" if b else "早于回看窗口/无部署时刻"
        print(f"  部署 {_utc(t0)} ~ {_utc(t1)} UTC → {label}:{len(sids)} 服")
    for b, sids, _, _ in _deploy_groups(audit_apps, builds) if audit_apps else []:
        print(f"  [note] 审核服 {','.join(sorted(sids))} 部署版本 {b['commit'] if b else '未知构建'},不参与热更,已忽略")
    main_b, main_sids, dmin, dmax = groups[0]
    if main_b is None:
        die(
            f"多数应用的部署时刻早于回看的构建窗口(请求 --limit {limit},接口实际返回 {len(builds)} 条;"
            f"自动扩窗上限 {C_PREV_LIMIT_MAX})—— 返回数 < 请求数说明历史到头或接口有单页上限;"
            "否则核对部署时刻,或手工给更大的 --limit"
        )
    for b, sids, _, _ in groups[1:]:
        shown = ",".join(sorted(sids)[:10]) + (",…" if len(sids) > 10 else "")
        check.append(
            f"{len(sids)} 个服跑的不是 {main_b['commit']}:"
            f"{b['commit'] if b else '未知构建'}({shown}) —— 各服版本不一致,diff 口径需分别核对;"
            "这些服**勿选作试水服**(试水 verify 的 EXTRA/MISSING 判定以主组版本为基线);"
            "此处只列前 10 个,完整名单已落 state(见下方 cprev_exclude 行)"
        )

    st = load_state()
    hist_all = list(st.get("_plan_history") or [])
    # 当前 env 的 plan+allserver 本身就是"最近一次全服"(_plan_history 引入前的轮次只有它)
    cur = st.get(args.env) or {}
    cur_plan, cur_all = cur.get("plan") or {}, cur.get("allserver") or {}
    if cur_all.get("ts") and cur_plan.get("head") and not any(
        e.get("env") == args.env and e.get("allserver_ts") == cur_all["ts"] for e in hist_all
    ):
        hist_all.append(
            {
                "env": args.env,
                "service_type": cur_plan.get("service_type") or "PlayService",
                "head": cur_plan["head"],
                "allserver_ts": cur_all["ts"],
                "md5": cur_all.get("md5"),
            }
        )
    hist_all.sort(key=lambda e: int(e.get("allserver_ts") or 0))
    hist = [
        e
        for e in hist_all
        if e.get("env") == args.env
        and e.get("service_type") == args.type
        and int(e.get("allserver_ts") or 0) > dmax
    ]
    reloads, truncated = {}, False
    now = int(time.time())
    if args.no_loki:
        print("  [note] --no-loki:未扫部署后的 reload 日志,只按部署时刻 + plan 历史推导")
    elif now - dmin > C_PREV_LOKI_MAX_DAYS * 86400:
        check.append(f"部署已超过 {C_PREV_LOKI_MAX_DAYS} 天,未扫 Loki —— 按 steps 文档 A 源手工核对部署后有无热更")
    else:
        reloads, truncated = _reload_md5s_since(args.env, SVC_LOKI_MODULE.get(args.type, args.type), dmin, now)
        # Kvk 与 Map 同为 MapService 模块,按 901~905 把两边的 reload 分开,否则互相算成「无法解释」
        if args.type in ("MapService", "KvkMapService"):
            kvk = args.type == "KvkMapService"
            reloads = {m: {e for e in evs if (e[0] in KVK_SERVER_IDS) == kvk} for m, evs in reloads.items()}
            reloads = {m: evs for m, evs in reloads.items() if evs}
        if truncated:
            check.append("某段 Loki 命中 = limit,可能截断 —— 部署后热更记录不完整")

    noted = {}
    for n in st.get("_reload_notes") or []:
        if n.get("env") == args.env and n.get("service_type") == args.type:
            noted[(str(n.get("server")), (n.get("md5") or "").lower())] = n.get("reason") or ""
    unexplained, deviated = _attribute_reloads(hist, reloads, noted)
    gm_tried = False
    # 他人(其他机器 / 其他 state 文件)做的全服不在本机 plan 历史里:从 igame GM 记录补成轮次
    # (各类型按 C_PREV_GM_ROUND 认 GM 指令)。补完仍有未解释的 reload 就不必反查 —— 结论照样是 UNKNOWN。
    # 2026-10-28 gold:Map 的他人全服 07536d40 只报 UNKNOWN,手工 task-log 才对上 MapServer.Hotfix → f707af68
    if unexplained:
        gm_tried = True
        try:
            synth = _gm_allserver_rounds(args.env, dmax, set(unexplained), hist, args.type)
        except SystemExit:
            synth = []
            check.append("igame GM 记录取不到(缺凭据,见上方 [FATAL]),识别不了他人做的全服热更 —— 补凭据重跑 c-prev")
        except RuntimeError as e:
            synth = []
            check.append(
                f"igame GM 记录 / Loki 核实失败({str(e)[:200]}),识别不了他人做的全服热更 —— 稍后重跑 c-prev"
            )
        if synth:
            hist = sorted(hist + synth, key=lambda e: int(e.get("allserver_ts") or 0))
            unexplained, deviated = _attribute_reloads(hist, reloads, noted)
            if not unexplained and hist[-1].get("gm_id"):
                _reverse_cprev(hist[-1], builds, check)
    if hist:
        last = hist[-1]
        c_prev, basis = last.get("head"), (
            f"部署({_utc(dmax)})后最后一次全服热更 {_utc(last.get('allserver_ts'))} 的 plan head"
        )
        if last.get("gm_id"):
            basis = last.get("basis") or (
                f"部署后最后一次全服 {_utc(last['allserver_ts'])} UTC 是本机未登记的 GM {last['gm_id']};"
                "仍有无法解释的 reload(见下方 CHECK,可能在这次全服之前或之后),未做 C 源反查"
            )
        elif not c_prev:
            check.append(
                f"部署后最后一次全服({_utc(last.get('allserver_ts'))} UTC)的 plan 未登记 head(显式登记未带 --head)"
                " —— 无法据此定位版本,用 task-log md5-info 反查构建"
            )
    else:
        c_prev, basis = main_b["commit"], f"部署时刻前最后完成的 success 构建 {main_b['hid']}"
    for m, sids in unexplained.items():
        check.append(
            f"部署后 Loki 有 scriptMd5={m} 的 reload({len(sids)} 服:{','.join(sorted(sids)[:8])})"
            "无法由 plan 历史解释(md5 未登记,或发生在最后一次全服之后)—— "
            "用 task-log md5-info 反查构建,或按 C_prev=UNKNOWN 走显式 --tables 登记。"
            + (f"(已查 igame GM 最近 {C_PREV_GM_PAGE} 条记录,没找到对应的生效全服)" if gm_tried else "")
            + f"若是人工试服 / 额外验证,登记后不再判 UNKNOWN(最后一次全服之后的仍按偏离服提示):"
            f"note-reload --env {args.env} --type {args.type} --server "
            f"{','.join(sorted(sids)[:8])} --md5 {m} --reason \"<谁、为什么>\""
        )
    for m, by_sid in deviated.items():
        shown = ",".join(sorted(by_sid)[:8]) + (",…" if len(by_sid) > 8 else "")
        check.append(
            f"{len(by_sid)} 服在最后一次全服之后做过已登记的 reload(scriptMd5={m}:"
            f"{'; '.join(sorted(set(by_sid.values()))[:3])}):{shown} —— "
            "版本比主组新,**勿选作试水服**(canary 默认已自动排除;verify-all 对它们少表 / 0 表属预期,核实后 --accept)"
        )
    # 偏离服全集落 state,canary 默认读它自动排除(2026-10-16 gold:偏离 44 个服而 CHECK 只列得下 10 个,
    # 默认试水服 2300 正在没列出的那些里 —— 照 CHECK 手工 --exclude 会选中偏离服,试水基线就错了)。
    dev_sids = sorted(
        {str(s) for _, sids, _, _ in groups[1:] for s in sids}
        | {str(s) for by_sid in deviated.values() for s in by_sid}
    )
    if unexplained or not c_prev:
        c_prev = "UNKNOWN"
    rec = {"ts": now, "type": args.type, "c_prev": c_prev, "servers": dev_sids}
    # cprev_exclude 只放 Play 的(canary 选 Play 试水服读它);其他类型分 key 存。2026-10-28 gold:
    # 先跑 Play 再跑 --type MapService,Play 名单 [3040] 被 Map 的 [3041] 覆盖,canary 只能手工 --exclude
    if args.type == "PlayService":
        st.setdefault(args.env, {})["cprev_exclude"] = rec
        where = f"{args.env}.cprev_exclude),canary 默认自动排除"
    else:
        st.setdefault(args.env, {}).setdefault("cprev_exclude_by_type", {})[args.type] = rec
        where = f"{args.env}.cprev_exclude_by_type.{args.type}),不动 Play 的 cprev_exclude"
    save_state(st)
    print(
        f"\ncprev_exclude={len(dev_sids)} 个偏离服已落 state({where}"
        "(完整名单见状态文件;人读 CHECK 行按上面截断)"
    )
    print(f"\nC_prev={c_prev}")
    print(f"  依据:{basis}")
    # 主程序集(GameServer.dll 等)只在部署时换,热更不动它:Hotfix 能引用的主程序集成员以部署 commit 为准,
    # 用 C_prev(可能是上一轮热更 head)会漏掉"部署后、上一轮热更已带上"的主工程改动。
    print(f"MAIN_BASE={main_b['commit']}")
    print(f"  依据:主程序集只随部署更换,部署时跑的是构建 {main_b['hid']};Step 1 主程序集签名检查用它作基线,不用 C_prev")
    # 各服版本不一致时,少数组可能跑着更老的主程序集:5a 以 MAIN_BASE 为基线对它们不成立
    older = [g for g in groups[1:] if g[0] is None or g[0]["finished"] < main_b["finished"]]
    if older:
        oldest = None if any(g[0] is None for g in older) else min((g[0] for g in older), key=lambda b: b["finished"])
        n = sum(len(g[1]) for g in older)
        print(f"MAIN_BASE_OLDEST={oldest['commit'] if oldest else 'UNKNOWN'}")
        print(
            f"  依据:{n} 个服跑的主程序集比 MAIN_BASE 更老"
            + (f"(构建 {oldest['hid']})" if oldest else "(部署早于回看窗口,加大 --limit 重跑)")
            + ";5a 要覆盖全部服就用它作基线,否则热更前把这些服排除"
        )
    for c in check:
        print(f"  [CHECK] {c}")
    if c_prev != "UNKNOWN":
        print(f"  ▶ plan --env {args.env} --type {args.type} --base {c_prev} --head <C_new>")
    if args.type == "PlayService":
        _print_svc_versions(args.env, c_prev, builds)
    if check:
        sys.exit(2)


# ---------------- refresh-kadmin-token(独立浏览器 profile + CDP 自动续 token) ----------------
# .env 里的 token 是浏览器 localStorage 的一次性快照,不随页面使用续期,约 3 天必过期(2026-10-08 实测
# 浏览器与 .env 同一 exp)。kadmin 前端「谷歌账户登录」可用 Google 会话免密换新 token,而 Google 会话
# 活得远比 3 天长 —— 故用一个专用 profile 保住 Google 会话,过期时拉起浏览器代点登录、经 CDP 读 token。
# 不依赖 wmux / MCP,只用 stdlib + 本机 Edge/Chrome。token 只在本进程内存与 .env 里,不打印。

KADMIN_WEB = "https://kadmin.tap4fun.com"
KADMIN_BROWSER_PROFILE = Path.home() / ".x3-hotfix" / "kadmin-browser"
KADMIN_TOKEN_MIN_LEFT = 86400  # 与 check-env 的「24h 内到期」warn 同口径,续出来的 token 不应一出生就被 warn
KADMIN_MANUAL_HINT = (
    "手工后备:浏览器登录 https://kadmin.tap4fun.com → F12 Console → localStorage.getItem('token')"
    " → 写入仓库根 .env 的 X3_KADMIN_WEB_TOKEN=<值>"
)
_LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # 127.0.0.1 不能走系统代理


def _browser_paths():
    if sys.platform == "win32":
        roots = [r for r in (os.environ.get(k) for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")) if r]
        return {
            "chrome": [os.path.join(r, "Google", "Chrome", "Application", "chrome.exe") for r in roots],
            "edge": [os.path.join(r, "Microsoft", "Edge", "Application", "msedge.exe") for r in roots],
        }
    if sys.platform == "darwin":
        return {"chrome": ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"],
                "edge": ["/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]}
    return {"chrome": [shutil.which(n) or "" for n in ("google-chrome", "chromium", "chromium-browser")],
            "edge": [shutil.which("microsoft-edge") or ""]}


def _default_browser_kind():
    """Windows 默认浏览器,只认 Chrome/Edge;其他(Firefox 已移除 CDP)返回 None。"""
    if sys.platform != "win32":
        return None
    import winreg

    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\Shell\Associations\UrlAssociations\https\UserChoice",
        ) as k:
            prog = winreg.QueryValueEx(k, "ProgId")[0]
    except OSError:
        return None
    return {"ChromeHTML": "chrome", "MSEdgeHTM": "edge"}.get(prog)


def _find_browser():
    """(kind, exe):默认浏览器是 Chrome/Edge 就用它,否则 Chrome → Edge。"""
    paths = _browser_paths()
    for kind in dict.fromkeys([_default_browser_kind(), "chrome", "edge"]):
        exe = next((p for p in paths.get(kind, []) if p and os.path.isfile(p)), None)
        if exe:
            return kind, exe
    return None


def _cdp_alive(port):
    try:
        _LOCAL.open(f"http://127.0.0.1:{port}/json/version", timeout=2).read()
        return True
    except OSError:
        return False


def _launch_browser(exe, profile, url):
    """拉起(或复用)专用 profile 的浏览器,返回 CDP 端口。
    --remote-debugging-port=0 由浏览器自选端口并写进 <profile>/DevToolsActivePort,避免端口冲突;
    同一 profile 已有实例在跑时新进程会把 URL 交给它然后退出,故先尝试复用。"""
    profile.mkdir(parents=True, exist_ok=True)
    port_file = profile / "DevToolsActivePort"

    def _port():
        try:
            return int(port_file.read_text().splitlines()[0])
        except (OSError, ValueError, IndexError):
            return None

    port = _port()
    if port and _cdp_alive(port):
        # 端口活着就只复用,绝不 unlink + Popen:第二个进程只把 URL 交给原实例就退出、不重写
        # DevToolsActivePort,会 20s 后误报开不出端口(2026-10-08 review 实测)。无 page 时 PUT /json/new 开页。
        for _ in range(3):
            try:
                page = _pick_page(_cdp_pages(port))
                if page:
                    _cdp_eval(page["webSocketDebuggerUrl"], f"location.href={json.dumps(url)};'ok'")
                else:
                    _cdp_new_page(port, url)
                return port
            except (OSError, RuntimeError, ValueError):
                time.sleep(1)
        die(
            f"该 profile 的浏览器在运行(调试端口 {port} 存活)但无法开页 —— 关掉这个浏览器窗口后重跑。"
            f"{KADMIN_MANUAL_HINT}"
        )
    port_file.unlink(missing_ok=True)
    subprocess.Popen(
        [exe, "--remote-debugging-port=0", f"--user-data-dir={profile}",
         "--no-first-run", "--no-default-browser-check", "--new-window", url],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    for _ in range(40):
        port = _port()
        if port and _cdp_alive(port):
            return port
        time.sleep(0.5)
    die(f"浏览器已启动但 20s 内未开出调试端口({exe})。{KADMIN_MANUAL_HINT}")


def _cdp_pages(port):
    return json.loads(_LOCAL.open(f"http://127.0.0.1:{port}/json", timeout=5).read())


def _cdp_new_page(port, url):
    # Chrome 111+ 要求 PUT,GET 会被拒。url 原样拼进 query 不做 quote:须是不含 & / # 的页面 URL(现仅传 KADMIN_WEB 常量)
    req = urllib.request.Request(f"http://127.0.0.1:{port}/json/new?{url}", method="PUT")
    _LOCAL.open(req, timeout=5).read()


def _pick_page(pages):
    """profile 里可能有残留 tab:优先 kadmin 页,其次 https 页(Google 登录页提示依赖它),最后 http 页。
    chrome-extension:// / chrome:// / about: 页一律不挑:对它们 location.href 跳不了却返回 'ok',
    复用会假装成功、主循环静默到超时;没有可用页时返回 None,让调用方 PUT /json/new 开新页。"""
    pages = [p for p in pages if p.get("type") == "page"]
    for pred in (lambda u: u.startswith(KADMIN_WEB), lambda u: u.startswith("https://"), lambda u: u.startswith("http")):
        hit = next((p for p in pages if pred(p.get("url", ""))), None)
        if hit:
            return hit
    return None


def _ws_recv_exact(s, n):
    buf = b""
    while len(buf) < n:
        chunk = s.recv(n - len(buf))
        if not chunk:
            raise RuntimeError("CDP 连接被浏览器关闭")
        buf += chunk
    return buf


def _ws_send(s, text, opcode=0x1):
    data = text.encode() if isinstance(text, str) else text
    n, mask = len(data), os.urandom(4)
    if n < 126:
        hdr = struct.pack(">BB", 0x80 | opcode, 0x80 | n)
    elif n < 65536:
        hdr = struct.pack(">BBH", 0x80 | opcode, 0x80 | 126, n)
    else:
        hdr = struct.pack(">BBQ", 0x80 | opcode, 0x80 | 127, n)
    s.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))


def _ws_recv(s):
    msg = b""
    while True:
        b1, b2 = _ws_recv_exact(s, 2)
        n = b2 & 0x7F
        if n == 126:
            n = struct.unpack(">H", _ws_recv_exact(s, 2))[0]
        elif n == 127:
            n = struct.unpack(">Q", _ws_recv_exact(s, 8))[0]
        payload = _ws_recv_exact(s, n)
        op = b1 & 0x0F
        if op == 0x9:
            _ws_send(s, payload, opcode=0xA)
            continue
        if op == 0x8:
            raise RuntimeError("CDP 连接被浏览器关闭")
        msg += payload
        if b1 & 0x80:
            return msg.decode("utf-8", errors="replace")


def _cdp_call(ws_url, method, params=None):
    """最小 WebSocket 客户端发一条 CDP 命令(只连 127.0.0.1 明文 ws,stdlib 足够)。"""
    m = re.match(r"ws://([^/:]+):(\d+)(/.*)", ws_url)
    s = socket.create_connection((m.group(1), int(m.group(2))), timeout=15)
    try:
        key = base64.b64encode(os.urandom(16)).decode()
        s.sendall(
            f"GET {m.group(3)} HTTP/1.1\r\nHost: {m.group(1)}:{m.group(2)}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode()
        )
        resp = b""
        while b"\r\n\r\n" not in resp:
            resp += _ws_recv_exact(s, 1)
        if b" 101 " not in resp.split(b"\r\n")[0]:
            raise RuntimeError(f"CDP WebSocket 握手失败: {resp[:120]!r}")
        _ws_send(s, json.dumps({"id": 1, "method": method, "params": params or {}}))
        while True:
            d = json.loads(_ws_recv(s))
            if d.get("id") == 1:
                if "error" in d:
                    raise RuntimeError(f"CDP {method} 失败: {d['error']}")
                return d.get("result") or {}
    finally:
        s.close()


def _cdp_eval(ws_url, expr):
    r = _cdp_call(ws_url, "Runtime.evaluate", {"expression": expr, "returnByValue": True})
    return (r.get("result") or {}).get("value")


def _browser_close(port):
    try:
        ver = json.loads(_LOCAL.open(f"http://127.0.0.1:{port}/json/version", timeout=3).read())
        _cdp_call(ver["webSocketDebuggerUrl"], "Browser.close")
    except (OSError, RuntimeError, KeyError, ValueError):
        pass


def _write_env_key(key, value):
    """替换 .env 里 key= 那一行(没有就追加),其余行与注释原样保留;同步 os.environ。"""
    if not ENV_FILE:
        die("找不到 agent_skill 仓库根,无法定位 .env")
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines() if ENV_FILE.exists() else []
    hit = [i for i, l in enumerate(lines) if l.split("=", 1)[0].strip() == key]
    if hit:
        lines[hit[0]] = f"{key}={value}"
        lines = [l for i, l in enumerate(lines) if i not in hit[1:]]
    else:
        lines.append(f"{key}={value}")
    ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ[key] = value


_KADMIN_PROBE_JS = (
    "JSON.stringify({path:location.pathname+location.search,token:localStorage.getItem('token')})"
)
_KADMIN_CLICK_JS = (
    "(()=>{const b=document.querySelector('button.login_by_google');"
    "if(b){b.click();return 'clicked'}return 'nobutton'})()"
)
_KADMIN_FORCE_JS = f"localStorage.removeItem('token');location.href='{KADMIN_WEB}/login';'ok'"


def cmd_refresh_kadmin_token(args):
    """拉起专用 profile 浏览器取 kadmin 新 token 写入 .env。
    首次使用需在弹出窗口里用公司 Google 账号登录一次,之后 Google 会话留在 profile 里,
    token 过期时自动代点「谷歌账户登录」免密换新(实测整条命令约 20s,含拉起浏览器)。"""
    found = _find_browser()
    if not found:
        die(f"本机未找到 Chrome/Edge,无法自动续 kadmin token。{KADMIN_MANUAL_HINT}")
    kind, exe = found
    # 按浏览器分 profile:Chrome/Edge 的 cookie 加密密钥各自独立,混用同一目录会丢 Google 会话
    profile = KADMIN_BROWSER_PROFILE / kind
    print(f"拉起浏览器(profile {profile}):{exe}")
    port = _launch_browser(exe, profile, KADMIN_WEB + "/")
    start = time.time()
    deadline = start + args.timeout
    last_click, forced, prompted, noted, token, last_url = 0.0, False, False, False, None, ""
    try:
        while time.time() < deadline:
            time.sleep(2)
            if not (prompted or noted) and time.time() - start >= 60:
                # 不在进循环时就提示「请登录」:Google 会话有效时全程无需人工,提前提示会误导用户去操作
                print(f"  仍未拿到 token(当前页面 {last_url or '无'});如窗口里有登录/授权页请手动完成,本命令继续等待……")
                noted = True
            try:
                page = _pick_page(_cdp_pages(port))
                url = last_url = (page or {}).get("url", "")
                raw = _cdp_eval(page["webSocketDebuggerUrl"], _KADMIN_PROBE_JS) if url.startswith(KADMIN_WEB) else ""
                if raw is None:
                    continue  # 探针无返回(跳转中 / 页面脚本异常),不能当「没有 token」处理
                info = json.loads(raw) if raw else None
            except (OSError, RuntimeError, ValueError):
                continue  # 页面跳转中执行上下文被销毁 / 调试端口瞬时不可达 / 探针输出非 JSON,下一轮再看
            if info is not None:
                tok = info.get("token") or ""
                left = (_jwt_exp(tok) or 0) - time.time()
                if tok and (left > KADMIN_TOKEN_MIN_LEFT or (forced and left > 600)):
                    token = tok
                    break
                if tok and not forced:
                    print("  浏览器里的 token 已过期或将过期,清掉后重新登录")
                    _cdp_eval(page["webSocketDebuggerUrl"], _KADMIN_FORCE_JS)
                    forced = True
                elif info.get("path", "").startswith("/login") and "ticket=" not in info.get("path", "") \
                        and time.time() - last_click > 20:
                    _cdp_eval(page["webSocketDebuggerUrl"], _KADMIN_CLICK_JS)
                    last_click = time.time()
            elif url.startswith("https://") and not prompted:
                print("  ▶ 请在弹出的浏览器窗口里用公司 Google 账号登录(只需一次,之后自动续期),本命令会等待……")
                prompted = True
    finally:
        _browser_close(port)
    if not token:
        die(
            f"{args.timeout}s 内未拿到 kadmin token(最后停在 {last_url or '无页面'};未完成登录?)。"
            f"可加大 --timeout 重跑。{KADMIN_MANUAL_HINT}"
        )
    _write_env_key("X3_KADMIN_WEB_TOKEN", token)
    print(f"[OK] X3_KADMIN_WEB_TOKEN 已写入 {ENV_FILE} = {token[:8]}***{token[-6:]}{_exp_note(_jwt_exp(token))}")


# ---------------- task-log(kadmin 任务执行日志,免钉钉自查) ----------------


def _task_log_fetch(history_id, task_index=0, timeout=150):
    """拉一个 workflow history 的任务日志 → (wf_name, wf_id, task_result_id, logs, curl_exit)。"""
    token = os.environ.get("X3_KADMIN_WEB_TOKEN", "").strip()
    if not token:
        die(
            "缺 X3_KADMIN_WEB_TOKEN。先跑 refresh-kadmin-token(自动拉起浏览器取 token 写 .env);"
            "或手工 浏览器登录 https://kadmin.tap4fun.com → F12 Console → localStorage.getItem('token') → 写入仓库根 .env"
        )
    # 1) openapi 按 historyId 拿 name + taskResultId
    res = ka_post(
        WF_SUBMIT_ENV,
        "/api/workflow-key/history",
        {"page": 1, "limit": 1, "workflowExecuteHistoryIds": [history_id]},
    )
    lst = (res.get("info") or {}).get("list") or []
    if not lst:
        die(f"historyId={history_id} 不存在")
    h = lst[0]
    wf_name = h.get("name")
    tasks = h.get("tasks") or []
    if not tasks:
        die("该 history 无 task")
    task_result_id = tasks[min(task_index, len(tasks) - 1)].get("taskResultId")
    # 2) openapi 按 name 拿 workflowId
    res = ka_post(WF_SUBMIT_ENV, "/api/workflow-key/query", {"page": 1, "limit": 100})
    wf_id = next(
        (
            w["id"]
            for w in (res.get("info") or {}).get("list", [])
            if w.get("name") == wf_name
        ),
        None,
    )
    if wf_id is None:
        die(f"未找到工作流 {wf_name}")
    # 3) WebSocket 拉日志。判据见 _find_wss_curl():按 Protocols 探测,不看版本号 ——
    #    判版本号会选中一个不支持 wss 的 curl,把失败推迟到实际连接,
    #    报 `Protocol "wss" not supported` 却被下面的 die 包装成"token 过期?",误导排查方向。
    curl_bin = _find_wss_curl()
    if not curl_bin:
        die(
            "本机未找到支持 wss 的 curl(编译期特性,与版本号无关;Git for Windows 与 System32 的都不带)。\n"
            "  ▶ 安装:winget install --id cURL.cURL --exact --scope user(官方包带 ws/wss),"
            "或 .env 设 X3_WSS_CURL=<curl.exe 路径>\n"
            "  ▶ 或改走浏览器路径(token 不必离开浏览器):见 references/task-log-browser.md"
        )
    ws = (
        f"wss://api-kadmin-inner.tap4fun.com/api/workflow/stage/task/result"
        f"?taskResultId={task_result_id}&workflowId={wf_id}&token={token}"
    )
    r = subprocess.run(
        [curl_bin, "-sS", "--max-time", str(timeout), "--no-buffer", "-K", "-"],
        input=_curl_config(url=ws),
        capture_output=True,
    )
    raw = r.stdout.decode("utf-8", errors="replace")
    if not raw.strip():
        err = r.stderr.decode(errors="replace")
        if re.search(r"\b401\b", err):
            die(
                "X3_KADMIN_WEB_TOKEN 已过期或无效(WebSocket 升级被拒 401),"
                "跑 refresh-kadmin-token 续期后重试(或手工从 kadmin 前端 localStorage.getItem('token') 取值写入 .env)。"
                f"curl stderr:{err[:200]}"
            )
        die(
            f"未读到日志(taskResultId={task_result_id};exit={r.returncode};"
            f"curl={curl_bin};curl stderr:{err[:200]})"
        )
    # 4) 解析连续 JSON 数组帧
    decoder, logs, s = json.JSONDecoder(), [], raw.lstrip()
    while s:
        try:
            arr, end = decoder.raw_decode(s)
            if isinstance(arr, list):
                logs.extend(arr)
            s = s[end:].lstrip()
        except ValueError:
            break
    return wf_name, wf_id, task_result_id, logs, r.returncode


def cmd_task_log(args):
    """拉 kadmin workflow 任务执行日志(WebSocket,前端登录态 token)。
    用途:release 后核验分发详情(ServerIDs/image_tag/oops 提交)、构建日志查 gitCommitID,
    不再依赖用户从钉钉群贴通知。"""
    wf_name, wf_id, task_result_id, logs, rc = _task_log_fetch(args.history_id, args.task_index, args.timeout)
    print(
        f"=== task-log historyId={args.history_id} wf={wf_name}(id={wf_id}) "
        f"taskResultId={task_result_id} 共 {len(logs)} 行 ==="
    )
    pat = re.compile(args.grep) if args.grep else None
    shown = 0
    for l in logs:
        line = l.get("log", "")
        if pat and not pat.search(line):
            continue
        print(line[: args.width])
        shown += 1
    if pat:
        print(f"--- grep '{args.grep}' 命中 {shown}/{len(logs)} 行 ---")
    # 服务端推完整日志后主动断开(exit 0);curl 28 = --max-time 到点被掐,日志没收完。
    # 实测构建 394063 需 72s:25s 只收到约 1000 行、md5-info 零命中,看起来像真阴性。
    if rc == 28 or (pat and shown == 0 and rc != 0):
        print(
            f"[warn] 日志可能没收完(curl exit={rc},超时 {args.timeout}s),"
            f"零命中不代表没有,加大 --timeout 重试"
        )


# ---------------- main ----------------


def main():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("apps")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--type", choices=SERVER_TYPES)
    s.add_argument("--server", help="逗号分隔 serverId;给定时输出同主机影响面")
    s.set_defaults(fn=cmd_apps)

    s = sub.add_parser(
        "plan", help="登记 Step 1 改动范围(后续门禁与生效校验的基准,每轮热更必跑)"
    )
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--base", help="上一次上线的 commit(C_prev)")
    s.add_argument("--head", help="本次要热更的 commit(C_new)")
    s.add_argument("--repo", help="x3-project 本地路径(缺省读 X3_PROJECT_PATH)")
    s.add_argument(
        "--tables",
        help="显式给出配置表清单(逗号分隔,相对 ProtoGen 的路径);纯 Hotfix 热更传空串",
    )
    s.add_argument(
        "--hotfix-changed",
        action="store_true",
        help="显式声明本次有 Hotfix 代码变更(C_prev 未知、显式 --tables 登记且为纯 Hotfix 时必传)",
    )
    s.add_argument(
        "--degraded-ack",
        default="",
        help="降级缺席确认:Step 0 用户选缺席继续时传入缺席 key(逗号分隔,如 X3_OOPS_COOKIE,wss;大小写不限,X3_ 前缀可省)，state 可见",
    )
    s.add_argument("--type", default="PlayService", choices=SERVER_TYPES)
    s.add_argument("--note", help="本次热更目的(留档)")
    s.add_argument(
        "--amend-tables",
        help="范围变更再确认后补登记表(逗号分隔):只并入 plan.tables,保留 release/试水/观察进度。"
        "试水 verify 报 EXTRA 且用户确认上线时用;全服后拒绝",
    )
    s.add_argument("--amend-reason", default="", help="补登记理由(用户确认内容,必填,记入 plan.amends)")
    s.set_defaults(fn=cmd_plan)

    s = sub.add_parser(
        "c-prev",
        help="推导 C_prev(线上当前生效版本):应用部署时刻 → 当时已完成的 success 构建,"
        "再叠加部署后的全服热更(plan 历史 + Loki)",
    )
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--type", default="PlayService", choices=SERVER_TYPES)
    s.add_argument("--limit", type=int, default=100, help="回看构建条数(默认 100)")
    s.add_argument("--no-loki", action="store_true", help="不扫 Loki(只按部署时刻 + plan 历史推导)")
    s.set_defaults(fn=cmd_c_prev)

    s = sub.add_parser("state", help="查看本环境当前流程进度(下一步能不能做)")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.set_defaults(fn=cmd_state)

    s = sub.add_parser("release")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--type", default="PlayService", choices=SERVER_TYPES)
    s.add_argument(
        "--servers",
        required=True,
        help="逗号分隔 serverId,或 all(标准热更流程一律用 all,一次释放到全部主机)",
    )
    s.add_argument(
        "--image-tag", required=True, help="热更产物来源的服务器镜像 tag(线上=master)"
    )
    s.add_argument("--apply", action="store_true")
    s.add_argument(
        "--no-wait",
        action="store_true",
        help="提交后不等完成就返回(默认会内联轮询到 success 才返回)。"
        "用了它就必须自己跑 release-status,否则后续 reload 会读到旧产物",
    )
    s.add_argument(
        "--timeout", type=int, default=900, help="内联轮询上限秒数(默认 900)"
    )
    s.add_argument(
        "--force",
        action="store_true",
        help="越过 tag 核对(master 最新 success 构建 ≠ plan.head)。需 --force-reason",
    )
    s.add_argument("--force-reason", help="越过 tag 核对的理由(记入状态文件)")
    s.set_defaults(fn=cmd_release)

    s = sub.add_parser("release-status")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--history-id", type=int, required=True)
    s.add_argument("--timeout", type=int, default=900)
    s.add_argument("--type", default="PlayService", choices=SERVER_TYPES,
                   help="对应 release 的 --type(决定写哪份 release 记录)")
    s.set_defaults(fn=cmd_release_status)

    s = sub.add_parser("parse-notify")
    s.add_argument("--file", help="通知文本文件;缺省读 stdin")
    s.set_defaults(fn=cmd_parse_notify)

    s = sub.add_parser(
        "last-md5",
        help="Step 3 路径 B:上一次经 Loki 确认真生效的 Game script_md5(只读,零 Hotfix diff 时沿用)",
    )
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.set_defaults(fn=cmd_last_md5)

    s = sub.add_parser(
        "probe-md5",
        help="错误md5探测拿主机侧真实script_md5(仅Hotfix有改动且构建日志路径A不可用时用;零Hotfix diff直接沿用旧md5)",
    )
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--server", required=True, help="试水服 serverId(canary 选定的)")
    s.add_argument(
        "--wait", type=int, default=30, help="发 GM 后等 Loki 出日志的秒数(默认 30)"
    )
    s.add_argument(
        "--force",
        action="store_true",
        help="越过「释放是否就绪」门禁(需 --force-reason)",
    )
    s.add_argument("--force-reason", help="越过门禁的理由(会记入状态文件)")
    s.set_defaults(fn=cmd_probe_md5)

    s = sub.add_parser("reload")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--servers", help="逗号分隔 serverId(与 --all-server 二选一)")
    s.add_argument("--all-server", action="store_true")
    s.add_argument(
        "--md5", required=True, help="Game script_md5(gold 必须正确,否则 reload 被拒)"
    )
    s.add_argument(
        "--wait",
        type=int,
        default=None,
        help="提交后最长等多少秒确认已派发(每 10s 查一次 detail + Loki Reload Start)。"
        "默认单服 30、全服 90",
    )
    s.add_argument(
        "--remark", default="hotfix-cli", help="igame 备注(审批人可见,写明目的)"
    )
    s.add_argument(
        "--force",
        action="store_true",
        help="越过流程门禁(释放未就绪/试水未验/观察期不足/重复全服)。需 --force-reason,"
        "且应先向用户说明理由并获同意",
    )
    s.add_argument("--force-reason", help="越过门禁的理由(会记入状态文件备查)")
    s.add_argument(
        "--service", choices=list(SVC_RELOAD), default="Play",
        help="服务类型(默认 Play)。Center/Map/Kvk 默认 dry-run 只打印 GM payload,加 --apply 才提交;"
        "--md5 填对应服务自己的 script_md5(Map 与 Kvk 共用 Map 的)。Center/Kvk 固定发 Center 61",
    )
    s.add_argument("--apply", action="store_true", help="--service 非 Play 时真正提交(Play 始终直接提交)")
    s.set_defaults(fn=cmd_reload)

    s = sub.add_parser(
        "verify-svc",
        help="Center/Map/Kvk reload 结果核验:单服 reload 序列 / Map 全服覆盖率 / 失败签名 / 报错对比"
        "(只写 state.<env>.svc.<Type>,不碰 Play 记录)",
    )
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--service", required=True, choices=["Center", "Map", "Kvk"])
    s.add_argument("--server", help="Map 单服用:Play 服号(Loki serverid=服号+1)")
    s.add_argument("--all-server", action="store_true", help="Map 全服覆盖率(Kvk 总是核 901~905)")
    s.add_argument("--md5", help="缺省取 state 里这次 reload 的 md5")
    s.add_argument("--reload-epoch", type=int, default=0, help="reload 时刻 unix 秒(缺省取 state)")
    s.add_argument("--since", type=int, default=900, help="reload 后回看秒数(默认 900)")
    s.set_defaults(fn=cmd_verify_svc)

    s = sub.add_parser("verify")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--server", required=True)
    s.add_argument("--md5", required=True)
    s.add_argument(
        "--since",
        type=int,
        default=600,
        help="回看秒数(锚=now;给了 --reload-epoch 则锚=epoch)",
    )
    s.add_argument(
        "--reload-epoch",
        type=int,
        default=0,
        help="实际 reload 执行时刻 unix 秒。审批异步派发/他人代跑后的事后核查必传,"
        "窗口=[epoch-60, epoch+since]。窗口内同 md5 多次 reload 时取最后一次,"
        "核查特定一次请收窄 --since(如 120)",
    )
    s.add_argument(
        "--expect-tables", action="store_true", help="预期有配置变更(0 tables 时报警)"
    )
    s.set_defaults(fn=cmd_verify)

    s = sub.add_parser("verify-all")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument(
        "--since",
        type=int,
        default=None,
        help="回看秒数;缺省时窗口起点锚定本轮全服提交时刻 - 60s(无全服记录则回看 900s)",
    )
    s.add_argument(
        "--no-wait",
        action="store_true",
        help="不等全服派发收敛(默认:距全服提交不足 10 分钟时每 90s 重查,Finished 数连续两次不变才判)",
    )
    s.add_argument(
        "--expect-tables",
        type=int,
        default=0,
        help="预期每服至少 N 张表 reloaded;不满足的服列为 problem。"
        "默认 0 时启用智能检测:0 表与 >0 表混合出现→按主机聚类报警",
    )
    s.add_argument("--accept", help="人工核实过的问题服,逗号分隔:从问题名单剔除并落 state(本轮全服内沿用)")
    s.add_argument("--accept-reason", help="--accept 的核实结论与证据(必填)")
    s.add_argument("--md5", help="仅为与 verify 参数风格一致而接受:不参与过滤,与 state 全服 md5 不符时提示")
    s.set_defaults(fn=cmd_verify_all)

    s = sub.add_parser("canary")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument(
        "--threshold",
        type=int,
        default=CANARY_LOGIN_THRESHOLD,
        help="及格线:近 window 登录数",
    )
    s.add_argument("--window", default=CANARY_WINDOW, help="活跃度统计窗口(默认 1h)")
    s.add_argument("--server", help="校验指定服是否达标(达标 exit0,否则 exit2)")
    s.add_argument("--list", action="store_true", help="列出全部合格候选服")
    s.add_argument("--exclude", help="额外排除的服号,逗号分隔(c-prev 的偏离名单已自动排除,这里只作追加)")
    s.set_defaults(fn=cmd_canary)

    s = sub.add_parser("watch-errors")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--server", required=True)
    s.add_argument("--observe", type=int, default=10, help="观察分钟数(默认 10)")
    s.add_argument(
        "--reload-epoch", type=int, default=0, help="热更时刻 unix 秒(缺省=now-observe)"
    )
    s.add_argument(
        "--baseline-mult",
        type=int,
        default=3,
        help="基线窗口=观察窗的几倍(默认 3,降噪)",
    )
    s.set_defaults(fn=cmd_watch_errors)

    s = sub.add_parser("observe-gate")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--server", help="试水服(缺省=state 里本轮试水 reload 的服)")
    s.add_argument(
        "--reload-epoch",
        type=int,
        default=0,
        help="试水 reload 时刻 unix 秒(缺省=state 里该试水服的试水时刻;无记录才用 now)",
    )
    s.add_argument(
        "--checkpoints", default="1,5,10", help="检查点(分钟),逗号分隔,默认 1,5,10"
    )
    s.add_argument(
        "--baseline-mult", type=int, default=3, help="基线=最后检查点的几倍时长(默认 3)"
    )
    s.set_defaults(fn=cmd_observe_gate)

    s = sub.add_parser("newplayer-check")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--server", help="服号(逗号分隔多服);缺省/all = 全部 PlayService")
    s.add_argument("--reload-epoch", type=int, default=0, help="窗口起点 unix 秒(缺省=now-minutes)")
    s.add_argument("--minutes", type=int, default=30, help="窗口分钟数(默认 30)")
    s.add_argument("--min-reg", type=int, default=NEWPLAYER_MIN_REG,
                   help=f"点名服时窗口内至少几个新号才算覆盖(默认 {NEWPLAYER_MIN_REG})")
    s.set_defaults(fn=cmd_newplayer_check)

    s = sub.add_parser(
        "check-env", help="自检环境变量与工具,缺则给出补齐指引;每次开跑前先运行"
    )
    s.add_argument(
        "--env",
        choices=["dev", "beta", "gold"],
        help="核对哪个 igame 环境的凭据(默认 gold)",
    )
    s.set_defaults(fn=cmd_check_env)

    s = sub.add_parser(
        "oops-recent", help="列 x3 项目近期的 hot-update workflows(找 playbook_id 用)"
    )
    s.add_argument(
        "--scan", type=int, default=20, help="扫最近 N 个 x3 workflow(默认 20)"
    )
    s.add_argument("--limit", type=int, default=10, help="展示上限")
    s.add_argument("--env", choices=["dev", "beta", "gold"], help="仅为参数风格一致而接受:不分环境扫描,已忽略")
    s.set_defaults(fn=cmd_oops_recent)

    s = sub.add_parser(
        "oops-cmd", help="按 workflow _id 展示 hot-update 实际执行参数 + 状态机日志"
    )
    s.add_argument(
        "--wf-id",
        required=True,
        help="oops workflow _id(24 位 hex,oops-recent 输出里的 wf_id)",
    )
    s.add_argument("--show-ids", action="store_true", help="展开完整 ids 列表")
    s.set_defaults(fn=cmd_oops_cmd)

    s = sub.add_parser(
        "oops-recap", help="按 playbook_id 拉 ansible 逐主机 PLAY RECAP(核对释放到位)"
    )
    s.add_argument(
        "--playbook-id", required=True, help="从 oops-cmd 输出的 playbook_id 复制"
    )
    s.add_argument("--raw", action="store_true", help="打印全 stdout(去 ANSI 色)")
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"], help="落盘 recap_ok_ts 的环境(与 release 同 env)")
    s.add_argument("--type", default="PlayService", choices=SERVER_TYPES,
                   help="核的是哪个类型的 release(Center 单独释放时填 CenterService)")
    s.add_argument(
        "--wait", type=int, default=300, help="未见 PLAY RECAP 时最长轮询秒数(playbook 仍在执行,默认 300)"
    )
    s.add_argument(
        "--expect-hosts",
        type=int,
        default=None,
        help="预期主机数(缺省取 state 里 release 本次涉及的主机数 host_n)",
    )
    s.set_defaults(fn=cmd_oops_recap)

    s = sub.add_parser(
        "note-reload",
        help="登记一次工具外的单服 reload(人工试服 / 额外验证),c-prev 据此解释对不上 plan 历史的 md5",
    )
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--server", required=True, help="服号,逗号分隔")
    s.add_argument("--md5", required=True, help="那次 reload 的 scriptMd5(32 位)")
    s.add_argument("--type", default="PlayService", choices=SERVER_TYPES)
    s.add_argument("--reason", required=True, help="谁、为什么做的这次 reload")
    s.add_argument("--at", type=int, help="reload 时刻 epoch(可选,仅留档)")
    s.set_defaults(fn=cmd_note_reload)

    s = sub.add_parser("build-info")
    s.add_argument("--limit", type=int, default=5)
    s.set_defaults(fn=cmd_build_info)

    s = sub.add_parser(
        "build",
        help="镜像构建冻结:status / freeze(关自动触发 + 等在途构建 + 确认成功)/ thaw;与 x3-svr-deploy 共用记录",
    )
    s.add_argument("action", choices=("status", "freeze", "thaw"))
    s.add_argument("--env", required=True, choices=["dev", "beta", "gold"])
    s.add_argument("--tag", default="master", help="镜像 tag(当前只有 master 接入)")
    s.add_argument("--wait-timeout", type=int, default=BG.WAIT_TIMEOUT, help="freeze 等在途构建的最长秒数")
    s.add_argument("--export-wait", choices=("yes", "no"),
                   help="freeze 遇到 master 导表在跑:yes 等 / no 不等(不给:终端里问,默认等)")
    s.add_argument("--apply", action="store_true")
    s.add_argument("--force", action="store_true", help="jolt 不通时越过冻结前的导表检查(须人工确认)")
    s.add_argument("--force-reason", default="", help="越过门禁的理由(必填)")
    s.set_defaults(fn=cmd_build)

    s = sub.add_parser(
        "task-log", help="拉 kadmin workflow 任务执行日志(release 核验/构建溯源,免钉钉)"
    )
    s.add_argument(
        "--history-id",
        type=int,
        required=True,
        help="workflowExecuteHistoryId(release/build-info 输出里有)",
    )
    s.add_argument("--task-index", type=int, default=0, help="第几个 task(默认 0)")
    s.add_argument("--grep", help="正则过滤日志行")
    s.add_argument(
        "--timeout",
        type=int,
        default=150,
        help="ws 读取秒数上限(构建日志大,完整推完实测约 72s,默认 150)",
    )
    s.add_argument("--width", type=int, default=300, help="单行截断宽度")
    s.set_defaults(fn=cmd_task_log)

    s = sub.add_parser(
        "refresh-kadmin-token",
        help="拉起专用 profile 的 Edge/Chrome 自动续 kadmin web token 写入 .env(首次需登录一次 Google)",
    )
    s.add_argument("--timeout", type=int, default=300, help="等待登录/取 token 的秒数上限(默认 300)")
    s.set_defaults(fn=cmd_refresh_kadmin_token)

    args = p.parse_args()
    try:
        args.fn(args)
    except RuntimeError as e:
        print(f"[FATAL] {e}")
        sys.exit(FATAL_EXIT)


if __name__ == "__main__":
    main()
