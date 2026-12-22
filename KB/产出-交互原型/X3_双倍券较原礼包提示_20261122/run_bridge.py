from pathlib import Path
import sys
import json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\KB\方法论\tools")
from unity_bridge import Bridge

source = Path(sys.argv[1])
bridge = Bridge(port=6401, timeout=20)
try:
    result = bridge.send({"type": "execute_code", "params": {"action": "execute", "compiler": "roslyn", "code": source.read_text(encoding="utf-8")}})
finally:
    bridge.close()
source.with_suffix(".result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, default=str))
