# -*- coding: utf-8 -*-
r"""X3 本地服 GM telnet 客户端（通用版：服号靠参数，不写死任何人的服）。

## 为什么要这个
控制台端口 = 23000 + nid，而 nid 跟服号绑死（Game 的 nid=sid，Map 的 nid=sid+1，
Center 的 nid=csid）。服号是**全公司共享 etcd 里的唯一命名空间**，所以这脚本
一个默认端口都不给 —— 你必须告诉它你的服号。

## 用法（三种指定目标的方式，任选其一）
    python x3_gm.py --sid 2610 "!gm GMGetServerTime"     # Game  （端口 23000+2610）
    python x3_gm.py --sid 2610 --map "!gm ..."            # Map   （端口 23001+2610）
    python x3_gm.py --csid 2650 "!gm ..."                 # Center（端口 23000+2650）
    python x3_gm.py --port 26610 "!gm ..."                # 直接给端口
    python x3_gm.py --sid 2610 --wait 15 "!gm ..."        # 刚重启/日志刷屏时回包慢，调大到 12-20

也可以把服号放环境变量省得每次敲：`set X3_SID=2610`（bash: `export X3_SID=2610`）。

player-scope 的 GM **必须带 `@uid`**：`python x3_gm.py --sid 2610 "!gm @1890192 GMAddLevel 10"`。
读服务端内存里的配置：`python x3_gm.py --sid 2610 "!dump GameCommon.Cfg.CPack.I(208517)"`。

☠ 协议细节（别改）：服务端 TelnetServer/Server.cs 只在 recv 包的首字节是 CR(0x0D) 时才派发，
   所以命令体和 CRLF 必须分成两个包发 —— 下面 send_cmds 就是这么干的。
☠ 刚起服 ~20s 内 Roslyn 脚本引擎还没编译完，会回 `ScriptEngine is not ready`，等一会儿重发。
"""
import os
import socket
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HOST = "127.0.0.1"
BASE = 23000


def send_cmds(cmds, wait=4.0, port=None):
    s = socket.create_connection((HOST, port), timeout=10)
    s.settimeout(3.0)
    out = []
    def drain():
        buf = b""
        try:
            while True:
                d = s.recv(65536)
                if not d:
                    break
                buf += d
        except socket.timeout:
            pass
        return buf.decode("utf-8", "replace")
    def drain_until(deadline, stop_on_prompt=False):
        buf = b""
        while time.time() < deadline:
            try:
                d = s.recv(65536)
                if not d:
                    break
                buf += d
                if stop_on_prompt and buf.rstrip().endswith(b">"):
                    break
            except socket.timeout:
                continue
        return buf.decode("utf-8", "replace")
    drain_until(time.time() + 6)  # banner + script init
    for c in cmds:
        # Server (TelnetServer/Server.cs) dispatches a line ONLY when a recv
        # packet begins with CR (data[0]==0x0D). So send body and CRLF separately.
        s.sendall(c.encode("utf-8"))
        time.sleep(0.4)
        drain_until(time.time() + 0.4)  # consume echo
        s.sendall(b"\r\n")
        out.append(f"\n>>> {c}\n" + drain_until(time.time() + wait, stop_on_prompt=True))
    s.close()
    return "".join(out)


def _usage(msg=""):
    if msg:
        print("[错]", msg)
    print(__doc__.split("## 用法")[1].split("也可以")[0].strip())
    sys.exit(2)


if __name__ == "__main__":
    argv = sys.argv[1:]
    port = None
    sid = os.environ.get("X3_SID")
    csid = os.environ.get("X3_CSID")
    is_map = False
    wait = 4.0
    while argv and argv[0].startswith("--"):
        a = argv.pop(0)
        if a == "--port":
            port = int(argv.pop(0))
        elif a == "--sid":
            sid = argv.pop(0)
        elif a == "--csid":
            csid = argv.pop(0)
        elif a == "--map":
            is_map = True
        elif a == "--wait":
            wait = float(argv.pop(0))
        else:
            _usage("未知参数 %s" % a)

    if port is None:
        if csid and not sid:
            port = BASE + int(csid)                        # Center: nid = csid
        elif sid:
            port = BASE + int(sid) + (1 if is_map else 0)   # Map 的 nid = sid+1
        else:
            _usage("没告诉我目标服：给 --sid / --csid / --port 之一（或设环境变量 X3_SID）")

    cmds = argv if argv else ["!help"]
    print("# 目标控制台端口 %d" % port)
    print(send_cmds(cmds, wait=wait, port=port))
