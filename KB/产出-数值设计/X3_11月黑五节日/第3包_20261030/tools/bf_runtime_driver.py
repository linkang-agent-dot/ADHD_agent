"""Pinned single-call Unity runtime driver for Black Friday acceptance.

No automatic reconnect/retry of mutations. Actual requests and visible state must
be independently checked; a dispatched request is never marked as a passed test.
"""
import datetime
import json
from pathlib import Path
import sys
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
from unity_bridge import Bridge

EVIDENCE = Path(r'D:\X3RuntimeEvidence\bf_business_20261030')
EVIDENCE.mkdir(exist_ok=True)


def call(code, label='runtime', timeout=30):
    bridge = Bridge(port=6401, timeout=timeout)
    try:
        raw = bridge.send({'type': 'execute_code', 'params': {
            'action': 'execute', 'compiler': 'roslyn', 'code': code}})
    finally:
        bridge.close()
    payload = raw.get('result', {})
    data = payload.get('data', {}) if isinstance(payload, dict) else {}
    result = data.get('result') if isinstance(data, dict) else None
    record = {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'label': label, 'result': result, 'raw': raw}
    with (EVIDENCE / 'unity_runtime.jsonl').open('a', encoding='utf-8') as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + '\n')
    if raw.get('status') != 'success' or not payload.get('success'):
        raise RuntimeError(json.dumps(raw, ensure_ascii=False))
    return result, raw


def pinned_recording_tools():
    import x3_game_rec as recorder
    import x3_review_rec as review
    recorder.s.call = lambda code: call(code, 'recording')
    return recorder, review


STATE = '''if(!UnityEditor.EditorApplication.isPlaying)return "NOT_PLAYING";
if(Logic.G.Player==null)return "NO_PLAYER";
var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>();
var s=Logic.G.Player.GetMeta<Logic.StorageMeta>();
return "sid="+Logic.G.ServerID+"|uid="+Logic.G.PlayerID+
"|stage="+string.Join(",",a.GetActivityIdsByCfgID(106031))+
"|dig="+string.Join(",",a.GetActivityIdsByCfgID(108502))+
"|slot="+string.Join(",",a.GetActivityIdsByCfgID(903791))+
"|shovels="+s.GetItemNum(8501001)+"|normal7="+s.GetItemNum(54008)+
"|normal="+s.GetItemNum(54007)+"|full="+s.GetItemNum(54005);'''


if __name__ == '__main__':
    code = STATE if len(sys.argv) < 2 else Path(sys.argv[1]).read_text(encoding='utf-8-sig')
    value, raw = call(code)
    print(json.dumps({'result': value, 'raw': raw}, ensure_ascii=False))
