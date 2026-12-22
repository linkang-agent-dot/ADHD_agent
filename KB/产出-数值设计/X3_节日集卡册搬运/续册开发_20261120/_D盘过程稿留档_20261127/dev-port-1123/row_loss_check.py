"""搬运后丢行检查：base 分支每张表的首列键（i18n 按 | 拆 key）都必须在 HEAD 里还在；同时列出 HEAD 相对 base 改了值的行。
用法: row_loss_check.py <repo> <base_rev> <tsv相对路径>...
"""
import subprocess, sys
repo, base, files = sys.argv[1], sys.argv[2], sys.argv[3:]
TAB = chr(9)

def rows(rev, path):
    raw = subprocess.run(['git', '-C', repo, 'show', f'{rev}:{path}'], capture_output=True).stdout.decode('utf-8', 'replace')
    out = {}
    for line in raw.split('\n')[4:]:
        line = line.rstrip('\r')
        if not line:
            continue
        key = line.split(TAB, 1)[0]
        for k in (key.split('|') if 'i18n' in path else [key]):
            out[k] = line
    return out

bad = 0
for f in files:
    b, h = rows(base, f), rows('HEAD', f)
    lost = [k for k in b if k not in h]
    changed = [k for k in b if k in h and b[k] != h[k]]
    added = [k for k in h if k not in b]
    print(f'{f}: base={len(b)} head={len(h)} lost={len(lost)} changed={len(changed)} added={len(added)}')
    for k in lost[:10]:
        print('  LOST', k)
    for k in changed[:10]:
        print('  CHANGED', k)
    bad += len(lost)
print('RESULT', 'PASS zero lost rows' if bad == 0 else f'FAIL lost={bad}')
