# coding=utf-8
"""refresh-kadmin-token 单元测试:浏览器/CDP 全部打桩,不起浏览器、不连网、不碰真实 .env。

  K1 Given 浏览器 profile 里已有有效 token  When refresh  Then 写入 .env(替换旧行、保留其余行),输出不含 token,关浏览器
  K2 Given 停在 /login、Google 会话有效     When refresh  Then 代点「谷歌账户登录」后拿到新 token
  K3 Given profile 里的 token 已过期/将过期  When refresh  Then 清掉旧 token 强制重登,只强制一次
  K4 Given Google 会话也失效(停在 Google 登录页) When refresh Then 提示用户登录一次,登录后拿到 token
  K5 Given 用户一直不登录                   When 超时   Then 失败退出、.env 不动、仍关浏览器、给出手工 F12 后备
  K6 Given 本机找不到 Edge/Chrome            When refresh  Then 直接给手工 F12 后备、.env 不动
  K7 _write_env_key:缺行追加、注释与其他行原样保留
  K8 选浏览器:默认浏览器是 Chrome/Edge 就用它,否则 Chrome → Edge;profile 按浏览器分目录
  K9 _launch_browser 复用:端口活着就绝不 unlink + Popen(第二个进程只把 URL 交给原实例就退出,
     不重写 DevToolsActivePort → 20s 后误报开不出端口);无 page 时 PUT /json/new 开页;CDP 抖动重试
  K10 多 tab 时优先挑 kadmin 页;探针持续无返回不静默空转:60s 打一次现状,超时报错带最后所在页面
"""
import base64, contextlib, io, json, os, shutil, sys, tempfile, types
from pathlib import Path
import hotfix_cli as h

allok = True
KADMIN = "https://kadmin.tap4fun.com"
GOOGLE = "https://accounts.google.com/v3/signin/identifier?x=1"


def check(title, ok, detail=""):
    global allok
    allok &= bool(ok)
    print(("  [PASS] " if ok else "  [FAIL] ") + title + ("" if ok else "  " + detail))


def jwt(exp):
    p = base64.urlsafe_b64encode(json.dumps({"exp": exp, "UserId": 1}).encode()).decode().rstrip("=")
    return "eyJhbGciOiJIUzI1NiJ9." + p + ".sig"


class Clock:
    def __init__(self):
        self.t = 1_800_000_000.0

    def time(self):
        return self.t

    def sleep(self, s):
        self.t += s


class FakeBrowser:
    """kadmin 前端的最小状态机:url + localStorage token + Google 会话是否有效。"""

    def __init__(self, clock, url, token=None, google_session=True, user_login_after=None):
        self.clock, self.url, self.token = clock, url, token
        self.google_session = google_session
        self.user_login_at = None if user_login_after is None else clock.t + user_login_after
        self.clicks = self.forced = 0
        self.closed = False

    def _fresh(self):
        return jwt(int(self.clock.t) + 3 * 86400)

    def pages(self, port):
        if self.user_login_at is not None and self.url.startswith(GOOGLE[:26]) and self.clock.t >= self.user_login_at:
            self.url, self.token = KADMIN + "/deploy/application/list", self._fresh()
        return [{"type": "service_worker", "url": "chrome-extension://x"},
                {"type": "page", "url": self.url, "webSocketDebuggerUrl": "ws://127.0.0.1/devtools/page/1"}]

    def eval(self, ws, expr):
        if "removeItem" in expr:
            self.forced += 1
            self.token, self.url = None, KADMIN + "/login"
            return "ok"
        if "login_by_google" in expr:
            self.clicks += 1
            if self.google_session:
                self.url, self.token = KADMIN + "/deploy/application/list", self._fresh()
            else:
                self.url = GOOGLE
            return "clicked"
        return json.dumps({"path": self.url.removeprefix(KADMIN) or "/", "token": self.token})


tmp = Path(tempfile.mkdtemp(prefix="_x3_kadmin_refresh_"))
saved = {k: getattr(h, k) for k in
         ("ENV_FILE", "_find_browser", "_launch_browser", "_cdp_pages", "_cdp_eval", "_browser_close",
          "_default_browser_kind", "_browser_paths", "_cdp_alive", "_cdp_new_page")}
saved_popen = h.subprocess.Popen
saved_time, saved_sleep = h.time.time, h.time.sleep
saved_env = os.environ.get("X3_KADMIN_WEB_TOKEN")
OLD = jwt(1_700_000_000)
ENV_BODY = f"# x3 共享配置\nX3_PROJECT_PATH=F:/x3\nX3_KADMIN_WEB_TOKEN={OLD}\nX3_OOPS_COOKIE=poker-uid=a; poker-uid.sig=b\n"


launched = []


def run_refresh(fb, browser=("chrome", "chrome.exe"), timeout=120, body=ENV_BODY):
    clock = fb.clock if fb else Clock()
    env_file = tmp / ".env"
    env_file.write_text(body, encoding="utf-8")
    h.ENV_FILE = env_file
    h.time.time, h.time.sleep = clock.time, clock.sleep
    h._find_browser = lambda: browser
    h._launch_browser = lambda exe, profile, url: launched.append((exe, profile)) or 9333
    if fb:
        h._cdp_pages, h._cdp_eval = fb.pages, fb.eval
        h._browser_close = lambda port: setattr(fb, "closed", True)
    buf, code = io.StringIO(), 0
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            h.cmd_refresh_kadmin_token(types.SimpleNamespace(timeout=timeout))
        except SystemExit as e:
            code = e.code
    return code, buf.getvalue(), env_file.read_text(encoding="utf-8")


def env_token(text):
    return next((l.split("=", 1)[1] for l in text.splitlines() if l.startswith("X3_KADMIN_WEB_TOKEN=")), None)


try:
    print("=== K1) profile 已有有效 token ===")
    c = Clock()
    fb = FakeBrowser(c, KADMIN + "/deploy/application/list", token=jwt(int(c.t) + 2 * 86400))
    code, out, env = run_refresh(fb)
    check("exit 0", code in (0, None), out)
    check(".env 换成浏览器里的 token", env_token(env) == fb.token)
    check("其余行与注释原样保留", env.replace(f"X3_KADMIN_WEB_TOKEN={fb.token}", f"X3_KADMIN_WEB_TOKEN={OLD}") == ENV_BODY)
    check("输出不含完整 token", fb.token not in out, out)
    check("不点登录、不强制重登", fb.clicks == 0 and fb.forced == 0)
    check("关闭浏览器", fb.closed)
    check("os.environ 同步更新", os.environ.get("X3_KADMIN_WEB_TOKEN") == fb.token)

    print("\n=== K2) 停在 /login、Google 会话有效 ===")
    c = Clock()
    fb = FakeBrowser(c, KADMIN + "/login")
    code, out, env = run_refresh(fb)
    check("代点一次谷歌登录", fb.clicks == 1, f"clicks={fb.clicks}")
    check("拿到新 token 写入 .env", code in (0, None) and env_token(env) == fb.token, out)

    print("\n=== K3) profile 里的 token 将过期 ===")
    c = Clock()
    fb = FakeBrowser(c, KADMIN + "/deploy/application/list", token=jwt(int(c.t) + 3600))
    code, out, env = run_refresh(fb)
    check("强制重登一次", fb.forced == 1, f"forced={fb.forced}")
    check("写入的是新 token(剩余 > 1 天)", h._jwt_exp(env_token(env)) - c.t > 86400, out)

    print("\n=== K4) Google 会话失效,用户登录一次 ===")
    c = Clock()
    fb = FakeBrowser(c, KADMIN + "/login", google_session=False, user_login_after=30)
    code, out, env = run_refresh(fb)
    check("提示用户在弹出窗口登录(只提示一次)", out.count("请在弹出的浏览器窗口") == 1, out)
    check("登录后写入新 token", code in (0, None) and env_token(env) == fb.token, out)

    print("\n=== K5) 用户一直不登录 → 超时 ===")
    c = Clock()
    fb = FakeBrowser(c, KADMIN + "/login", google_session=False)
    code, out, env = run_refresh(fb, timeout=60)
    check("非 0 退出", code not in (0, None), f"code={code}")
    check(".env 不动", env == ENV_BODY)
    check("仍关闭浏览器", fb.closed)
    check("给出手工 F12 后备", "localStorage.getItem('token')" in out, out)

    print("\n=== K6) 找不到浏览器 ===")
    code, out, env = run_refresh(None, browser=None)
    check("非 0 退出 + 手工 F12 后备", code not in (0, None) and "localStorage.getItem('token')" in out, out)
    check(".env 不动", env == ENV_BODY)

    print("\n=== K7) _write_env_key ===")
    f = tmp / ".env2"
    f.write_text("# c\nA=1\nX3_KADMIN_WEB_TOKEN_OTHER=keep", encoding="utf-8")
    h.ENV_FILE = f
    h._write_env_key("X3_KADMIN_WEB_TOKEN", "NEW")
    check("缺行追加、前缀相同的其他 key 不误伤",
          f.read_text(encoding="utf-8") == "# c\nA=1\nX3_KADMIN_WEB_TOKEN_OTHER=keep\nX3_KADMIN_WEB_TOKEN=NEW\n",
          repr(f.read_text(encoding="utf-8")))
    h._write_env_key("X3_KADMIN_WEB_TOKEN", "NEWER")
    check("已有行原地替换", f.read_text(encoding="utf-8").count("X3_KADMIN_WEB_TOKEN=") == 1
          and "X3_KADMIN_WEB_TOKEN=NEWER" in f.read_text(encoding="utf-8"))

    print("\n=== K8) 选浏览器 ===")
    h._find_browser = saved["_find_browser"]
    exe = {k: tmp / f"{k}.exe" for k in ("chrome", "edge")}
    for p in exe.values():
        p.write_text("")
    missing = str(tmp / "nope.exe")

    def pick(default, installed):
        h._default_browser_kind = lambda: default
        h._browser_paths = lambda: {k: [missing] + ([str(exe[k])] if k in installed else []) for k in exe}
        return h._find_browser()

    check("默认 Chrome → Chrome", pick("chrome", {"chrome", "edge"}) == ("chrome", str(exe["chrome"])))
    check("默认 Edge → Edge(尊重默认浏览器)", pick("edge", {"chrome", "edge"}) == ("edge", str(exe["edge"])))
    check("默认非 Chromium(Firefox 等) → Chrome 优先", pick(None, {"chrome", "edge"})[0] == "chrome")
    check("默认 Chrome 但没装 → 退到 Edge", pick("chrome", {"edge"})[0] == "edge")
    check("都没装 → None", pick(None, set()) is None)

    launched.clear()
    c = Clock()
    run_refresh(FakeBrowser(c, KADMIN + "/", token=jwt(int(c.t) + 2 * 86400)), browser=("edge", "msedge.exe"))
    check("profile 按浏览器分目录(Chrome/Edge cookie 加密密钥不通用)",
          launched and launched[-1][1] == h.KADMIN_BROWSER_PROFILE / "edge", str(launched))

    print("\n=== K9) _launch_browser 复用分支 ===")
    h._launch_browser = saved["_launch_browser"]
    h._cdp_pages, h._cdp_eval = saved["_cdp_pages"], saved["_cdp_eval"]
    prof = tmp / "profile"
    prof.mkdir()
    pf = prof / "DevToolsActivePort"
    calls = []
    clock = Clock()
    h.time.time, h.time.sleep = clock.time, clock.sleep

    def fake_popen(cmd, **kw):
        calls.append(("popen", cmd))
        pf.write_text("9444\n/devtools/browser/new")
        return None

    h.subprocess.Popen = fake_popen
    h._cdp_new_page = lambda port, url: calls.append(("new", port, url))
    h._cdp_eval = lambda ws, expr: calls.append(("eval", ws, expr)) or "ok"
    SW = {"type": "service_worker", "url": "chrome-extension://x"}

    def launch(alive, pages):
        calls.clear()
        pf.write_text("9333\n/devtools/browser/old")
        h._cdp_alive = alive
        h._cdp_pages = pages
        buf, code = io.StringIO(), None
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            try:
                code = h._launch_browser("chrome.exe", prof, KADMIN + "/")
            except SystemExit as e:
                code = ("exit", e.code)
        return code, buf.getvalue()

    port, _ = launch(lambda p: True, lambda p: [SW])
    check("端口活但无 page → 用原端口", port == 9333, str(port))
    check("不 unlink DevToolsActivePort", pf.exists() and pf.read_text().startswith("9333"))
    check("不 Popen 第二个进程", not any(c[0] == "popen" for c in calls), str(calls))
    check("PUT /json/new 开 kadmin 页", ("new", 9333, KADMIN + "/") in calls, str(calls))

    port, _ = launch(lambda p: True, lambda p: [SW, {"type": "page", "url": "https://x.com/",
                                                     "webSocketDebuggerUrl": "ws://p1"}])
    check("端口活且有 page → 原地导航,不开新页不 Popen",
          port == 9333 and [c[0] for c in calls] == ["eval"] and "location.href" in calls[0][2], str(calls))

    flaky = {"n": 0}

    def flaky_pages(p):
        flaky["n"] += 1
        if flaky["n"] <= 2:
            raise OSError("connection reset")
        return [SW]

    port, out = launch(lambda p: True, flaky_pages)
    check("复用路径 CDP 抖动 → 重试后成功,不抛栈", port == 9333 and ("new", 9333, KADMIN + "/") in calls, out)

    port, out = launch(lambda p: True, lambda p: (_ for _ in ()).throw(OSError("down")))
    check("复用路径持续失败 → 可读报错(不抛栈、不 unlink)",
          port == ("exit", 1) and "关掉" in out and pf.read_text().startswith("9333"), out)

    EXT = {"type": "page", "url": "chrome-extension://x/y", "webSocketDebuggerUrl": "ws://ext"}
    check("_pick_page 不挑 chrome-extension:// / chrome:// 页",
          h._pick_page([EXT, {"type": "page", "url": "chrome://newtab/", "webSocketDebuggerUrl": "ws://nt"}]) is None)
    port, _ = launch(lambda p: True, lambda p: [EXT])
    check("只剩扩展页 → 走 PUT /json/new,不对扩展页假导航",
          port == 9333 and [c[0] for c in calls] == ["new"], str(calls))

    port, _ = launch(lambda p: p == 9444, lambda p: [SW])
    check("端口不活 → 清掉陈旧 port 文件后 Popen,拿到新端口",
          port == 9444 and any(c[0] == "popen" for c in calls), str(calls))

    print("\n=== K10) 多 tab 选页 + 探针无返回 ===")
    h._launch_browser = lambda exe, profile, url: 9333
    c = Clock()
    fb = FakeBrowser(c, KADMIN + "/deploy/application/list", token=jwt(int(c.t) + 2 * 86400))
    _pages = fb.pages
    fb.pages = lambda port: [{"type": "page", "url": "https://leftover.example.com/",
                              "webSocketDebuggerUrl": "ws://other"}] + _pages(port)
    code, out, env = run_refresh(fb)
    check("残留 tab 在前 → 仍挑 kadmin 页拿到 token、不误提示登录",
          code in (0, None) and env_token(env) == fb.token and "请在弹出" not in out, out)

    c = Clock()
    fb = FakeBrowser(c, KADMIN + "/deploy/application/list")
    fb.eval = lambda ws, expr: None
    code, out, env = run_refresh(fb, timeout=150)
    check("探针持续无返回 → 60s 打一次现状(只一次)", out.count("仍未拿到 token") == 1, out)
    check("超时报错带最后所在页面", code not in (0, None) and "/deploy/application/list" in out.split("[FATAL]")[-1], out)

    c = Clock()
    fb = FakeBrowser(c, KADMIN + "/deploy/application/list", token=jwt(int(c.t) + 2 * 86400))
    _eval, bad = fb.eval, {"n": 0}

    def garbled(ws, expr):
        bad["n"] += 1
        return "<html>not json" if bad["n"] == 1 else _eval(ws, expr)

    fb.eval = garbled
    code, out, env = run_refresh(fb)
    check("探针返回非 JSON → 当瞬时失败重试,不带栈穿出", code in (0, None) and "Traceback" not in out
          and env_token(env) == fb.token, out)
finally:
    h.subprocess.Popen = saved_popen
    for k, v in saved.items():
        setattr(h, k, v)
    h.time.time, h.time.sleep = saved_time, saved_sleep
    if saved_env is None:
        os.environ.pop("X3_KADMIN_WEB_TOKEN", None)
    else:
        os.environ["X3_KADMIN_WEB_TOKEN"] = saved_env
    shutil.rmtree(tmp, ignore_errors=True)

print("\n==== 总结:%s ====" % ("全部通过" if allok else "有用例未通过"))
sys.exit(0 if allok else 1)
