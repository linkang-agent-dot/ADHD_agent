"""Persistent bridge queue: batch inspection/mutations; never replay ambiguous writes."""
from pathlib import Path
import sys, json, time, traceback, datetime
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
from unity_bridge import Bridge

root = Path(__file__).parent
queue = root / 'bridge_queue'
queue.mkdir(exist_ok=True)
b = None
deadline = time.monotonic() + 10800
case = root.parent
last_monitor = 0
while time.monotonic() < deadline:
    if (queue / 'STOP').exists():
        break
    if time.monotonic() - last_monitor >= 20:
        files = [p for p in case.glob('*/*') if p.parent != root and p.is_file() and p.suffix.lower() in ('.png', '.mp4', '.json', '.md')]
        newest = sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)[:18]
        state = {'checked_at': datetime.datetime.now().astimezone().isoformat(), 'latest': [{'path': str(p), 'mtime': p.stat().st_mtime, 'bytes': p.stat().st_size} for p in newest]}
        (root / 'Claude资源进度_监控.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
        last_monitor = time.monotonic()
    for request in sorted(queue.glob('request_*.json')):
        result = queue / request.name.replace('request_', 'response_')
        if result.exists():
            continue
        try:
            data = json.loads(request.read_text(encoding='utf-8-sig'))
            if b is not None:
                try:
                    b.send({'type': 'ping', 'params': {}})
                except Exception:
                    b.close()
                    b = None
            if b is None:
                b = Bridge(port=6401, timeout=45)
            response = b.send(data['payload'])
            response['_request_id'] = data['id']
        except Exception as exc:
            response = {'bridge_error': type(exc).__name__, 'message': str(exc), 'replayed': False}
            if b is not None:
                b.close()
            b = None
        result.write_text(json.dumps(response, ensure_ascii=False, indent=2), encoding='utf-8')
        print(request.name, json.dumps(response, ensure_ascii=False)[:1600], flush=True)
    time.sleep(0.5)
if b is not None:
    b.close()
