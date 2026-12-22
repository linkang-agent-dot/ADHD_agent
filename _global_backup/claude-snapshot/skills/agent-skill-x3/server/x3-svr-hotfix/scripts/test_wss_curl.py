# coding=utf-8
"""wss curl 探测与 task-log 截断提示的单元测试:全部打桩,不连网、不读真实注册表。

回归 2026-09-24 gold 实战:
  ① winget 装的 curl 只进了用户 PATH(注册表),已开终端的进程 PATH 看不到 → 须补查注册表
  ② task-log 默认 25s 只收到约 1000 行、md5-info 零命中且不报错 → 超时须明确提示
"""
import io, json, os, shutil, subprocess, sys, tempfile, types
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import hotfix_cli as h

allok = True


def check(title, ok, detail=""):
    global allok
    allok &= ok
    print(("  [PASS] " if ok else "  [FAIL] ") + title + (f"  → {detail}" if detail else ""))


tmp = Path(tempfile.mkdtemp(prefix="_x3_wss_test_"))
exe_name = "curl.exe" if sys.platform == "win32" else "curl"
d_path, d_reg, d_empty = tmp / "inpath", tmp / "inreg", tmp / "empty"
for d in (d_path, d_reg, d_empty):
    d.mkdir()
(d_path / exe_name).write_text("")
(d_reg / exe_name).write_text("")
manual = str(tmp / "manual" / exe_name)

saved_env = {k: os.environ.get(k) for k in ("X3_WSS_CURL", "PATH", "X3_KADMIN_WEB_TOKEN")}
saved_winreg = sys.modules.get("winreg")
saved_run = h.subprocess.run


class _Key:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


fake_winreg = types.SimpleNamespace(
    HKEY_CURRENT_USER="HKCU",
    HKEY_LOCAL_MACHINE="HKLM",
    OpenKey=lambda root, sub: _Key(),
    QueryValueEx=lambda k, name: (os.pathsep.join([str(d_reg), str(d_path).upper()]), 2),
)
sys.modules["winreg"] = fake_winreg
os.environ["X3_WSS_CURL"] = manual
os.environ["PATH"] = os.pathsep.join([str(d_empty), str(d_path), str(d_path)])

print("=== 1) 候选顺序与去重 ===")
cands = list(h._wss_curl_candidates())
check("X3_WSS_CURL 排第一", cands[0] == manual, cands[0])
norm = [os.path.normcase(os.path.normpath(c)) for c in cands]
check("无重复(PATH 重复目录 / 注册表里大小写不同的同一目录)", len(norm) == len(set(norm)), f"{len(cands)} 个")
check("空目录不产生候选", not any(c.startswith(str(d_empty)) for c in cands))
if sys.platform == "win32":
    reg_exe = str(d_reg / exe_name)
    check("注册表 PATH 目录被补进来", reg_exe in cands)
    check("进程 PATH 排在注册表 PATH 之前",
          cands.index(str(d_path / exe_name)) < cands.index(reg_exe))


def fake_version(wss_paths):
    def run(cmd, *a, **k):
        proto = "http https ws wss" if cmd[0] in wss_paths else "http https"
        return subprocess.CompletedProcess(cmd, 0, f"Protocols: {proto}\n".encode(), b"")
    return run


print("\n=== 2) _find_wss_curl 只按 Protocols 判定 ===")
h.subprocess.run = fake_version({manual})
check("手动指定且带 wss → 选中手动", h._find_wss_curl() == manual)
h.subprocess.run = fake_version({str(d_path / exe_name)})
got = h._find_wss_curl()
check("手动指定不带 wss → 跳过,落到 PATH 里带 wss 的", got == str(d_path / exe_name), got)
h.subprocess.run = fake_version(set())
check("全都不带 wss → None", h._find_wss_curl() is None)

print("\n=== 3) task-log 截断提示 ===")
saved_find, saved_ka = h._find_wss_curl, h.ka_post
h._find_wss_curl = lambda: "stub-curl"
h.ka_post = lambda env, path, body: (
    {"info": {"list": [{"name": "wf", "tasks": [{"taskResultId": 1}]}]}}
    if path.endswith("history") else {"info": {"list": [{"id": 9, "name": "wf"}]}}
)
os.environ["X3_KADMIN_WEB_TOKEN"] = "test-token"
partial = json.dumps([{"log": "line a"}, {"log": "line b"}])
full = partial + json.dumps([{"log": "[md5-info] GameServer script_md5=x"}]) + "\x88\x00"


def run_task_log(rc, out, timeout, err=b""):
    h.subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, rc, out.encode(), err)
    buf = io.StringIO()
    with redirect_stdout(buf), redirect_stderr(buf):
        try:
            h.cmd_task_log(types.SimpleNamespace(
                history_id=1, task_index=0, grep="md5-info", timeout=timeout, width=300))
        except SystemExit:
            pass
    return buf.getvalue()


o = run_task_log(28, partial, 20)
check("curl exit 28 → 提示没收完", "日志可能没收完" in o and "超时 20s" in o)
o = run_task_log(0, partial, 150)
check("exit 0 零命中 → 不提示(真阴性)", "日志可能没收完" not in o)
o = run_task_log(0, full, 150)
check("exit 0 有命中 + 尾部关闭帧残渣 → 解析完整、不提示",
      "命中 1/3" in o and "日志可能没收完" not in o)

print("\n=== 4) 空输出时的报错归因 ===")
o = run_task_log(22, "", 150, b"curl: (22) Refused WebSocket upgrade: 401")
check("升级被拒 401 → 提示 token 过期", "已过期或无效" in o)
o = run_task_log(7, "", 150, b"curl: (7) Failed to connect to host port 4010")
check("stderr 含 4010 等非 401 数字 → 不误判为 token 过期", "已过期或无效" not in o and "未读到日志" in o)

h._find_wss_curl, h.ka_post, h.subprocess.run = saved_find, saved_ka, saved_run
if saved_winreg is None:
    sys.modules.pop("winreg", None)
else:
    sys.modules["winreg"] = saved_winreg
for k, v in saved_env.items():
    if v is None:
        os.environ.pop(k, None)
    else:
        os.environ[k] = v
shutil.rmtree(tmp, ignore_errors=True)
print("\n==== 总结:%s ====" % ("全部通过" if allok else "有用例未通过"))
sys.exit(0 if allok else 1)
