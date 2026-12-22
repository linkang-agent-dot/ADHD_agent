"""Verify an extracted X3 reward ledger against original pipe-delimited BI lines.

BI lines contain multiple JSON objects separated by pipes. json.loads of the
whole remainder is incorrect; raw_decode reads each object independently.
The audit stores hashes, not device identifiers or original private log lines.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path


def json_objects(text):
    decoder = json.JSONDecoder()
    offset = 0
    while offset < len(text):
        start = text.find('{', offset)
        if start < 0:
            return
        try:
            value, length = decoder.raw_decode(text[start:])
        except ValueError:
            offset = start + 1
            continue
        yield value
        offset = start + length


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--activity-cfg', type=int, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not args.evidence.is_file():
        raise FileNotFoundError(args.evidence)
    if args.output.exists():
        raise FileExistsError('Use a new output to preserve earlier evidence')
    evidence = json.loads(args.evidence.read_text(encoding='utf-8-sig'))
    source = Path(evidence['source'])
    if not source.is_file():
        raise FileNotFoundError(source)
    events = evidence['reward_events']
    numbers = {int(event['line']) for event in events}
    if not events or len(numbers) != len(events):
        raise ValueError('Reward events must contain distinct source line numbers')
    lines = {}
    with source.open(encoding='utf-8', errors='replace') as stream:
        for number, line in enumerate(stream, 1):
            if number in numbers:
                lines[number] = line
            if number >= max(numbers):
                break
    if set(lines) != numbers:
        raise ValueError('Original BI log is missing extracted lines')
    total = collections.Counter()
    checks = []
    for event in events:
        number = int(event['line'])
        line = lines[number]
        objects = list(json_objects(line))
        reward = event['reward']
        payload_ok = any(isinstance(value, dict) and value == reward for value in objects)
        activity_ok = any(isinstance(value, dict) and value.get('activityCfgID') == args.activity_cfg for value in objects)
        instance_ok = str(evidence['instance']) in line
        player_ok = '|' + str(evidence['pid']) + '|' in line
        total.update(reward)
        checks.append({'line': number, 'reward_matches': payload_ok, 'activity_matches': activity_ok,
                       'instance_matches': instance_ok, 'player_matches': player_ok,
                       'sha256': hashlib.sha256(line.encode('utf-8')).hexdigest()})
    passed = dict(total) == evidence['total'] and all(
        all(check[key] for key in ['reward_matches', 'activity_matches', 'instance_matches', 'player_matches'])
        for check in checks)
    report = {'passed': passed, 'source': str(source), 'sid': evidence['sid'], 'pid': evidence['pid'],
              'instance': evidence['instance'], 'activity_cfg': args.activity_cfg, 'events': len(events),
              'computed_total': dict(total), 'checks': checks,
              'not_proved': ['服务端重复请求拒绝', '重登持久化', '录屏画面与说明面板']}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({key: value for key, value in report.items() if key != 'checks'}, ensure_ascii=False))
    raise SystemExit(0 if passed else 1)


if __name__ == '__main__':
    main()
