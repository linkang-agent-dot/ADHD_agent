"""X3 客户端 GameMainLogic 离线全量编译（不占共享 Unity）。

做法：沿用一份 Unity 生成的 GameMainLogic .rsp 的编译选项与 343 个引用，源文件清单按 --root 现状重建，
用 Unity 自带 NetCoreRuntime/dotnet.exe + DotNetSdkRoslyn/csc.dll 编译。

用法：
  python x3_client_offline_compile.py --root C:/x3p-wt-xxx --out D:/xxx/client_build
  # 叠加验证：以主仓为源，只把若干文件替换成叠加版本（主仓不动）
  python x3_client_offline_compile.py --root C:/x3-project --out D:/xxx/build \
      --overlay UI/CardBook/UICardBookHandbook.cs=D:/xxx/overlay/UICardBookHandbook.cs
  （--overlay 左边是相对 client/Assets/Scripts 的路径，可重复；右边路径不存在则报错）
  # 叠加里有新增文件（根仓里还没有）：--add 直接把文件加进编译清单，可重复
  python x3_client_offline_compile.py --root C:/x3-project --out D:/xxx/build       --overlay UI/Club/UIHeroClub.Qte.cs=... --add C:/x3p-wt-xxx/client/Assets/Scripts/UI/Club/HeroClubQteView.cs

坑（2026-11-11 实证）：
  ① 排除 *~ / .* 目录和 Editor 目录（旧 rsp 里这两类都是 0，按 Unity 规则不收）；
  ② 排除其他 asmdef 子树（SharedMapLibs / Triangle）；
  ③ PackageCache 包升级后旧引用路径失效，按包名匹配现有版本（只允许唯一候选）。
exit 0 = 编译 0 错；输出 JSON 摘要 + 前 20 条错误。
"""
import argparse, re, json, subprocess
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--root', required=True, help='仓库根（含 client/Assets/Scripts）')
ap.add_argument('--out', required=True, help='输出目录（DLL / rsp / 日志），建议放 D 盘')
ap.add_argument('--rsp', default=r'C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.template.rsp',
                help='Unity 生成的 GameMainLogic rsp（取选项与引用）')
ap.add_argument('--unity', default=r'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data')
ap.add_argument('--overlay', action='append', default=[], help='相对Scripts路径=替换文件路径，可重复')
ap.add_argument('--add', action='append', default=[], help='新增源文件（根仓里还不存在的 .cs），可重复')
a = ap.parse_args()

ROOT, OUT, UNITY, OLD = Path(a.root), Path(a.out), Path(a.unity), Path(a.rsp)
OUT.mkdir(parents=True, exist_ok=True)
scripts = ROOT / 'client' / 'Assets' / 'Scripts'
assert scripts.is_dir(), scripts
overlay = {}
for item in a.overlay:
    rel, repl = item.split('=', 1)
    rp = Path(repl); assert rp.is_file(), rp
    overlay[(scripts / rel).resolve()] = rp
other_asm = [p.parent for p in scripts.rglob('*.asmdef') if p.name != 'GameMainLogic.asmdef']

opts, old_src, refs = [], [], []
for l in OLD.read_text(encoding='utf-8-sig').splitlines():
    if l.startswith('"') and l.endswith('.cs"'): old_src.append(l.strip('"'))
    elif l.startswith('-r:'): refs.append(l)
    elif l.startswith('-out:'): opts.append('-out:"%s"' % (OUT / 'GameMainLogic.dll'))
    else: opts.append(l)

fixed, refs2 = [], []
for r in refs:
    p = Path(r[3:].strip('"'))
    if not p.is_file():
        m = re.match(r'(.*\\PackageCache\\)([^@\\]+)@[^\\]+\\(.*)', str(p)); assert m, p
        cands = [c / m.group(3) for c in sorted(Path(m.group(1)).glob(m.group(2) + '@*')) if (c / m.group(3)).is_file()]
        assert len(cands) == 1, (p, cands)
        fixed.append((str(p), str(cands[0]))); p = cands[0]
    refs2.append('-r:"%s"' % p)

src = []
for p in scripts.rglob('*.cs'):
    if any(x in p.parents for x in other_asm): continue
    parts = p.relative_to(scripts).parts[:-1]
    if any(x.endswith('~') or x.startswith('.') or x == 'Editor' for x in parts): continue
    src.append(overlay.get(p.resolve(), p))
missing_overlay = [str(k) for k in overlay if not any(v == s for v in [overlay[k]] for s in src)]
assert not missing_overlay, ('overlay 目标不在源清单里', missing_overlay)
src += [Path(s) for s in old_src if '\\client\\Assets\\Scripts\\' not in s and Path(s).is_file()]
for extra_src in a.add:
    ep = Path(extra_src); assert ep.is_file() and ep.suffix == '.cs', ep
    src.append(ep)

# Unity 会把 Assets/csc.rsp 追加到编译参数后（主仓 07-02 起是 -langversion:10）；旧 rsp 里写死的 langversion 以它为准
csc_rsp = ROOT / 'client' / 'Assets' / 'csc.rsp'
extra = []
if csc_rsp.is_file():
    for l in csc_rsp.read_text(encoding='utf-8-sig').splitlines():
        l = l.strip()
        if not l: continue
        if l.startswith('-langversion:'):
            opts = [o for o in opts if not o.startswith('-langversion:')]
        if l.startswith('-r:') and not Path(l[3:].strip('"')).is_absolute():
            continue  # 框架程序集短名，旧 rsp 引用里已含对应 DLL
        extra.append(l)
rsp = OUT / 'client.rsp'
rsp.write_text('\n'.join(opts + extra + refs2 + ['"%s"' % p for p in src]), encoding='utf-8')
log = OUT / 'client_compile.log'
with log.open('w', encoding='utf-8') as f:
    proc = subprocess.run([str(UNITY / 'NetCoreRuntime/dotnet.exe'), str(UNITY / 'DotNetSdkRoslyn/csc.dll'), '@' + str(rsp)],
                          stdout=f, stderr=subprocess.STDOUT)
t = log.read_text(encoding='utf-8', errors='replace')
errs = re.findall(r'^.*\berror CS\d+.*$', t, re.M)
print(json.dumps({'root': str(ROOT), 'sources': len(src), 'refs': len(refs2), 'refs_reresolved': len(fixed),
                  'overlaid': len(overlay), 'added': len(a.add), 'exit': proc.returncode, 'errors': len(errs),
                  'warnings': len(re.findall(r'\bwarning CS\d+', t)), 'log': str(log)}, ensure_ascii=False))
for e in errs[:20]: print(e[:300])
raise SystemExit(1 if proc.returncode or errs else 0)
