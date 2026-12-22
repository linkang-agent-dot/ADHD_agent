#!/usr/bin/env python3
"""X3 Jenkins 构建触发、状态查询与 OTA 真实 APK 直链解析。"""

import argparse
import base64
import collections
import json
import os
import pathlib
import re
import sys
import time
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests
from requests.auth import HTTPBasicAuth

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

JENKINS_URL = "http://172.20.110.29:8080"
JENKINS_USER = "admin"
JENKINS_PASSWORD = "Adminpwd99"
OTA_BASE_URL = "https://ota.tap4fun.com"
MIN_APK_BYTES = 100 * 1024 * 1024  # 100 MiB

AUTH = HTTPBasicAuth(JENKINS_USER, JENKINS_PASSWORD)

# x3-apk-mono 等构建任务支持的全部命名参数（向后兼容旧参数）
KNOWN_TRIGGER_PARAMS = [
    "branch",
    "publish",
    "env_build",
    "codesign",
    "channel",
    "sid",
    "code_branch",
    "sync_dlc",
    "BuildMethod",
    # x3-apk-mono 真实参数
    "build_type",
    "developmentBuild",
    "uwa_enabled",
    "sync_dlc_to_svn",
    "deepProfiling",
    "minPatchVersion",
    "fb_index",
    "dlc_svn",
    "keepBuildPatchVersion",
    "skipExport",
    "skipBuild",
    "enableSlimPackage",
]


def _get_crumb(session):
    r = session.get(f"{JENKINS_URL}/crumbIssuer/api/json", timeout=10)
    if r.status_code == 200:
        d = r.json()
        return {d["crumbRequestField"]: d["crumb"]}
    return {}


def get_job_params(job):
    """只读查询 Jenkins job 的参数定义列表。"""
    tree = "property[parameterDefinitions[name,type,defaultParameterValue[value],choices,description]]"
    url = f"{JENKINS_URL}/job/{job}/api/json?tree={tree}"
    r = requests.get(url, auth=AUTH, timeout=15)
    r.raise_for_status()
    data = r.json()
    for prop in data.get("property", []):
        pds = prop.get("parameterDefinitions")
        if pds is not None:
            return pds
    return []


def get_console_tail(job, build_number, max_bytes=131072):
    """读取构建控制台最后 max_bytes（默认 128KB），避免 40MB+ 全量日志占内存。"""
    url = f"{JENKINS_URL}/job/{job}/{build_number}/consoleText"
    # 优先探测总长度，利用 progressiveText?start=offset 只取尾部
    try:
        rh = requests.head(url, auth=AUTH, timeout=15)
        cl = int(rh.headers.get("Content-Length", "0") or "0")
        if cl > 0:
            start = max(0, cl - max_bytes)
            rp = requests.get(
                f"{JENKINS_URL}/job/{job}/{build_number}/logText/progressiveText",
                params={"start": start},
                auth=AUTH,
                timeout=30,
            )
            if rp.status_code == 200 and rp.text:
                return rp.text[-max_bytes:]
    except Exception:
        pass

    # 兜底：流式读取，仅保留最后 max_bytes 字节的滑动窗口
    buf = collections.deque()
    buf_len = 0
    with requests.get(url, auth=AUTH, stream=True, timeout=60) as r:
        r.raise_for_status()
        for chunk in r.iter_content(chunk_size=32768):
            if not chunk:
                continue
            buf.append(chunk)
            buf_len += len(chunk)
            while buf_len - len(buf[0]) >= max_bytes:
                buf_len -= len(buf.popleft())
    raw = b"".join(buf)
    if len(raw) > max_bytes:
        raw = raw[-max_bytes:]
    return raw.decode("utf-8", errors="replace")


def _load_ota_token(explicit_token="", token_file=""):
    """按优先级加载 OTA Authorization token（绝不打印 token 内容）。"""
    if explicit_token and explicit_token.strip():
        return explicit_token.strip(), "cli"
    env_tok = os.environ.get("OTA_TOKEN", "").strip()
    if env_tok:
        return env_tok, "env:OTA_TOKEN"

    candidates = []
    if token_file:
        candidates.append(pathlib.Path(token_file).expanduser())
    candidates.extend([
        pathlib.Path("~/.ota-token").expanduser(),
        pathlib.Path("~/.ota-credentials.json").expanduser(),
    ])
    for p in candidates:
        if not p.is_file():
            continue
        try:
            raw = p.read_text(encoding="utf-8").strip()
            if not raw:
                continue
            if raw.startswith("{"):
                obj = json.loads(raw)
                for k in ("token", "authorization", "Authorization"):
                    val = str(obj.get(k, "") or "").strip()
                    if val:
                        return val, str(p)
            else:
                return raw.splitlines()[0].strip(), str(p)
        except Exception:
            continue
    return "", ""


def _parse_ota_from_console(tail_text):
    """从最后 128KB 日志中提取 OTA installUrl、productId 与发布文件名。"""
    install_url = None
    product_id = None

    # curl 进度条常与返回 JSON 混在同一行，如: 10{"info":{"installUrl":"...","productId":78441},"success":true}3
    m = re.search(
        r'\{"info":\{"installUrl":"(https?://[^"]+)","productId":(\d+)\},"success":true\}',
        tail_text,
    )
    if m:
        install_url = m.group(1)
        product_id = int(m.group(2))
    else:
        # 宽松匹配，兼容键序变动
        m_url = re.search(r'"installUrl"\s*:\s*"(https?://ota\.tap4fun\.com/[^"]+)"', tail_text)
        m_pid = re.search(r'"productId"\s*:\s*(\d+)', tail_text)
        if m_url:
            install_url = m_url.group(1)
        if m_pid:
            product_id = int(m_pid.group(1))

    apk_file_path = None
    apk_file_name = None
    version = None
    m_pub = re.search(r"Publish file '([^']+\.apk)' to OTA", tail_text)
    if m_pub:
        apk_file_path = m_pub.group(1)
        apk_file_name = apk_file_path.rsplit("/", 1)[-1]
        m_ver = re.search(r"(\d+\.\d+\.\d+\.\d+)", apk_file_name)
        if m_ver:
            version = m_ver.group(1)

    game_id = None
    code = None
    if install_url:
        parsed = urlparse(install_url)
        m_path = re.match(r"^/download/([^/]+)/([^/?#]+)", parsed.path)
        if m_path:
            game_id = m_path.group(1)
            code = m_path.group(2)
            if product_id is None:
                try:
                    decoded = base64.b64decode(code).decode("utf-8").strip()
                    if decoded.isdigit():
                        product_id = int(decoded)
                except Exception:
                    pass

    return {
        "installUrl": install_url,
        "productId": product_id,
        "gameId": game_id,
        "code": code,
        "apkFileName": apk_file_name,
        "version": version,
    }


def verify_apk_url_head(apk_url, min_bytes=MIN_APK_BYTES, timeout=20):
    """只做 HTTP HEAD（若 405 则 Range: bytes=0-0）校验真实 APK 直链可达与大小，绝不下载整包。"""
    out = {
        "finalUrl": apk_url,
        "status": None,
        "contentLength": None,
        "contentType": None,
        "headOk": False,
        "error": None,
    }
    try:
        r = requests.head(apk_url, allow_redirects=True, timeout=timeout)
        out["finalUrl"] = r.url
        out["status"] = r.status_code
        out["contentType"] = r.headers.get("Content-Type")
        cl = r.headers.get("Content-Length")
        if cl and str(cl).isdigit():
            out["contentLength"] = int(cl)

        if r.status_code == 405 or (r.status_code == 200 and out["contentLength"] is None):
            # 某些对象存储禁用 HEAD，仅探测 1 字节
            rg = requests.get(
                apk_url,
                headers={"Range": "bytes=0-0"},
                allow_redirects=True,
                stream=True,
                timeout=timeout,
            )
            try:
                out["finalUrl"] = rg.url
                out["status"] = rg.status_code
                out["contentType"] = rg.headers.get("Content-Type")
                cr = rg.headers.get("Content-Range", "")
                m_cr = re.search(r"/(\d+)$", cr)
                if m_cr:
                    out["contentLength"] = int(m_cr.group(1))
                elif rg.headers.get("Content-Length", "").isdigit() and rg.status_code == 200:
                    out["contentLength"] = int(rg.headers["Content-Length"])
            finally:
                rg.close()

        if out["status"] in (200, 206) and (out["contentLength"] or 0) >= min_bytes:
            out["headOk"] = True
        else:
            out["error"] = (
                f"HEAD 校验未通过: status={out['status']}, "
                f"contentLength={out['contentLength']} (要求 >= {min_bytes})"
            )
    except Exception as e:
        out["error"] = f"HEAD 请求失败: {e}"
    return out


def resolve_ota(job, build_number, ota_token="", ota_token_file="", skip_head=False):
    """解析 Jenkins 构建对应的 OTA 页面链接与真实可 curl -L 下载的 APK 直链。"""
    tail = get_console_tail(job, build_number, max_bytes=131072)
    parsed = _parse_ota_from_console(tail)

    result = {
        "job": job,
        "build": build_number,
        "jenkinsUrl": f"{JENKINS_URL}/job/{job}/{build_number}",
        "installUrl": parsed["installUrl"],
        "productId": parsed["productId"],
        "gameId": parsed["gameId"],
        "code": parsed["code"],
        "apkFileName": parsed["apkFileName"],
        "version": parsed["version"],
        "otaApiUrl": None,
        "apkUrl": None,
        "ipaSize": None,
        "contentLength": None,
        "headStatus": None,
        "headOk": False,
        "otaResolved": False,
        "otaAuthRequired": False,
        "tokenSource": None,
        "error": None,
    }

    if not result["installUrl"]:
        result["error"] = "未在构建日志最后 128KB 中找到 OTA installUrl（可能未上传 OTA 或构建未成功）"
        return result

    if result["gameId"] and result["code"]:
        api_url = f"{OTA_BASE_URL}/api/product/download?gameId={result['gameId']}&code={result['code']}"
        result["otaApiUrl"] = api_url
    else:
        # 非标准 SPA 链接，尝试直接对 installUrl 做跳转探测
        head_res = verify_apk_url_head(result["installUrl"])
        if head_res["headOk"]:
            result["apkUrl"] = head_res["finalUrl"]
            result["contentLength"] = head_res["contentLength"]
            result["headStatus"] = head_res["status"]
            result["headOk"] = True
            result["otaResolved"] = True
            return result
        result["error"] = f"无法解析 installUrl 路径格式: {result['installUrl']}"
        return result

    tok, tok_src = _load_ota_token(ota_token, ota_token_file)
    result["tokenSource"] = tok_src or None

    req_headers = {"Accept": "application/json"}
    if tok:
        req_headers["Authorization"] = tok

    try:
        r = requests.get(result["otaApiUrl"], headers=req_headers, timeout=20)
        if r.status_code == 403 or (r.headers.get("Content-Type", "").startswith("application/json") and '"errcode":403' in r.text):
            result["otaAuthRequired"] = True
            result["error"] = (
                "OTA API 返回 403 token error：ota.tap4fun.com/api/product/download 需要登录态 Authorization token。"
                "请登录 https://ota.tap4fun.com 后将 token 保存至 ~/.ota-token（或设置环境变量 OTA_TOKEN），"
                "或直接使用 --apk-url 传入真实 APK 直链。"
            )
            return result

        r.raise_for_status()
        payload = r.json()
        if not payload.get("success"):
            err = payload.get("error") or payload.get("errmsg") or str(payload)[:200]
            if "token" in str(err).lower() or payload.get("errcode") in (401, 403):
                result["otaAuthRequired"] = True
            result["error"] = f"OTA API 返回失败: {err}"
            return result

        info = payload.get("info") or {}
        items = info.get("list") or []
        target = None
        pid_str = str(result["productId"]) if result["productId"] is not None else None
        for item in items:
            if pid_str and str(item.get("id")) == pid_str:
                target = item
                break
        if target is None and items:
            target = items[0]

        if not target:
            result["error"] = "OTA API 返回的包列表为空"
            return result

        apk_url = target.get("installUrl") or target.get("downloadUrl") or target.get("apkUrl")
        result["apkUrl"] = apk_url
        if target.get("ipaSize"):
            result["ipaSize"] = int(target["ipaSize"])
        if target.get("ipaName") and not result["apkFileName"]:
            result["apkFileName"] = target["ipaName"]

        if not apk_url:
            result["error"] = "OTA 返回条目中未包含 installUrl"
            return result

        result["otaResolved"] = True
        if not skip_head:
            head_res = verify_apk_url_head(apk_url)
            result["headStatus"] = head_res["status"]
            result["contentLength"] = head_res["contentLength"]
            result["headOk"] = head_res["headOk"]
            if head_res["finalUrl"]:
                result["apkUrl"] = head_res["finalUrl"]
            if not head_res["headOk"]:
                result["error"] = head_res["error"]
    except Exception as e:
        result["error"] = f"调用 OTA API 失败: {e}"

    return result


def trigger_build(job, params=None, as_json=False):
    """触发构建，返回 build_number。"""
    s = requests.Session()
    s.auth = AUTH
    headers = _get_crumb(s)

    if params:
        url = f"{JENKINS_URL}/job/{job}/buildWithParameters"
        r = s.post(url, headers=headers, params=params, timeout=30)
    else:
        url = f"{JENKINS_URL}/job/{job}/build"
        r = s.post(url, headers=headers, timeout=30)

    if r.status_code not in (200, 201):
        print(f"[ERROR] 触发失败 {r.status_code}: {r.text[:300]}")
        sys.exit(1)

    queue_url = r.headers.get("Location", "").rstrip("/")
    if not queue_url:
        print(f"[WARN] 触发成功但未获取队列链接，请到 Jenkins 查看: {JENKINS_URL}/job/{job}/")
        return None

    if not as_json:
        print(f"已加入队列: {queue_url}")
    deadline = time.time() + 300
    while time.time() < deadline:
        time.sleep(5)
        try:
            data = s.get(f"{queue_url}/api/json", timeout=15).json()
            exe = data.get("executable")
            if exe and exe.get("number"):
                num = exe["number"]
                if as_json:
                    print(json.dumps({
                        "job": job,
                        "build": num,
                        "url": f"{JENKINS_URL}/job/{job}/{num}",
                        "params": params or {},
                    }, ensure_ascii=False))
                else:
                    print(f"构建已启动: #{num}")
                    print(f"链接: {JENKINS_URL}/job/{job}/{num}")
                return num
        except Exception:
            pass
    print("[ERROR] 等待超时")
    sys.exit(1)


def check_build(job, build_number):
    """查询构建状态，返回 result 字符串。"""
    url = f"{JENKINS_URL}/job/{job}/{build_number}/api/json"
    data = requests.get(url, auth=AUTH, timeout=10).json()
    result = data.get("result")
    building = data.get("building", False)
    elapsed = (datetime.now(timezone.utc).timestamp() * 1000 - data.get("timestamp", 0)) / 60000
    est = data.get("estimatedDuration", 0) / 60000

    if building:
        print(f"状态: 构建中  已耗时 {elapsed:.0f} 分钟 / 预计 {est:.0f} 分钟")
    elif result == "SUCCESS":
        print(f"状态: 成功  耗时 {data.get('duration', 0) / 60000:.0f} 分钟")
    elif result == "ABORTED":
        print("状态: 已中断")
    else:
        print(f"状态: 失败({result})")
        _print_tail(job, build_number)
    return result


def watch_build(job, build_number, interval=60):
    """轮询直到构建结束。"""
    url = f"{JENKINS_URL}/job/{job}/{build_number}/api/json"
    print(f"[WATCH] {job} #{build_number} 轮询中...", flush=True)
    while True:
        time.sleep(interval)
        try:
            data = requests.get(url, auth=AUTH, timeout=15).json()
            result = data.get("result")
            if result:
                duration = data.get("duration", 0) / 60000
                if result == "SUCCESS":
                    print(f"[RESULT] SUCCESS  耗时 {duration:.0f} 分钟")
                else:
                    print(f"[RESULT] {result}  耗时 {duration:.0f} 分钟")
                    _print_tail(job, build_number)
                print(f"链接: {JENKINS_URL}/job/{job}/{build_number}")
                return result
        except Exception as e:
            print(f"[WARN] {e}", flush=True)


def check_all_status():
    """查询打包机当前占用。"""
    tree = "computer[executors[currentExecutable[fullDisplayName,timestamp,estimatedDuration,url]],oneOffExecutors[currentExecutable[fullDisplayName,timestamp,estimatedDuration,url]]]"
    r = requests.get(f"{JENKINS_URL}/computer/api/json?tree={tree}", auth=AUTH, timeout=10)
    busy = False
    for node in r.json().get("computer", []):
        for e in node.get("executors", []) + node.get("oneOffExecutors", []):
            ce = e.get("currentExecutable")
            if ce:
                busy = True
                name = ce.get("fullDisplayName", "")
                elapsed = (datetime.now(timezone.utc).timestamp() * 1000 - ce.get("timestamp", 0)) / 60000
                est = ce.get("estimatedDuration", 0) / 60000
                print(f"  {name}  已耗时 {elapsed:.0f}分钟 / 预计{est:.0f}分钟")
                print(f"    {ce.get('url', '')}")
    if not busy:
        print("  空闲，当前无任务")

    q = requests.get(f"{JENKINS_URL}/queue/api/json?tree=items[task[name],inQueueSince]", auth=AUTH, timeout=10)
    items = q.json().get("items", [])
    if items:
        print("  队列等待:")
        for item in items:
            task = item.get("task", {}).get("name", "")
            wait = (datetime.now(timezone.utc).timestamp() * 1000 - item.get("inQueueSince", 0)) / 60000
            print(f"    - {task} (等待 {wait:.0f}分钟)")


def _print_tail(job, build_number, lines=40):
    try:
        tail_text = get_console_tail(job, build_number, max_bytes=65536)
        all_lines = tail_text.splitlines()
        tail = all_lines[-lines:] if len(all_lines) > lines else all_lines
        print("--- 末尾日志 ---")
        print("\n".join(tail))
        print("--- END ---")
    except Exception:
        pass


def build_trigger_params(job, args):
    """组装 Jenkins buildWithParameters 参数（兼容老 --sync_dlc 与 x3-apk-mono 全参数）。"""
    params = {}
    for key in KNOWN_TRIGGER_PARAMS:
        val = getattr(args, key, "")
        if val != "" and val is not None:
            params[key] = val

    # 兼容老参数 --sync_dlc -> x3-apk-mono 真实参数 sync_dlc_to_svn
    if job == "x3-apk-mono" and "sync_dlc" in params and "sync_dlc_to_svn" not in params:
        params["sync_dlc_to_svn"] = params.pop("sync_dlc")

    for kv in getattr(args, "extra_params", None) or []:
        if "=" not in kv:
            raise ValueError(f"--param 格式必须为 KEY=VAL: {kv}")
        k, v = kv.split("=", 1)
        params[k.strip()] = v.strip()

    return params


def main():
    parser = argparse.ArgumentParser(description="X3 Jenkins")
    sub = parser.add_subparsers(dest="cmd")

    t = sub.add_parser("trigger", help="触发构建")
    t.add_argument("job")
    for key in KNOWN_TRIGGER_PARAMS:
        t.add_argument(f"--{key}", default="")
    t.add_argument("--param", dest="extra_params", action="append", default=[], help="额外参数 KEY=VAL（可重复）")
    t.add_argument("--json", action="store_true", help="JSON 输出")

    c = sub.add_parser("check", help="查询状态")
    c.add_argument("job")
    c.add_argument("--build", type=int, required=True)

    w = sub.add_parser("watch", help="轮询等结果")
    w.add_argument("job")
    w.add_argument("--build", type=int, required=True)
    w.add_argument("--interval", type=int, default=60)

    o = sub.add_parser("ota", help="解析构建的 OTA 页面链接与真实 APK 下载直链（HTTP HEAD 校验，不下载整包）")
    o.add_argument("job")
    o.add_argument("--build", type=int, required=True)
    o.add_argument("--ota-token", default="", help="OTA Authorization token（优先于环境变量 OTA_TOKEN 和 ~/.ota-token）")
    o.add_argument("--ota-token-file", default="", help="OTA token 文件路径（支持纯文本或 JSON）")
    o.add_argument("--skip-head", action="store_true", help="跳过对真实 apkUrl 的 HTTP HEAD 大小校验")
    o.add_argument("--json", action="store_true", help="输出 JSON")

    sub.add_parser("status", help="打包机占用")

    args = parser.parse_args()

    if args.cmd == "trigger":
        params = build_trigger_params(args.job, args)
        trigger_build(args.job, params or None, as_json=args.json)
    elif args.cmd == "check":
        check_build(args.job, args.build)
    elif args.cmd == "watch":
        watch_build(args.job, args.build, args.interval)
    elif args.cmd == "ota":
        res = resolve_ota(
            args.job,
            args.build,
            ota_token=args.ota_token,
            ota_token_file=args.ota_token_file,
            skip_head=args.skip_head,
        )
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"Job / Build : {res['job']} #{res['build']}")
            print(f"APK File    : {res['apkFileName']} (v{res['version']})")
            print(f"OTA Page    : {res['installUrl']} (productId={res['productId']})")
            print(f"OTA API     : {res['otaApiUrl']}")
            if res["apkUrl"]:
                sz = f"{res['contentLength'] / (1024 * 1024):.1f} MiB" if res["contentLength"] else "unknown"
                print(f"Direct APK  : {res['apkUrl']}")
                print(f"HEAD Verify : ok={res['headOk']} status={res['headStatus']} size={sz}")
            else:
                print(f"Direct APK  : <未解析> ({res['error']})")
        # 退出码：拿到 installUrl+apkUrl 且 (headOk 或 skip_head) -> 0；否则 2（方便脚本感知需补 OTA token）
        if res["installUrl"] and res["apkUrl"] and (res["headOk"] or args.skip_head):
            sys.exit(0)
        sys.exit(2)
    elif args.cmd == "status":
        check_all_status()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
