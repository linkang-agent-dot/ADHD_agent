import os, re, json
O = r'D:/X3_regatta_popups_offline_20261104'
C = r'C:/x3-project/client'
rsp = open(C + '/Library/Bee/artifacts/1900b0aE.dag/GameMainLogic.rsp', encoding='utf-8-sig').read().splitlines()
src = O + '/src/client/'
cs = [l for l in rsp if l.endswith('.cs"')]
other = [l for l in rsp if not l.endswith('.cs"')]
keep, drop = [], []
rsp_set = set()
for l in cs:
    p = l.strip('"')
    rsp_set.add(p)
    (keep if os.path.exists(src + p) else drop).append(p)
dirs = set(os.path.dirname(p) for p in rsp_set)
add = []
for root, _, fs in os.walk(src + 'Assets/Scripts'):
    rel = os.path.relpath(root, src).replace(os.sep, '/')
    if rel in dirs:
        for f in fs:
            if f.endswith('.cs'):
                p = rel + '/' + f
                if p not in rsp_set:
                    add.append(p)
print('rsp', len(cs), 'keep', len(keep), 'drop', len(drop), 'add', len(add))
print('drop', drop[:20])
print('add', add[:20])
out = []
for l in other:
    l = l.replace('-out:"Library/Bee/artifacts/1900b0aE.dag/GameMainLogic.dll"', '-out:"%s/GameMainLogic.dll"' % O)
    l = l.replace('-refout:"Library/Bee/artifacts/1900b0aE.dag/GameMainLogic.ref.dll"', '-refout:"%s/GameMainLogic.ref.dll"' % O)
    l = re.sub(r'^(-(?:r|reference|analyzer|a|additionalfile|ruleset)[^:]*:")(?![A-Za-z]:)', lambda m: m.group(1) + C + '/', l)
    out.append(l)
out += ['"%s"' % (src + p) for p in keep + add]
open(O + '/GameMainLogic.rsp', 'w', encoding='utf-8').write('\n'.join(out))
json.dump({'drop': drop, 'add': add}, open(O + '/srclist_delta.json', 'w'), indent=1)
