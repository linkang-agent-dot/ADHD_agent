"""把 task 的参考图复制到 state/tasks/<task_id>/（纯 ASCII 路径），改写 reference_images；failed 的复位成 pending 以便同 task_id 重派。
起因：12-11 n1 四支 + 103407 reject 首提均报「文件上传失败：检测到客户端本地路径」（参考图在中文路径下，上传没成功，不是内容审核）。"""
import json, shutil, sys
from pathlib import Path
T = Path('C:/Users/linkang/.claude/skills/x3-media/state/tasks')
for tid in sys.argv[1:]:
    p = T / f'{tid}.json'; t = json.loads(p.read_text(encoding='utf-8')); d = T / tid; d.mkdir(exist_ok=True)
    src = Path(t['params']['reference_images'][0]); dst = d / src.name; shutil.copy2(src, dst); dst = dst.as_posix()
    t['params']['reference_images'] = [dst, dst]; t['params']['tool_params']['reference_images'] = [dst, dst]
    if t['status'] == 'failed':
        t.setdefault('history_errors', []).append(t['error']); old = t['params'].pop('_grfal_task_id', None)
        t['status'] = 'pending'; t['error'] = None; t['finished_at'] = None
        t.setdefault('fix_notes', []).append(f'2026-12-11 主agent：上次服务端 {old} 报参考图上传失败（中文本地路径），参考图改用 ASCII 路径 {dst}，同 task_id 重派')
    p.write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding='utf-8'); print(tid, t['status'], dst)
