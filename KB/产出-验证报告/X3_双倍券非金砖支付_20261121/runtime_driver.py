import json
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, r"C:\ADHD_agent\KB\方法论\tools")
from unity_bridge import Bridge

def call(code, label="unity"):
    bridge = Bridge(port=6401, timeout=25)
    try:
        raw = bridge.send({"type":"execute_code", "params":{"action":"execute", "compiler":"roslyn", "code":code}})
    finally:
        bridge.close()
    with (ROOT / "runtime_calls.jsonl").open("a",encoding="utf-8") as f:
        f.write(json.dumps({"time":time.time(),"label":label,"raw":raw},ensure_ascii=False)+"\n")
    payload = raw.get("result", {})
    if raw.get("status") != "success" or not payload.get("success"):
        raise RuntimeError(json.dumps(raw,ensure_ascii=False))
    return payload.get("data",{}).get("result"), raw

def tel(code, label="server"):
    command = ROOT / (label + ".cs")
    command.write_text(code,encoding="utf-8")
    result = subprocess.run([sys.executable,"-X","utf8",r"C:\x3-project\.agents\skills\DebugUtils\scripts\telnet_eval.py","--port","26080","--timeout","10","--command-file",str(command)],cwd=r"C:\x3-project",capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=25)
    value = json.loads(result.stdout)
    (ROOT / (label + ".json")).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding="utf-8")
    if not value.get("ok"):
        raise RuntimeError(value)
    return value["output"]

def db():
    from pymongo import MongoClient
    p=Path(r"C:\x3-project\server\Resource\config\env")
    base=json.loads((p/"env.json").read_text(encoding="utf-8-sig"))
    local=json.loads((p/"env.local.json").read_text(encoding="utf-8-sig"))
    uri=local["Common"]["dbUrls"]
    return MongoClient(uri if uri.startswith("mongodb://") else "mongodb://"+uri,serverSelectionTimeoutMS=3000)[base["Common"]["gameDB"]+"_3080"].ServerPlayer

if __name__ == "__main__":
    mode=sys.argv[1]
    source=Path(sys.argv[2]).read_text(encoding="utf-8-sig")
    value=tel(source,Path(sys.argv[2]).stem) if mode=="server" else call(source,Path(sys.argv[2]).stem)[0]
    print(json.dumps(value,ensure_ascii=False,default=str))
