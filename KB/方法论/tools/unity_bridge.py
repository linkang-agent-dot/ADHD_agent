# -*- coding: utf-8 -*-
"""
直连 Unity 的 MCP bridge（不经 Claude 的 MCP 通道），在任何会话/任何 cwd 都能驱动 Unity Editor。

为什么要它：UnityMCP 是 `--scope local` 注册在 C:\\x3-project 的，只有在那个目录起的会话才
看得到工具。但 Editor 侧的 bridge 就是个本地 TCP 服务，协议很简单，直接连即可。

协议（读自 com.coplaydev.unity-mcp/Editor/Services/Transport/Transports/StdioBridgeHost.cs）：
  · 连上后 Unity 先发一行握手文本： "WELCOME UNITY-MCP 1 FRAMING=1\\n"
  · 之后每帧 = 8 字节大端长度 + UTF-8 JSON
  · 请求体 {"type": "<命令名>", "params": {...}}；"ping" 直接回 pong
  · 端口：Unity 进程监听 127.0.0.1:6400，被占用时顺延（本机实测 6401）

用法：
  python unity_bridge.py ping
  python unity_bridge.py call manage_scene '{"action":"get_active"}'
  python unity_bridge.py call manage_gameobject '{"action":"modify", ...}'
  python unity_bridge.py batch cmds.json      # [{"tool":..,"params":..}, ...]，即 gen_batch.py 的输出格式
"""
import json, socket, struct, subprocess, sys

HOST = "127.0.0.1"


def find_port(candidates=range(6400, 6410)):
    """挑一个能握上手的端口 —— Unity 占 6400，冲突时顺延。"""
    for port in candidates:
        try:
            with socket.create_connection((HOST, port), timeout=1.0) as s:
                s.settimeout(2.0)
                head = s.recv(64)
                if b"UNITY-MCP" in head:
                    return port
        except OSError:
            continue
    raise SystemExit("没找到 Unity MCP bridge：确认 Unity 开着，且 Window > MCP For Unity 里 Bridge=Running")


class Bridge:
    def __init__(self, port=None, timeout=120.0):
        self.timeout = timeout
        self.port = port or find_port()
        self.sock = socket.create_connection((HOST, self.port), timeout=timeout)
        self.sock.settimeout(timeout)
        self.hello = self._read_line()

    def _read_line(self):
        buf = b""
        while not buf.endswith(b"\n"):
            b1 = self.sock.recv(1)
            if not b1:
                break
            buf += b1
        return buf.decode("utf-8", "replace").strip()

    def _recv_exact(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise IOError("bridge 提前断开")
            buf += chunk
        return buf

    def send(self, payload: dict):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.sock.sendall(struct.pack(">Q", len(data)) + data)
        size = struct.unpack(">Q", self._recv_exact(8))[0]
        return json.loads(self._recv_exact(size).decode("utf-8"))

    def call(self, command, params=None, retries=2):
        """域重载/编译期间 bridge 会断开，自动重连重发（幂等命令安全）。"""
        last = None
        for _ in range(retries + 1):
            try:
                return self.send({"type": command, "params": params or {}})
            except (OSError, IOError) as e:
                last = e
                self.close()
                self._reconnect()
        raise last

    def _reconnect(self, tries=60, gap=5):
        import time
        for _ in range(tries):
            try:
                self.port = find_port()
                self.sock = socket.create_connection((HOST, self.port), timeout=self.timeout)
                self.sock.settimeout(self.timeout)
                self.hello = self._read_line()
                return
            except (OSError, SystemExit):
                time.sleep(gap)
        raise SystemExit("bridge 一直没回来（Unity 还在编译？）")

    def wait_ready(self, tries=80, gap=5):
        """等 Unity 空闲到能应答 ping —— 编译/域重载后必做。"""
        import time
        for _ in range(tries):
            try:
                if self.call("ping", retries=0).get("status") == "success":
                    return True
            except (OSError, IOError, SystemExit):
                pass
            time.sleep(gap)
        return False

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    mode = sys.argv[1]
    br = Bridge()
    try:
        if mode == "ping":
            print(br.hello)
            print(json.dumps(br.call("ping"), ensure_ascii=False))
        elif mode == "call":
            params = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
            print(json.dumps(br.call(sys.argv[2], params), ensure_ascii=False, indent=1))
        elif mode == "batch":
            cmds = json.loads(open(sys.argv[2], encoding="utf-8").read())
            ok = err = 0
            for c in cmds:
                r = br.call(c.get("tool") or c["type"], c.get("params"))
                if r.get("status") == "success":
                    ok += 1
                else:
                    err += 1
                    print("ERR", c.get("params", {}).get("target") or c.get("params", {}).get("name"),
                          "->", json.dumps(r, ensure_ascii=False)[:200])
            print(f"batch 完成：success {ok} · error {err}")
        else:
            sys.exit(__doc__)
    finally:
        br.close()


if __name__ == "__main__":
    main()
