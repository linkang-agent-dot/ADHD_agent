r"""修 media-worker 写坏的 task json 路径：反斜杠路径被当转义（\101709 里的 \101 -> 'A'，\104009 里的 \104 -> 'D'）。
做法：saved_to / candidates.local_path 一律按 params.output_dir + params.output_filename 重算，写成正斜杠；只改 json 字符串，不碰文件、不重提 GRFal。
再全量扫一遍本案全部 task json 的路径字段，查控制字符 / 文件不存在 / 残留 \1 \0。"""
import json, os, re, sys
from pathlib import Path
R = Path(__file__).parent; S = Path(r'C:\Users\linkang\.claude\skills\x3-media\state\tasks')
plan = json.loads((R / 'batch_plan.json').read_text(encoding='utf-8'))
BAD = re.compile(r'[\x00-\x1f]|\[0-7]')
fixed, report = [], []
for x in plan['generation_tasks'] + plan['processing_tasks']:
    tp = S / (x['task_id'] + '.json'); t = json.loads(tp.read_text(encoding='utf-8')); p = t['params']; res = t['result']
    good = (Path(p['output_dir']) / p['output_filename']).as_posix()
    paths = list(res.get('saved_to', [])) + [c.get('local_path', '') for c in res.get('candidates', [])]
    broken = [s for s in paths if s and (not os.path.exists(s) or BAD.search(s))]
    if broken and t['status'] == 'success':
        assert os.path.exists(good), good
        res['saved_to'] = [good if (not os.path.exists(s) or BAD.search(s)) else s for s in res['saved_to']]
        for c in res.get('candidates', []):
            if c.get('local_path') and (not os.path.exists(c['local_path']) or BAD.search(c['local_path'])): c['local_path'] = good
        t.setdefault('fix_notes', []).append('2026-11-30 主agent：worker 写入的反斜杠路径被转义损坏（\1xx→字母），按 output_dir/output_filename 重写为正斜杠；文件本身未动')
        tp.write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding='utf-8'); fixed.append((x['task_id'], broken, good))
# 复扫
for x in plan['generation_tasks'] + plan['processing_tasks']:
    t = json.loads((S / (x['task_id'] + '.json')).read_text(encoding='utf-8')); res = t['result']
    for s in list(res.get('saved_to', [])) + [c.get('local_path', '') for c in res.get('candidates', [])] + [t['params'].get('output_dir', '')]:
        if s and (BAD.search(s) or not os.path.exists(s)): report.append((x['task_id'], repr(s)))
print('FIXED', len(fixed)); [print(' ', a, [repr(b[-50:]) for b in bb], '->', g[-60:]) for a, bb, g in fixed]
print('RESIDUE', len(report)); [print(' ', a, s) for a, s in report]
