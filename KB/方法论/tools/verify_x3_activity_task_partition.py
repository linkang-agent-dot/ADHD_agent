"""Read-only regression check for AO -> task-group -> 902 parameter partitions.

Expect JSON: {"<AO>": {"content": int, "tasks": [int], "rewards": [int]}}.
Uses frozen Git TSV objects, optionally actual official-export protobuf bytes.
No Unity, configuration writes, checkout, or deployment.
"""
import argparse
import csv
import hashlib
import importlib
import io
import json
from pathlib import Path
import subprocess
import sys


def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('--repo', required=True)
    ap.add_argument('--ref', required=True)
    ap.add_argument('--expect', required=True)
    ap.add_argument('--export-root')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    expected = json.loads(Path(a.expect).read_text(encoding='utf-8-sig'))
    report = {'ref': a.ref, 'repo': a.repo, 'checks': [], 'inputs': {}}

    def check(label, actual, wanted):
        report['checks'].append({'check': label, 'actual': actual,
                                 'expected': wanted, 'passed': actual == wanted})

    def table(name):
        raw = subprocess.check_output(['git', '-C', a.repo, 'show',
                                      a.ref + ':gdconfig/tsv/' + name + '.tsv'])
        report['inputs'][name] = hashlib.sha256(raw).hexdigest()
        rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t'))
        h = next(i for i, r in enumerate(rows) if r and r[0] == 'ID')
        return {int(r[0]): dict(zip(rows[h], r)) for r in rows[h+1:]
                if r and r[0].isdigit()}

    ao, task = table('ActvOnline__ActvOnline'), table('ActvTask__ActvTask')
    groups = {}
    for key, spec in expected.items():
        cid = int(ao[int(key)]['ContentID'])
        ids = sorted(k for k, row in task.items() if int(row['ContentID'] or 0) == cid)
        groups[key] = ids
        check(key + '/ContentID', cid, spec['content'])
        check(key + '/task membership', ids, sorted(spec['tasks']))
        check(key + '/rewards', sorted(int(task[k]['Reward']) for k in ids),
              sorted(spec['rewards']))
        check(key + '/902 parameters',
              all(task[k]['TaskType'] == '902' and int(task[k]['Parameter1']) == cid for k in ids), True)
    for i, key in enumerate(expected):
        for other in list(expected)[i+1:]:
            check(key + '/' + other + '/disjoint tasks', sorted(set(groups[key]) & set(groups[other])), [])

    if a.export_root:
        root = Path(a.export_root)
        sys.path.insert(0, str(root / 'python_pb'))
        online_msg = importlib.import_module('ActvOnline_pb2').CActvOnline()
        task_msg = importlib.import_module('ActvTask_pb2').CActvTask()
        for name, msg in [('ActvOnline', online_msg), ('ActvTask', task_msg)]:
            p = root / 'ProtoGen' / (name + '.bytes')
            raw = p.read_bytes()
            msg.ParseFromString(raw)
            report['inputs'][str(p)] = hashlib.sha256(raw).hexdigest()
        for key, spec in expected.items():
            cid = online_msg.Configs[int(key)].ContentID
            ids = sorted(task_msg.ContentIndexIds[cid].Vals)
            check(key + '/bytes ContentID', cid, spec['content'])
            check(key + '/bytes ContentIndexIds', ids, sorted(spec['tasks']))
            check(key + '/bytes rewards', sorted(task_msg.Configs[k].Reward for k in ids),
                  sorted(spec['rewards']))
            check(key + '/bytes 902 parameters',
                  all(task_msg.Configs[k].TaskType == 902 and task_msg.Configs[k].Parameter1 == cid for k in ids), True)
        for pack in [800055, 800059, 800060, 800064]:
            actual = list(online_msg.RechargePointPackToContentIds[pack].Vals)
            check(str(pack) + '/bytes mapped ContentIDs', sorted(x for x in actual if x in [629, 630, 631, 632, 633]),
                  [629, 630, 631, 632, 633])
    report['passed'] = all(x['passed'] for x in report['checks'])
    target = Path(a.out).resolve()
    if target.is_relative_to(Path(a.repo).resolve()):
        raise ValueError('Evidence output must be outside the repository')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(json.dumps(report, ensure_ascii=False, indent=2).encode('utf-8'))
    print(json.dumps({'passed': report['passed'], 'checks': len(report['checks']),
                      'failed': [x['check'] for x in report['checks'] if not x['passed']],
                      'out': str(target)}, ensure_ascii=False))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
