"""按原 cmd/cwd 起本地 3080 Game+Map，等 Server Start Success。用法: start_3080.py <tag>"""
import subprocess, sys, time, json
from pathlib import Path
out_dir = Path(__file__).parent
tag = sys.argv[1]
SERVERS = [
    ("GameServer", [r"C:\x3-project\server\GameServer\bin\Debug\net8.0\GameServer.exe", "-sid", "3080", "-nid", "3080", "-csid", "65", "-e", "local", "-ll", "debug", "-lf", "logs/game-3080.log"], r"C:\x3-project\server\GameServer\bin\Debug\net8.0"),
    ("MapServer", [r"C:\x3-project\server\MapServer\bin\Debug\net8.0\MapServer.exe", "-sid", "3080", "-nid", "3081", "-csid", "65", "-e", "local", "-ll", "debug", "-lf", "logs/map-3080.log"], r"C:\x3-project\server\MapServer\bin\Debug\net8.0"),
]
receipt = {}
for name, cmd, cwd in SERVERS:
    out = out_dir / f"{tag}-{name}.stdout.log"
    err = out_dir / f"{tag}-{name}.stderr.log"
    with out.open("w", encoding="utf-8") as f, err.open("w", encoding="utf-8") as e:
        p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=f, stderr=e, creationflags=subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS)
    deadline = time.time() + 120
    while time.time() < deadline:
        text = out.read_text(encoding="utf-8", errors="replace")
        if "Server Start Success" in text:
            break
        if p.poll() is not None:
            raise SystemExit(f"{name} exited {p.returncode}, see {err}")
        if any(x in text for x in ["Server Start Failed", "ReflectionTypeLoadException"]):
            raise SystemExit(f"{name} failed, see {out}")
        time.sleep(2)
    else:
        raise SystemExit(f"{name} no start marker in 120s")
    receipt[name] = {"pid": p.pid, "stdout": str(out)}
    print(name, p.pid, "Server Start Success", flush=True)
(out_dir / f"{tag}-start-receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
