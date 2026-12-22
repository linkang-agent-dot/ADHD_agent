# -*- coding: utf-8 -*-
"""按「实际扣除」汇总（用户 10-26 定：10-27 09:00 汇总一波，一律按实扣算）。只读，不推任何 MR。
做三件事：
  1. 刷新核对页 扣回核对.html（audit_page.py）
  2. 按实扣重出补偿名单：按人汇总全部批次实扣，一人一行 补偿邮件/朗姆酒券补偿_全部实扣.csv（build_comp_mail.py --all-actual）
  3. 预演下一批（build_round.py next --full，按实扣重算，只出 CSV 不推送）
结果写 汇总_<时间>.md 并弹出核对页。计划任务 ClaudeX3MedalDebtSummary0900（一次性）调用。
"""
import datetime, io, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
env = dict(os.environ, PYTHONIOENCODING='utf-8')
log = []


def run(args):
    r = subprocess.run([PY] + args, cwd=HERE, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env)
    out = (r.stdout + r.stderr).strip()
    log.append('### `python %s`（exit %d）\n```\n%s\n```\n' % (' '.join(args), r.returncode, out[-4000:]))
    return r.returncode


run(['audit_page.py'])
run(['build_comp_mail.py', '--all-actual'])
run(['build_round.py', 'next', '--live', '3,4,5,6', '--full'])   # 只出名单 CSV（本轮名单_vnext.csv），不推 MR
stamp = datetime.datetime.now().strftime('%m%d_%H%M')
out = os.path.join(HERE, '汇总_%s.md' % stamp)
io.open(out, 'w', encoding='utf-8').write('# 万圣勋章扣回 实扣汇总 %s\n\n口径：一律按数仓实扣（cfg:apply:recycle / cfg:cap:recycle，10-26 18:00 起）。\n\n' % stamp + '\n'.join(log))
print(out)
