# -*- coding: utf-8 -*-
"""老虎机「互动预览」临时叠加（run5，叠在 run4 之上；还原顺序 = 先 run5 restore 再 run4 restore）。
内容 = df 提交 5e250d041a0 + 1a39e2d3045 的 diff（git apply，只写工作区）+ 7a7ccb6de8d 的 A2 ogg(+meta，LFS smudge)。
python overlay5.py snapshot|apply|restore
"""
import hashlib, json, os, shutil, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REPO = r'C:\x3-project'
OUT = r'D:\x3slot_overlay\run5'
BAK = os.path.join(OUT, 'backup'); MOVED = os.path.join(OUT, 'moved_new_files')
PATCH = os.path.join(OUT, 'p_preview.patch')
OGG = r'client\Assets\Res\Audio\HeroClubQte\104404\heroclub_qte_react_celeste_kiss_long_vid_A2.ogg'
OGG_FILES = [OGG, OGG + '.meta']


def git(*a, **kw):
    return subprocess.run(['git', '-C', REPO] + list(a), capture_output=True, **kw)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.exists(p) else None


def status_raw():
    return git('status', '--porcelain', '-z', '-uall', check=True).stdout


def targets():
    names = git('apply', '--numstat', '--name-only', PATCH, text=True).stdout.split()
    names = [n.replace('/', '\\') for n in git('diff', '--name-only', '5e250d041a0^', '1a39e2d3045', text=True).stdout.split()]
    return names + OGG_FILES


def snapshot():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'baseline_status.bin'), 'wb').write(status_raw())
    base = {p: sha(os.path.join(REPO, p)) for p in targets()}
    json.dump(base, open(os.path.join(OUT, 'baseline_sha.json'), 'w', encoding='utf-8'), indent=1)
    print('targets', len(base), 'new', sum(v is None for v in base.values()), 'status entries', status_raw().count(b'\0'))
    print('apply --check rc', git('apply', '--check', PATCH).returncode)


def apply():
    base = json.load(open(os.path.join(OUT, 'baseline_sha.json'), encoding='utf-8'))
    assert status_raw() == open(os.path.join(OUT, 'baseline_status.bin'), 'rb').read(), 'status changed since snapshot'
    for p, h in base.items():
        assert sha(os.path.join(REPO, p)) == h, ('changed since snapshot', p)
    os.makedirs(BAK, exist_ok=False)
    for p, h in base.items():
        if h:
            d = os.path.join(BAK, p); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(os.path.join(REPO, p), d)
    r = git('apply', PATCH, text=True); assert r.returncode == 0, r.stderr
    for p in OGG_FILES:
        assert base[p] is None, ('exists', p)
    raw = git('cat-file', '-p', 'origin/dev_festival:' + OGG.replace('\\', '/')).stdout
    data = subprocess.run(['git', '-C', REPO, 'lfs', 'smudge'], input=raw, capture_output=True, check=True).stdout
    open(os.path.join(REPO, OGG), 'wb').write(data)
    open(os.path.join(REPO, OGG + '.meta'), 'wb').write(git('show', 'origin/dev_festival:' + (OGG + '.meta').replace('\\', '/')).stdout)
    print('ogg bytes', len(data), 'APPLIED run5; status entries', status_raw().count(b'\0'))


def restore():
    base = json.load(open(os.path.join(OUT, 'baseline_sha.json'), encoding='utf-8'))
    os.makedirs(MOVED, exist_ok=True)
    for p, h in base.items():
        dst = os.path.join(REPO, p)
        if h:
            shutil.copy2(os.path.join(BAK, p), dst)
        elif os.path.exists(dst):
            m = os.path.join(MOVED, p); os.makedirs(os.path.dirname(m), exist_ok=True); shutil.move(dst, m)
    bad = [p for p, h in base.items() if sha(os.path.join(REPO, p)) != h]
    print('sha mismatch:', bad)
    same = status_raw() == open(os.path.join(OUT, 'baseline_status.bin'), 'rb').read()
    print('status identical to run5 baseline:', same, 'entries', status_raw().count(b'\0'))


if __name__ == '__main__':
    {'snapshot': snapshot, 'apply': apply, 'restore': restore}[sys.argv[1]]()
