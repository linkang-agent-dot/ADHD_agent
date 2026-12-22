"""X3 正式 DLC 构建（触发词：开始打正式dlc）。

⚠️ 分支口径（2026-08-21 用户定稿，取代此前的 master/dev_merge_mj 双分支制）：
  **dev_merge_mj 已合入主分支，不再存在分支差异**。打正式 dlc 只用 `master`。
  2026-11-03 起 x3-project 的 qa 分支下线（先只读冻结、两周后删除），从 qa 打会拿到冻结时的旧内容，脚本直接拒绝。
  （历史口径：2026-07-24~2026-08-13 走 master + dev_merge_mj 双分支，master 于 08-13 停更。）

  注意：entrance 侧分组口径**没有跟着变**——现网仍分 default（老包线，冻结）与 0.10.*，
  发布时仍只刷 0.10.* + mj 备注条目（update-dlc.js --branch dev_merge_mj，那是 entrance
  分组键，不再等于 git 分支名）。构建分支与 entrance 分组已解耦，别混为一谈。

每个构建完成后从 consoleText 提取 versionCode / 完整版本号 / HEAD is now at（revision 候选），
输出汇总表直接对接后续发布流程（entrance 更新 → 发布表登记 → 钉钉）。

用法：
  python build-dlc.py                     # 默认 master 分支，双平台
  python build-dlc.py --env dev           # 覆盖 env_build（默认 gold）
"""

import argparse
import getpass
import os
import re
import sys
import time

import requests
from requests.auth import HTTPBasicAuth

_reconf = getattr(sys.stdout, "reconfigure", None)
if callable(_reconf):
    _reconf(encoding="utf-8")


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotenv_util import load_config, load_dotenv  # noqa: E402

load_dotenv()
CONFIG = load_config()


def _res_bundle_auth():
    """res_bundle 机（110.29）的账号密码。内网团队共用，标准值在 config.json
    的 jenkins.res_bundle.auth（格式 "user / pass"）；.env 的 X3_DLC_JENKINS_* 仅本机覆盖。
    ⚠️ 整包机（78.75）凭据不同，见 config.json 的 jenkins.full_package.auth，别混用。"""
    raw = str((CONFIG.get("jenkins", {}).get("res_bundle", {})).get("auth", ""))
    user, _, pwd = raw.partition("/")
    return user.strip(), pwd.strip()


_CFG_USER, _CFG_PASS = _res_bundle_auth()
BASE = os.environ.get(
    "X3_DLC_JENKINS_URL",
    CONFIG.get("jenkins", {}).get("res_bundle", {}).get("url")
    or "http://172.20.110.29:8080",
)
JENKINS_USER = os.environ.get("X3_DLC_JENKINS_USER") or _CFG_USER or "admin"
JENKINS_PASS = os.environ.get("X3_DLC_JENKINS_PASS") or _CFG_PASS
JOBS = {"android": "x3_android_res_bundle", "ios": "x3_ios_res_bundle"}
BRANCH_ORDER = [
    "master"
]  # 2026-11-03 qa 分支下线，正式 DLC 只从 master 打（10/29 起实际已全部用 master）
POLL_SEC = 30
BUILD_TIMEOUT_SEC = 60 * 60  # 单分支双平台最长等 1 小时

# POST 需要 CSRF crumb，且 crumb 与 session cookie 绑定 → 必须用 Session（2026-07-24 403 实证）
SESSION = requests.Session()
if JENKINS_PASS:
    SESSION.auth = HTTPBasicAuth(JENKINS_USER, JENKINS_PASS)


def _need_auth():
    """直连 Jenkins 需要密码。标准值在 config.json 的 jenkins.res_bundle.auth，正常不会触发这里；
    只有 config 被改坏/清空时才报。调用点只有两处，都在产生副作用之前：
    main() 入口（默认模式要等结果，必然直连轮询）与 _crumb()（jolt 不可用退回直连触发）。"""
    if not JENKINS_PASS:
        raise SystemExit(
            "Jenkins 密码未配置：标准值应在 qa/x3-dlc-update/config.json 的 "
            "jenkins.res_bundle.auth（格式 \"user / pass\"）；本机要覆盖则在 .env 填 "
            "X3_DLC_JENKINS_USER / X3_DLC_JENKINS_PASS（照 .env.example 抄）。"
        )


def _crumb():
    _need_auth()
    r = SESSION.get(f"{BASE}/crumbIssuer/api/json", timeout=10)
    if r.status_code == 200:
        d = r.json()
        return {d["crumbRequestField"]: d["crumb"]}
    return {}


def _get_with_retry(url, timeout, tries=5):
    """Jenkins 长轮询期间会偶发 RemoteDisconnected/瞬时 5xx（2026-07-27 实证：
    监控线程因一次断连整体崩溃）。只读请求一律重试，不让瞬时网络错误打断构建监控。"""
    last = None
    for i in range(tries):
        try:
            r = SESSION.get(url, timeout=timeout)
            r.raise_for_status()
            return r
        except Exception as ex:
            last = ex
            time.sleep(min(30, 3 * (i + 1)))
    raise last


def get_json(path):
    return _get_with_retry(BASE + path, 60).json()


def console(job, num):
    return _get_with_retry(f"{BASE}/job/{job}/{num}/consoleText", 90).text


# --- jolt 后端（2026-09-09 上线的 mode=grep 取证通道）------------------------
#
# 直连 consoleText 把整份日志拉进内存跑正则，而 DLC 日志能有多大是不可预测的：
# #921 只有 2.06MB/2 万行，#928 是 55MB/56 万行——后者实测 extract_evidence 内存峰值
# 220MB，collect() 并发盯 4 个构建就是 ~880MB。走 jolt grep 后服务端流式单遍扫描、
# 只回命中行，客户端内存降到几十 KB，且整条链路不需要 Jenkins 凭据。
JOLT_URL = os.environ.get("JOLT_SERVER_URL", "http://172.20.110.33:8901")
_JOLT_CACHE = {}


def _jolt_session():
    """探测 jolt 是否可用；不可达返回 None，调用方一律退回直连（不抛异常）。"""
    if "sess" in _JOLT_CACHE:
        return _JOLT_CACHE["sess"]
    try:
        login = (
            os.environ.get("USERNAME")
            or os.environ.get("USER")
            or os.environ.get("LOGNAME")
            or getpass.getuser()
        )
    except Exception:
        login = ""
    try:
        r = requests.post(
            f"{JOLT_URL}/api/login", json={"login_name": login}, timeout=3
        )
        sess = {"login_name": login} if r.status_code == 200 else None
    except Exception:
        sess = None
    _JOLT_CACHE["sess"] = sess
    return sess


def _jolt_get(path, params, timeout=120):
    """GET jolt 观测端点，返回 (data, err)。任何异常都转成 err，不打断构建流程。"""
    try:
        r = requests.get(f"{JOLT_URL}{path}", params=params, timeout=timeout)
    except Exception as ex:
        return None, f"jolt 请求失败: {ex}"
    if r.status_code != 200:
        try:
            return None, r.json().get("error", r.text[:200])
        except Exception:
            return None, r.text[:200]
    return r.json(), None


# jolt grep 的子串锚点 → 与 _parse_evidence 的正则一一对应。
# grep 是**子串**匹配、大小写敏感，命中集必然比正则宽（实测 #928 的 "manifest/" 回 16 条，
# 正则只认其中 12 条，多出来的是 manifest/assetbundles_size/ 这类），所以拿回行后
# 必须照旧跑正则过滤——命中条数本身不能当结果用。
_A_VC = "GetVersionCode versionCode:"
_A_CONTENT = "A  (bin)  content/"
_GREP_ANCHORS = [
    _A_VC,
    "Save full version to ",
    "HEAD is now at ",
    "append build info ",
    "manifest/",
    _A_CONTENT,
]

# 每个锚点最多回多少条。content 行数可能上百（#887 实为 48），撞上限时计数只是下界，
# 但它不参与 judge 四判据，标注出来即可，不值得为它退回直连拉整份日志。
_GREP_LIMIT = 100


def _evidence_via_jolt(job, num):
    """用 jolt grep 取回含取证标记的行，返回 (拼接文本, content是否撞上限)。
    jolt 不可用 / 旧版 / 窗口不足以覆盖 versionCode 时返回 None，调用方退回直连。"""
    if not _jolt_session():
        return None
    # versionCode 恒在日志**最前部**（#921 第 6444/20132 行、#928 第 6636/563818 行），
    # 而 window 是从尾部往前扫的 —— 对 DLC 取证，window 实际是「要不要扫全文」的开关。
    # 60MB 覆盖当前最大样本(55MB)，不够再升到上限 100MB。
    for window_mb in (60, 100):
        d, err = _jolt_get(
            "/api/build_log",
            {
                "job_name": job,
                "build": num,
                "mode": "grep",
                "q": _GREP_ANCHORS,
                "context": 0,
                "limit": _GREP_LIMIT,
                "window_mb": window_mb,
            },
        )
        # 旧版 jolt 不认识 mode=grep 会**静默降级**成 errors 模式并照回 200，
        # 回显的 mode 是唯一可靠判据；不判它就会拿错误行去解析出错误的取证结论。
        if d is None or err or d.get("mode") != "grep":
            return None
        matches = d.get("matches") or {}
        hit_vc = matches.get(_A_VC)
        # truncated=true 表示只扫了尾部窗口。此时 versionCode 零命中是「没扫到」，
        # 不是「没产出」——直接交给 judge 会误判成 FAKE_SUCCESS 拦下正常发布，必须升窗重试。
        if not hit_vc and d.get("truncated"):
            continue
        lines = []
        for anchor in _GREP_ANCHORS:
            lines.extend(m.get("line", "") for m in (matches.get(anchor) or []))
        return "\n".join(lines), len(matches.get(_A_CONTENT) or []) >= _GREP_LIMIT
    return None


def trigger(job, params):
    """触发构建，返回 queue_url（完整 URL，两条路同构）。

    jolt 优先：不必揣 Jenkins 凭据，且构建完成 jolt 会给触发人发钉钉。
    jolt 不可用时退回直连 buildWithParameters（需 CSRF crumb + 凭据）。"""
    sess = _jolt_session()
    if sess:
        try:
            r = requests.post(
                f"{JOLT_URL}/api/trigger",
                json={
                    "job_name": job,
                    "params": params,
                    "login_name": sess["login_name"],
                },
                timeout=60,
            )
            if r.status_code == 200:
                qurl = (r.json() or {}).get("queue_url")
                if qurl:
                    return qurl
            print(
                f"  [WARN] jolt 触发 {job} 回 HTTP {r.status_code}，退回直连",
                flush=True,
            )
        except Exception as ex:
            print(
                f"  [WARN] jolt 触发 {job} 失败（{str(ex)[:80]}），退回直连", flush=True
            )

    r = SESSION.post(
        f"{BASE}/job/{job}/buildWithParameters",
        headers=_crumb(),
        params=params,
        timeout=30,
    )
    if r.status_code not in (200, 201):
        raise RuntimeError(f"{job} 触发失败 HTTP {r.status_code}: {r.text[:150]}")
    loc = r.headers.get("Location", "")
    m = re.search(r"(/queue/item/\d+/)", loc)
    if not m:
        raise RuntimeError(f"{job} 触发后无 queue Location: {loc}")
    # 拼成完整 URL：/api/queue 按 host 匹配实例，110.29 是已配置实例，
    # 所以直连触发的 queue_url 照样能交给 jolt 查（顺带获得它的 24 小时记忆）。
    return BASE + m.group(1)


def find_build_by_params(job, params, since_ts, tries=3):
    """queue 记录过期后的兜底：按 job 的 builds 列表 + 触发参数 + 时间窗定位构建号。
    Jenkins 出队几分钟后就删 queue/item 记录，此时轮询会 404，但构建本身照跑
    （2026-08-21 / 08-24 iOS 连续两轮踩到，只能事后手工补查）。

    ⚠️ 2026-09-09 起这只是**直连退路**的兜底：jolt 可用时 wait_queue 走 /api/queue，
    它有 24 小时 queue_url→构建号记忆，比这里精确。本函数靠「参数+时间窗」猜，
    相同参数重打（假成功后重打就是）时可能认错构建，能不用就别用。"""
    for _ in range(tries):
        data = get_json(
            f"/job/{job}/api/json?tree=builds[number,timestamp,"
            f"actions[parameters[name,value]]]{{0,15}}"
        )
        for b in data.get("builds", []):
            if b.get("timestamp", 0) < (since_ts - 120) * 1000:
                continue
            got = {}
            for a in b.get("actions", []):
                for p in a.get("parameters", []) or []:
                    got[p["name"]] = str(p.get("value"))
            if all(got.get(k) == str(v) for k, v in params.items()):
                return b["number"]
        time.sleep(20)
    return None


def wait_queue(queue_url, timeout=2 * 60 * 60, job=None, params=None, since_ts=None):
    """等排队项分配到构建号。打包机被别的 job 占用时排队可长达小时级
    （2026-07-27 实证：iOS res_bundle 被 x3-ios 整包 block 排队 >10min），超时给足 2h 并打印排队原因。

    优先走 jolt 的 /api/queue：它自带 24 小时 queue_url→构建号记忆，Jenkins 出队后删掉
    队列记录也能召回（回 state=started + from_memory=true）——那正是 08-21/08-24 连踩两轮、
    此前只能靠 find_build_by_params 按「参数+时间窗」猜的坑，而相同参数重打时那个猜法会认错构建。
    jolt 不可用才退回直连轮询 + find_build_by_params 兜底。"""
    deadline = time.time() + timeout
    last_why = None
    use_jolt = bool(_jolt_session())
    while time.time() < deadline:
        if use_jolt:
            d, err = _jolt_get("/api/queue", {"queue_url": queue_url}, timeout=30)
            if d is not None:
                state = d.get("state")
                if state == "started":
                    num = d.get("build_number")
                    if d.get("from_memory"):
                        print(
                            f"    Jenkins 已删队列记录，jolt 记忆召回 → #{num}",
                            flush=True,
                        )
                    return num
                if state == "cancelled":
                    raise RuntimeError("排队被取消")
                why = d.get("why")
                if why and why != last_why:
                    print(f"    排队中: {why}", flush=True)
                    last_why = why
                time.sleep(20)
                continue
            # 观测通道坏了不该拖垮构建流程，本轮起改走直连，不 raise
            print(f"    [WARN] jolt queue 查询失败（{err}），改走直连", flush=True)
            use_jolt = False

        try:
            q = _get_with_retry(queue_url.rstrip("/") + "/api/json", 60).json()
        except Exception as ex:
            if "404" in str(ex) and job and params and since_ts:
                num = find_build_by_params(job, params, since_ts)
                if num:
                    print(f"    queue 记录已过期(404)，按参数定位到 #{num}")
                    return num
            print(f"    [WARN] queue 查询失败，向上抛出：{str(ex)[:100]}", flush=True)
            raise
        ex_ = q.get("executable")
        if ex_ and ex_.get("number"):
            return ex_["number"]
        if q.get("cancelled"):
            raise RuntimeError("排队被取消")
        why = q.get("why")
        if why and why != last_why:
            print(f"    排队中: {why}")
            last_why = why
        time.sleep(20)
    raise RuntimeError(f"排队超时未分配构建号（>{timeout}s），最后原因: {last_why}")


def wait_build(job, num, timeout=BUILD_TIMEOUT_SEC):
    deadline = time.time() + timeout
    while time.time() < deadline:
        b = get_json(f"/job/{job}/{num}/api/json?tree=result,building")
        if not b.get("building") and b.get("result"):
            return b["result"]
        time.sleep(POLL_SEC)
    raise RuntimeError(f"{job} #{num} 构建超时（>{timeout}s）")


def extract_evidence(job, num):
    """取证。jolt grep 优先（只回命中行），不可用时退回直连拉整份 consoleText。

    两条路跑的是同一套正则，结论必须一致——2026-09-09 对 #928 双路实测：
    versionCode=4453 / build_info=0.10.4453.4453 / svn_manifests 含 4453，judge 均为 SUCCESS。"""
    got = _evidence_via_jolt(job, num)
    if got is not None:
        txt, content_capped = got
        source = "jolt"
    else:
        txt, content_capped, source = console(job, num), False, "direct"
    ev = _parse_evidence(txt)
    ev["evidence_source"] = source
    if content_capped:
        # 撞了 grep 的每 q 上限，content_files 只是下界。它不参与 judge 四判据，
        # 如实标注即可，不值得为它退回直连拉整份日志。
        ev["content_capped"] = True
    return ev


def _ev_brief(ev):
    """证据摘要串。content 撞 grep 每 q 上限时带 + 号，表示这个数只是下界。"""
    c = f"{ev['content_files']}{'+' if ev.get('content_capped') else ''}"
    return (
        f"versionCode={ev['versionCode']} full={ev['full']} build_info={ev['build_info']} "
        f"svn_manifests={ev['svn_manifests']} content={c} via={ev.get('evidence_source', '?')}"
    )


def _parse_evidence(txt):
    """从日志文本提取证据。txt 可以是整份 consoleText，也可以是 jolt grep 的命中行拼接。"""
    mv = re.search(r"GetVersionCode versionCode:(\d+)", txt)
    fv = re.search(r"Save full version to [^,]+, version = ([\d.]+)", txt)
    heads = list(dict.fromkeys(re.findall(r"HEAD is now at ([0-9a-f]{7,40})", txt)))
    # 真正落地的证据（2026-07-27 iOS mj #548 实证）：
    #   build_info = job 末尾 `append build info <ver> <time> <branch>`，是真正写进 DLC 的版本戳
    #   svn_manifests = 上传到 patch SVN 的 manifest/<版本号>，没有它就等于 CDN 上没这个 DLC
    #   content_files = 本次上传的 content 资源数
    bi = re.findall(r"append build info ([\d.]+) [\d\-: ]+ (\S+)", txt)
    return {
        "versionCode": mv.group(1) if mv else None,
        "full": fv.group(1) if fv else None,
        "heads": heads,
        "build_info": bi[-1][0] if bi else None,
        "build_info_branch": bi[-1][1] if bi else None,
        "svn_manifests": sorted(
            set(re.findall(r"manifest/(?:main|ondemand|hotfix)/(\d+)", txt))
        ),
        # 只数 SVN 的 `A  (bin)  content/...` 新增行。2026-08-21 实证：宽匹配 content/xx/hash 会把
        # 紧随其后的中文「正在增加 (二进制) content/...」行再数一遍，结果恰好翻倍（#887 报 96、实为 48）。
        "content_files": len(
            re.findall(r"A  \(bin\)  content/[0-9a-f]{2}/[0-9a-f]{32}", txt)
        ),
    }


def judge(branch, res, ev):
    """假成功识别（Jenkins result=SUCCESS 完全不可信，2026-07-27 两次实证）。
    #828：编译错误被 job 吞掉 → 无 versionCode。
    #548：versionCode=3682 但 `append build info` 落的是上一个构建的 0.9.3681、
          SVN 只传了 manifest/3681、content=0 —— 即 DLC 3682 根本没产出，CDN 上不存在。
    真成功必须四条同时满足：result=SUCCESS + 有 versionCode + build_info 版本与 versionCode 一致
    + SVN 上传了 manifest/<versionCode>。"""
    if res != "SUCCESS":
        return res
    prefix = BRANCH_VER_PREFIX.get(branch)
    vc, full, bi = ev.get("versionCode"), ev.get("full"), ev.get("build_info")
    if not vc or not full:
        return "FAKE_SUCCESS(无versionCode，疑编译失败被job吞掉)"
    if prefix and not full.startswith(prefix):
        return f"FAKE_SUCCESS(版本{full}与分支线{prefix}x不符，疑工作区残留)"
    if bi and vc and not bi.endswith(f".{vc}"):
        return f"FAKE_SUCCESS(build info落的是{bi}，与versionCode {vc}不一致，疑沿用上个构建的残留)"
    if vc and vc not in (ev.get("svn_manifests") or []):
        return f"FAKE_SUCCESS(SVN未上传manifest/{vc}，DLC实际没产出，CDN上不存在该版本)"
    return "SUCCESS"


# 分支 → 版本号前缀，用于假成功识别。
# 2026-09-01 实证修正：master 已切到 0.10 线（x3_ios_res_bundle #590 = 0.10.3777，
# build_info 0.10.3777.3777 branch=master），旧值 "0.9." 会把正常构建误判成 FAKE_SUCCESS。
# qa = 0.10.（2026-08-21 实证：安卓 #887 → 0.10.4352.4352、iOS #577 → 0.10.3754.3754，build_info_branch=qa）。
# 表里没有的分支 prefix=None → judge() 跳过前缀判据，其余三条判据照常生效。
BRANCH_VER_PREFIX = {"master": "0.10.", "qa": "0.10."}


def run_one(plat, job, branch, env_build):
    """触发一个构建并等到完成，返回取证结果。

    ⚠️ 假成功识别（2026-07-27 #828 实证）：Jenkins result=SUCCESS 不可信——
    job 的 shell 不拦 Unity 编译错误，工作区残留上一分支的 auto-gen 文件
    （HotFixLogicMain.cs 等）时会 95 秒"成功"并把残留版本信息 sync 进 patch SVN。
    判定必须同时满足：result=SUCCESS + console 有 versionCode + 完整版本号前缀与分支线匹配。"""
    params = {"branch": branch, "env_build": env_build, "channel": "default"}
    if plat == "ios":
        params["codesign"] = "dist" if env_build == "gold" else "adhoc"
    ts = time.time()
    qp = trigger(job, params)
    print(f"  [{plat}/{branch}] 已触发 {job}: {params}", flush=True)
    # 三参必须与 collect() 一致：jolt 不可用**且** Jenkins 已删 queue 记录时，
    # 靠它们退回 find_build_by_params 召回；少传就只能直接 raise。
    num = wait_queue(qp, job=job, params=params, since_ts=ts)
    print(f"  [{plat}/{branch}] {job} → #{num}", flush=True)
    res = wait_build(job, num)
    ev = extract_evidence(job, num)
    res = judge(branch, res, ev)
    mark = "✓" if res == "SUCCESS" else "✗"
    print(
        f"  [{plat}/{branch}] [{mark}] #{num} {res} {_ev_brief(ev)} heads={ev['heads'][:3]}",
        flush=True,
    )
    return {"job": job, "num": num, "result": res, **ev}


def queue_all(branches, env_build):
    """一次把所有分支×平台按顺序点进 Jenkins 队列（2026-07-27 用户定稿的正确姿势）。

    Jenkins 同一 job 内的构建天然串行排队（FIFO），所以先入队的先打，
    **不需要脚本常驻监控**——脚本挂了/会话结束都不影响后续构建。
    参数不同的排队项不会被 Jenkins 合并（branch 不同），不存在被吞的风险。
    返回 {(branch, plat): (queue_path, params, 触发时间戳)} —— 后两项供 queue 404 时按参数兜底定位。"""
    queued = {}
    for branch in branches:  # 顺序即队列顺序
        for plat, job in JOBS.items():
            params = {"branch": branch, "env_build": env_build, "channel": "default"}
            if plat == "ios":
                params["codesign"] = "dist" if env_build == "gold" else "adhoc"
            ts = time.time()
            qp = trigger(job, params)
            queued[(branch, plat)] = (qp, params, ts)
            print(f"  已入队 [{plat}/{branch}] {job}: {qp}", flush=True)
    return queued


def collect(queued, summary):
    """并发盯所有构建：谁先结束谁先取证、失败立即打印。中断也无妨——构建仍在 Jenkins 上进行，
    事后直接查 Jenkins 即可补取版本号/revision。

    ⚠️ 2026-08-25 实证教训（必须并发，不能串行）：旧实现按入队顺序 `for ... wait_build(...)`，
    安卓不结束就根本不去查 iOS。当天 iOS #579 在 9 分钟时就因工作区过期编译失败（假成功）挂掉，
    脚本却还在傻等跑了 15 分钟仍未结束的安卓 #895，直到用户主动来问才发现——
    等于"监控"只覆盖了队列里的第一个构建。"""
    live = {}
    for (branch, plat), (qp, params, ts) in queued.items():
        job = JOBS[plat]
        try:
            num = wait_queue(qp, job=job, params=params, since_ts=ts)
            print(f"  [{plat}/{branch}] {job} → #{num}", flush=True)
            live[(branch, plat)] = (job, num)
        except Exception as ex:
            print(
                f"  [{plat}/{branch}] 排队定位失败（构建本身不受影响，可事后补查）: {str(ex)[:150]}",
                flush=True,
            )

    deadline = time.time() + BUILD_TIMEOUT_SEC
    while live and time.time() < deadline:
        for key in list(live):
            branch, plat = key
            job, num = live[key]
            try:
                b = get_json(f"/job/{job}/{num}/api/json?tree=result,building")
            except Exception as ex:
                print(
                    f"    [WARN] 轮询 {job} #{num} 瞬时错误（下轮重试）：{str(ex)[:100]}",
                    flush=True,
                )
                continue  # 瞬时错误下轮再看，不影响其它平台
            if b.get("building") or not b.get("result"):
                continue
            ev = extract_evidence(job, num)
            res = judge(branch, b["result"], ev)
            summary.setdefault(branch, {})[plat] = {
                "job": job,
                "num": num,
                "result": res,
                **ev,
            }
            mark = "✓" if res == "SUCCESS" else "✗"
            print(
                f"  [{plat}/{branch}] [{mark}] #{num} {res} {_ev_brief(ev)}", flush=True
            )
            del live[key]
        if live:
            time.sleep(POLL_SEC)

    for branch, plat in live:
        print(f"  [{plat}/{branch}] 等待超时，构建仍在进行，可事后补查", flush=True)


def main():
    ap = argparse.ArgumentParser(
        description="X3 正式 DLC 构建（全部入队，Jenkins 按序自动跑）"
    )
    ap.add_argument(
        "--branches",
        default=",".join(BRANCH_ORDER),
        help="只支持 master（qa 分支 2026-11-03 下线冻结）",
    )
    ap.add_argument("--env", default="gold", help="env_build，默认 gold")
    ap.add_argument(
        "--no-wait",
        action="store_true",
        help="只入队就返回，不等结果（构建仍会按序跑完，事后查 Jenkins 取版本号即可）",
    )
    args = ap.parse_args()
    branches = [b.strip() for b in args.branches.split(",") if b.strip()]
    invalid = [b for b in branches if b != "master"]
    if not branches or invalid:
        ap.error("正式 DLC 构建分支仅支持 master（qa 已于 2026-11-03 下线冻结）；无效值：%s" % ",".join(invalid or ["(空)"]))
    # 等结果必然要直连轮询 Jenkins：先校验凭据再入队，避免构建已排队才因缺密码中断监控
    if not args.no_wait:
        _need_auth()

    print(f"入队顺序：{' → '.join(branches)}（每分支双平台，env_build={args.env}）")
    queued = queue_all(branches, args.env)
    if args.no_wait:
        print("\n已全部入队。Jenkins 会按队列顺序自动构建，无需保持本进程。")
        return

    summary = {}
    collect(queued, summary)

    print("\n===== 构建汇总（对接发布流程） =====")
    fails, missing = 0, []
    for branch in branches:
        for plat in JOBS:
            r = summary.get(branch, {}).get(plat)
            if not r:
                missing.append(f"{branch}/{plat}")
                continue
            ok = r["result"] == "SUCCESS"
            fails += 0 if ok else 1
            print(
                f"  {branch} / {plat}: {r['full'] or '?'} (versionCode={r['versionCode']}) "
                f"{r['job']} #{r['num']} {r['result']} heads={r['heads'][:3]}"
            )
    if missing:
        print("  未执行:", missing)
    if fails or missing:
        print("\n⚠️ 存在失败/未执行构建，如实处理，勿继续发布流程")
        sys.exit(1)
    print("\n全部成功。下一步：把上面版本号填入发布表最新行 → 走 entrance 更新流程。")


if __name__ == "__main__":
    main()
