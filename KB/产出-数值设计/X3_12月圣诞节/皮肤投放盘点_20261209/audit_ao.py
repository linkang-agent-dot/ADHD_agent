import re, subprocess, sys
REPO = 'C:/x3-project'
def show(ref, path):
    return subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True).stdout.decode('utf-8', 'replace')
b = open('build.py', encoding='utf-8').read()
seg = b[b.index('OUTLETS = ['):b.index('TODO = [')]
nums = set(re.findall(r'\d{5,9}', seg))
# expand ranges like 10072162~167 / 10072401~405
for a, c in re.findall(r'(\d{6,8})~(\d{2,3})\b', seg):
    base = a[:-len(c)]
    for k in range(int(a[-len(c):]), int(c) + 1):
        nums.add(base + str(k).zfill(len(c)))
pat = re.compile(r'圣诞|圣夜|跨年|xmas|Christmas|christmas', re.I)
for ref in ['origin/dev_festival', 'origin/feature/xmas-monopoly-p2p3-20261210', 'origin/feature/xmas-fletcher-ladder-20261210']:
    t = show(ref, 'gdconfig/tsv/ActvOnline__ActvOnline.tsv')
    print('=====', ref)
    for l in t.splitlines():
        c = l.split('\t')
        if len(c) < 25:
            continue
        txt = ' '.join(c[1:3]) + ' ' + ' '.join(c[20:24])
        if pat.search(txt) and c[0] not in nums:
            print(c[0], '|', c[1][:120], '|', c[2])
