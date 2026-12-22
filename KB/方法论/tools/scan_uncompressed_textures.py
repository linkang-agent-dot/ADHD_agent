"""X3 贴图手机端（Android/iPhone）未压缩/原始格式扫描：按 main 必下 / 按需、是否在图集分组。
用法：python scan_uncompressed_textures.py C:/x3-project origin/<分支>。12-17 纪念册 20 张 RGBA32/不压缩撑大 main 后建。"""
import re, subprocess, sys, collections
repo, ref = sys.argv[1], sys.argv[2]
def git(*a, inp=None):
    return subprocess.run(['git', '-C', repo, *a], input=inp, capture_output=True).stdout.decode('utf-8', 'replace')

P = 'client/'
lst = git('ls-tree', '-r', '-l', ref, 'client/Assets').splitlines()
files = {}
for l in lst:
    meta, path = l.split('\t', 1)
    files[path] = meta.split()
IMG = re.compile(r'\.(png|jpg|jpeg|tga|psd|exr|tif|tiff)$', re.I)
imgs = [p for p in files if IMG.search(p) and (p.startswith('client/Assets/Res/') or '/Resources/' in p) and p + '.meta' in files]

# batch read metas + lfs pointers
def cat(paths):
    inp = ''.join(f'{ref}:{p}\n' for p in paths).encode()
    out = subprocess.run(['git', '-C', repo, 'cat-file', '--batch'], input=inp, capture_output=True).stdout
    res, i = [], 0
    for _ in paths:
        j = out.index(b'\n', i); hdr = out[i:j].split()
        if hdr[-1] == b'missing': res.append(b''); i = j + 1; continue
        n = int(hdr[2]); res.append(out[j+1:j+1+n]); i = j + 1 + n + 1
    return res
metas = cat([p + '.meta' for p in imgs])
ptrs = cat(imgs)

guid2path = {}
for p, m in zip(imgs, metas):
    g = re.search(rb'^guid: (\w+)', m, re.M)
    if g: guid2path[g.group(1).decode()] = p
# folder guids for marks
fold = {}
for l in git('grep', '--no-color', '-e', '^guid: ', ref, '--', 'client/Assets/*.meta').splitlines():
    m = re.match(r'^[^:]+:(.+)\.meta:guid: (\w+)', l)
    if m: fold[m.group(2)] = m.group(1)
marks = {fold[g]: int(t) for g, t in re.findall(r'- guid: (\w{32})\s*\n\s*markType: (\d+)', git('show', f'{ref}:client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset')) if g in fold}
def mark(p):
    while True:
        if p in marks: return marks[p]
        if '/' not in p: return 0
        p = p.rsplit('/', 1)[0]

# sprite atlas packables (folders or textures)
atlas_cover = []
for l in git('grep', '--no-color', '-o', '-E', 'guid: [0-9a-f]{32}', ref, '--', 'client/Assets/**/*.spriteatlas', 'client/Assets/**/*.spriteatlasv2').splitlines():
    g = l.rsplit('guid: ', 1)[1]
    if g in fold: atlas_cover.append(fold[g])
atlas_cover = tuple(sorted(set(atlas_cover)))
def in_atlas(p):
    return any(p == a or p.startswith(a + '/') for a in atlas_cover)

RAW = {1, 2, 3, 4, 5, 7, 13, 14, 15, 16, 17, 18, 19, 20, 22, 62, 63}  # Alpha8/ARGB16/RGB24/RGBA32/ARGB32/RGB565/RGBA4444/... RGBAHalf/Float etc
def plat(m, name):
    # returns (overridden, fmt, compression)
    for blk in re.split(rb'\n  - serializedVersion: \d+\n', m):
        if re.search(rb'buildTarget: ' + name.encode() + rb'\b', blk):
            ov = re.search(rb'overridden: (\d)', blk); f = re.search(rb'textureFormat: (-?\d+)', blk); c = re.search(rb'textureCompression: (\d)', blk)
            return (ov and ov.group(1) == b'1', int(f.group(1)) if f else -1, int(c.group(1)) if c else 1)
    return (False, -1, 1)
def raw_on(m, name):
    ov, fmt, comp = plat(m, name)
    if ov:
        return fmt in RAW
    d = plat(m, 'DefaultTexturePlatform')
    return d[2] == 0 or (d[1] in RAW)

rows = []
for p, m, ptr in zip(imgs, metas, ptrs):
    sz = re.search(rb'^size (\d+)', ptr, re.M)
    size = int(sz.group(1)) if sz else len(ptr)
    a, i = raw_on(m, 'Android'), raw_on(m, 'iPhone')
    if not (a or i): continue
    tt = re.search(rb'textureType: (\d+)', m); mip = re.search(rb'enableMipMap: (\d)', m); mx = re.search(rb'maxTextureSize: (\d+)', m)
    ap = p[len(P):]
    rows.append(dict(path=ap, size=size, main=mark(ap) == 0, atlas=in_atlas(ap), plats=('A' if a else '') + ('I' if i else ''),
                     sprite=tt and tt.group(1) == b'8', mip=mip and mip.group(1) == b'1', max=int(mx.group(1)) if mx else 0))

tot = len(imgs)
print(f'# {ref}: 图片 {tot} 张；手机端未压缩/原始格式 {len(rows)} 张')
for grp, cond in [('main 必下·非图集', lambda r: r['main'] and not r['atlas']), ('main 必下·在图集(看图集压缩)', lambda r: r['main'] and r['atlas']),
                  ('按需下载·非图集', lambda r: not r['main'] and not r['atlas']), ('按需下载·在图集', lambda r: not r['main'] and r['atlas'])]:
    rs = [r for r in rows if cond(r)]
    print(f'\n## {grp}: {len(rs)} 张, 源文件合计 {sum(r["size"] for r in rs)/1048576:.1f} MiB')
    by = collections.defaultdict(list)
    for r in rs:
        parts = r['path'].split('/')
        by['/'.join(parts[:min(len(parts)-1, 5)])].append(r)
    for d in sorted(by, key=lambda k: -sum(r['size'] for r in by[k]))[:25]:
        rr = by[d]
        print(f'  {len(rr):4d} 张 {sum(r["size"] for r in rr)/1048576:7.1f} MiB  {d}  (≥2048:{sum(1 for r in rr if r["max"]>=2048)} mip:{sum(1 for r in rr if r["mip"])})')
