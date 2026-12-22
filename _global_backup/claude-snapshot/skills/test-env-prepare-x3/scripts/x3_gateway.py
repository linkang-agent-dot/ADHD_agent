"""X3 Build Gateway（超哥部署的全员 CI 自助构建网关）命令行封装。

出包 / DLC / 补丁 / 手动导表都走这里，不再走 Jenkins（x3-apk-mono 等已禁用），
也不能用个人 token 直接 POST GitLab /pipeline 或 retry job（dev 分支保护 → 403）。

用法：
  python x3_gateway.py whoami
  python x3_gateway.py actions                       # 列出全部 action 与参数（以网关实时返回为准）
  python x3_gateway.py trigger store_apk source_branch=dev_festival env_build=beta channel=gplay dry_run=false
  python x3_gateway.py watch 169314                  # 轮询 GitLab job 到结束，打印 OTA/版本号；失败打印日志尾
  python x3_gateway.py trigger ... --watch           # 触发后直接盯

鉴权：
  网关：Header X-GitLab-Token = Windows 用户环境变量 X3_GATEWAY_TOKEN（不是 GITLAB_TAP4FUN_TOKEN）
  盯 job：GITLAB_TAP4FUN_TOKEN（PRIVATE-TOKEN）
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

GW = "http://172.20.90.104:9532"
GL = "https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project"


def _env(name):
    v = os.environ.get(name, "").strip()
    if not v and os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                v = str(winreg.QueryValueEx(k, name)[0]).strip()
        except OSError:
            v = ""
    if not v:
        sys.exit(f"缺环境变量 {name}")
    return v


def gw(path, body=None):
    headers = {"X-GitLab-Token": _env("X3_GATEWAY_TOKEN")}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(GW + path, data=data, headers=headers,
                                 method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        sys.exit(f"网关 {path} HTTP {e.code}: {e.read().decode('utf-8', 'ignore')[:800]}")


def gl(path, raw=False):
    req = urllib.request.Request(GL + path, headers={"PRIVATE-TOKEN": _env("GITLAB_TAP4FUN_TOKEN")})
    with urllib.request.urlopen(req, timeout=60) as r:
        t = r.read().decode("utf-8", errors="ignore")
    return t if raw else json.loads(t)


def _val(s):
    low = s.lower()
    if low in ("true", "false"):
        return low == "true"
    if re.fullmatch(r"\d+", s):
        return int(s)
    return s


def cmd_actions():
    d = gw("/api/actions")
    for a, v in d["actions"].items():
        print(f"== {a} | {v.get('title')}\n   {v.get('description', '')}")
        for p, s in v.get("params", {}).items():
            vals = s.get("values", "")
            print(f"     {p:<26} {s.get('type'):<12} default={s.get('default')!r} {vals or ''} {s.get('description', '')}")


def cmd_trigger(action, kvs):
    params = {}
    for kv in kvs:
        k, _, v = kv.partition("=")
        params[k] = _val(v)
    # 网关里 store_apk/store_ipa/store_aab/res_patch 的 dry_run 默认是 true：不显式给就只是演练
    if "dry_run" not in params:
        print("⚠ 未指定 dry_run，网关默认可能是 true（只演练、1 秒 success、不出包）。要真出包请加 dry_run=false", file=sys.stderr)
    me = gw("/api/whoami")
    print("WHOAMI:", me.get("username"), me.get("role"))
    r = gw("/api/trigger", {"action": action, "params": params})
    print("TRIGGER:", json.dumps(r, ensure_ascii=False))
    return r.get("job_id")


def cmd_watch(jid, deadline_s=7200):
    end = time.time() + deadline_s
    while time.time() < end:
        try:
            info = gl(f"/jobs/{jid}")
            st, dur = info.get("status"), round(info.get("duration") or 0)
            print(datetime.datetime.now().strftime("%H:%M:%S"), f"job={jid} status={st} dur={dur}s", flush=True)
            if st in ("success", "failed", "canceled"):
                tail = gl(f"/jobs/{jid}/trace", raw=True)[-262144:]
                print("FINAL_STATUS:", st, "DURATION_SEC:", dur)
                print("OTA_URLS:", sorted(set(re.findall(r"https://ota\.tap4fun\.com/download/[^\s\"'<>]+", tail))))
                print("PRODUCT_IDS:", sorted(set(re.findall(r'"productId"\s*:\s*(\d+)', tail))))
                print("VERSIONS:", sorted(set(re.findall(r"0\.10\.\d+", tail)))[-10:])
                if "dry_run_ok" in tail:
                    print("⚠ 日志含 dry_run_ok：这是演练，没有真出包")
                if st != "success":
                    print("--- TRACE TAIL ---")
                    for line in [l for l in tail.splitlines() if l.strip()][-40:]:
                        print(line[:240])
                return 0 if st == "success" else 2
        except Exception as e:  # 网络抖动继续轮询
            print("POLL_ERR:", repr(e), flush=True)
        time.sleep(60)
    print("TIMEOUT")
    return 3


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    c = argv[0]
    if c == "whoami":
        print(json.dumps(gw("/api/whoami"), ensure_ascii=False))
    elif c == "actions":
        cmd_actions()
    elif c == "trigger":
        watch = "--watch" in argv
        rest = [a for a in argv[2:] if a != "--watch"]
        jid = cmd_trigger(argv[1], rest)
        if watch and jid:
            return cmd_watch(jid)
    elif c == "watch":
        return cmd_watch(int(argv[1]))
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
