# -*- coding: utf-8 -*-
"""把一个本地单文件 HTML 发布到内网 demo 站（https://demo.tap4fun.com/<name>/），可选注入登录闸门。

用途：定时报表「一式两份」——本地 latest.html 照常生成，同时推一份到 demo 站给别人看。
设计要点：
- 不改源文件：登录闸门只注入到上传内容里（本地副本保持可直接双击打开）。
- 固定 name → 固定 URL：每次覆盖同一目录的 index.html，链接长期不变。
- 不用 ?clean=true（服务端 clean 后重建文件会 403，见 html-deployer skill）。
- 上传后 curl 验 200；失败返回非 0，但调用方应 try/except，别让发布失败拖垮报表生成。
- 写 ~/.demo-tap4fun-history.json（该文件本机是 GBK，读写都兼容处理）。

用法：
  python demo_publish.py <src.html> --name x3_anniversary_daily --login
"""
import argparse, datetime, json, os, subprocess, sys, tempfile

UPLOAD_SERVER = "http://172.20.90.123:9258"
TARGET_DIR = "Demo-tap4fun"
PUBLIC = "https://demo.tap4fun.com"
HISTORY = os.path.expanduser("~/.demo-tap4fun-history.json")

LOGIN_GATE = """<script>
(function () {
  var VERIFY = "https://demo.tap4fun.com/demo-auth/verify";
  var LOGIN  = "https://demo.tap4fun.com/demo-auth/login";
  fetch(VERIFY, { credentials: "include" })
    .then(function (r) { return r.json(); })
    .then(function (info) {
      if (!info.loggedIn) {
        window.location.href = LOGIN + "?returnUrl=" + encodeURIComponent(window.location.href);
      }
    })
    .catch(function () {
      window.location.href = LOGIN + "?returnUrl=" + encodeURIComponent(window.location.href);
    });
})();
</script>
"""


def inject_gate(html):
    i = html.lower().find("<head>")
    if i < 0:
        return LOGIN_GATE + html
    i += len("<head>")
    return html[:i] + "\n" + LOGIN_GATE + html[i:]


def curl(args, timeout=120):
    r = subprocess.run(["curl", "-sS"] + args, capture_output=True, timeout=timeout)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


def write_history(name, src, login):
    raw, enc = b"", "gbk"
    if os.path.exists(HISTORY):
        raw = open(HISTORY, "rb").read()
        for e in ("utf-8", "gbk"):
            try:
                raw.decode(e); enc = e; break
            except UnicodeDecodeError:
                pass
    try:
        records = json.loads(raw.decode(enc)) if raw else []
    except Exception:
        records = []
    records = [r for r in records if r.get("name") != name]
    records.append({"name": name, "url": f"{PUBLIC}/{name}/", "source": src, "login": login,
                    "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")})
    with open(HISTORY, "w", encoding=enc) as fp:
        json.dump(records, fp, ensure_ascii=False, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--name", required=True, help="URL 路径段，ASCII，固定不变")
    ap.add_argument("--login", action="store_true", help="注入内网登录闸门")
    a = ap.parse_args()

    html = open(a.src, encoding="utf-8").read()
    if a.login:
        html = inject_gate(html)
    fd, tmp = tempfile.mkstemp(suffix=".html")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(html)
    try:
        code, out, err = curl(["-w", "\n%{http_code}", "-F", f"file=@{tmp};filename=index.html",
                               f"{UPLOAD_SERVER}/upload/{TARGET_DIR}/{a.name}"])
    finally:
        os.remove(tmp)
    http = out.strip().splitlines()[-1] if out.strip() else ""
    if code != 0 or http != "200":
        print(f"[demo_publish] 上传失败 curl={code} http={http} {err.strip()} {out[:300]}")
        return 1
    url = f"{PUBLIC}/{a.name}/"
    _, v, _ = curl(["-o", os.devnull, "-w", "%{http_code}", url + "index.html"], timeout=30)
    if v.strip() != "200":
        print(f"[demo_publish] 已上传但访问验证 HTTP {v.strip()}：{url}")
        return 2
    write_history(a.name, os.path.abspath(a.src), a.login)
    print(f"[demo_publish] OK {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
