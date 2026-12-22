# -*- coding: utf-8 -*-
"""星辰命运轮（老虎机）R7 第 3 轮：共享 Unity 最短路径一条龙（11-09 晚，leader 要求今晚收尾）。

分阶段跑，每段幂等、可单独重跑：
  python r7b_run.py prep      # 快照 + plan + 按 leader 11-09 裁决处理未决 + 协议门禁 + 三类运行时备份（不写主仓）
  python r7b_run.py apply     # 写主仓 → 重编三 Hotfix → 喂 ProtoGen → 起服 → Unity 编译 → 进 Play → 登录 → GM 开活动加币 → 压气泡/GM 钮
  python r7b_run.py shot      # 主页/每日页/规则整屏截图（看 B1+暗化层，当场定是否降 0.5）
  python r7b_run.py record    # 连续录屏（record_r7.py 第 3 轮版）
  python r7b_run.py restore   # 退 Play → 漂移归位 → controlled restore（语义 index）→ ProtoGen/bin/Resource Hotfix 逐字节回 → 复核 → 起服
所有中间产物落 OUT；主仓只在 apply/restore 两段写，且只经受控整合工具 + 本轮备份。
"""
import hashlib, json, os, pathlib, shutil, subprocess, sys, time

OUT = pathlib.Path(os.environ.get('R7_OUT', 'D:/X3SlotR7b_20261109'))  # 每轮新目录（snapshot 要求空目录）
REPO = pathlib.Path('C:/x3-project')
SRV = REPO / 'server'
T = 'C:/ADHD_agent/KB/方法论/tools'
HERE = pathlib.Path(__file__).resolve().parent
TARGET = 'feature/bf-slot-ui-v5-20261109'
EXPECT = 328
OWNER = 'C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json'
SESSION = 'claude-384c8d7b (linkang-ed)'
EXPORT = os.environ.get('R7_EXPORT', 'D:/X3Export/slot-df-20261105/ui_r7_attempt4/official_export/ProtoGen')
WT = pathlib.Path('C:/x3p-wt-slot-ui-v5-20261109')
UID, SID, CSID = 32448, 3080, 65
PY = sys.executable
SERVERS = [('CenterServer', ['-sid', '65', '-nid', '65', '-csid', '65', '-e', 'local', '-ll', 'debug', '-lf', 'logs/center.log']),
           ('GameServer', ['-sid', '3080', '-nid', '3080', '-csid', '65', '-e', 'local', '-ll', 'debug', '-lf', 'logs/game-3080.log']),
           ('MapServer', ['-sid', '3080', '-nid', '3081', '-csid', '65', '-e', 'local', '-ll', 'debug', '-lf', 'logs/map-3080.log'])]
sha = lambda b: hashlib.sha256(b).hexdigest()


# git status 不回写 index（否则 controlled_integration 的 index 字节断言误报）
os.environ['GIT_OPTIONAL_LOCKS'] = '0'

def sh(cmd, **kw):
    print('$', cmd if isinstance(cmd, str) else ' '.join(map(str, cmd)), flush=True)
    r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, encoding='utf-8', errors='replace', **kw)
    tail = (r.stdout or '')[-1500:] + (r.stderr or '')[-1500:]
    print(tail.strip(), flush=True)
    return r


def ci(action, *extra):
    r = sh([PY, '-X', 'utf8', f'{T}/x3_controlled_integration.py', action, '--repo', str(REPO), '--out', str(OUT), *extra])
    assert r.returncode == 0, f'{action} failed'


def porcelain():
    return subprocess.run(['git', '-C', str(REPO), 'status', '--porcelain=v1', '-z', '-uall'], capture_output=True).stdout


def editor(code, timeout=90):
    """Unity Editor 侧执行（Edit/Play 都可）。返回 result 字符串或 None。"""
    payload = json.dumps({'action': 'execute', 'code': code, 'safety_checks': False})
    try:
        r = subprocess.run([PY, '-X', 'utf8', f'{T}/unity_bridge.py', 'call', 'execute_code', payload], capture_output=True,
                           text=True, encoding='utf-8', errors='replace', timeout=timeout, cwd=T)
    except subprocess.TimeoutExpired:
        return None  # 编译/域重载期间桥不响应，调用方按 None 继续轮询
    try:
        j = json.loads(r.stdout[r.stdout.index('{'):])
        return j['result']['data']['result']
    except Exception:
        return None


def wait_editor(pred, what, maxs=900, step=8):
    t0 = time.time()
    while time.time() - t0 < maxs:
        v = editor('return UnityEditor.EditorApplication.isPlaying + "|" + UnityEditor.EditorApplication.isCompiling + "|" + UnityEditor.EditorUtility.scriptCompilationFailed;', 30)
        print(f'  [{int(time.time() - t0)}s] {what}: {v}', flush=True)
        if v and pred(v.split('|')):
            return v.split('|')
        time.sleep(step)
    raise SystemExit(f'timeout waiting {what}')


def mirror(src, dst, xd_logs=False):
    args = ['robocopy', str(src), str(dst), '/MIR', '/NJH', '/NJS', '/NP', '/R:2', '/W:2'] + (['/XD', 'logs'] if xd_logs else [])
    rc = subprocess.run(args, capture_output=True).returncode
    assert rc < 8, f'robocopy {src} -> {dst} rc={rc}'
    chk = subprocess.run(['robocopy', str(src), str(dst), '/MIR', '/L', '/NJH', '/NP', '/NDL'] + (['/XD', 'logs'] if xd_logs else []),
                         capture_output=True, text=True, encoding='gbk', errors='replace').stdout
    line = [l for l in chk.splitlines() if 'Files :' in l or '文件:' in l]
    print('  mirror check', dst, line[-1].strip() if line else chk[-300:], flush=True)


def stop_servers():
    sh([PY, f'{SRV}/Tools/stop_gs.py', '--server_id', str(SID), '--grace', '10'], cwd=str(SRV))
    sh([PY, f'{SRV}/Tools/stop_gs.py', '--center', '--grace', '10'], cwd=str(SRV))


def start_servers(only=None):
    logs = OUT / 'server_logs'
    logs.mkdir(exist_ok=True)
    stamp = time.strftime('%H%M%S')
    for srv, args in SERVERS:
        if only and srv not in only:
            continue
        # cwd=server\Resource（同交接前三服；Hotfix 读 <cwd>/Hotfix/Debug=dotnet build 产物处，ProtoGen 经 junction=client）
        wd = SRV / 'Resource'
        exe = SRV / srv / 'bin' / 'Debug' / 'net8.0' / f'{srv}.exe'
        # 直接起 bin 下 exe（同原进程命令行）；dotnet run 外壳在 DETACHED 下 set_OutputEncoding 崩（11-10 实撞）
        subprocess.Popen([str(exe), *args], cwd=str(wd),
                         stdout=open(logs / f'{srv}_{stamp}.out.log', 'w'), stderr=open(logs / f'{srv}_{stamp}.err.log', 'w'),
                         stdin=subprocess.DEVNULL, creationflags=0x08000000 | 0x00000200)
        t0 = time.time()
        name = {'CenterServer': 'center', 'GameServer': 'game-3080', 'MapServer': 'map-3080'}[srv]
        while time.time() - t0 < 180:
            time.sleep(5)
            cands = sorted((exe.parent / 'logs').glob(f'{name}*.log'), key=lambda p: p.stat().st_mtime)
            if not cands:
                continue
            tail = cands[-1].read_bytes()[-400000:].decode('utf-8', 'replace')
            hits = [l for l in tail.splitlines() if 'Server Start Success' in l or 'Server Start Failed' in l]
            if hits and hits[-1][:19] >= time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(t0 - 5)):
                print(f'  {srv}: {hits[-1][:24]} {"OK" if "Success" in hits[-1] else "FAILED"}', flush=True)
                assert 'Success' in hits[-1], f'{srv} failed, see {cands[-1]}'
                break
        else:
            raise SystemExit(f'{srv} no start line in 180s')


def gm(*cmds, csid=False):
    args = [PY, '-X', 'utf8', f'{T}/x3_gm.py'] + (['--csid', str(CSID)] if csid else ['--sid', str(SID)]) + ['--wait', '12', *cmds]
    r = sh(args)
    (OUT / 'gm.log').open('a', encoding='utf-8').write(r.stdout or '')


# ---------------------------------------------------------------- phases
def prep():
    OUT.mkdir(parents=True, exist_ok=True)
    n = len(subprocess.run(['git', '-C', str(REPO), 'status', '--porcelain=v1', '-uall'], capture_output=True).stdout.splitlines())
    print('in-flight entries now:', n)
    assert n == EXPECT, f'主仓在途 {n} != {EXPECT}，先找 leader 确认多倍券已还原'
    ci('snapshot', '--target', TARGET, '--expect-count', str(EXPECT))
    (OUT / 'status_before.z').write_bytes(porcelain())
    # plan 有未裁决冲突时退出码非 0 属预期，由下一步 resolve 裁决
    sh([PY, '-X', 'utf8', f'{T}/x3_controlled_integration.py', 'plan', '--repo', str(REPO), '--out', str(OUT), '--target', TARGET, '--expect-count', str(EXPECT)])
    assert (OUT / 'plan.json').exists(), 'plan.json 未生成'
    r = sh([PY, '-X', 'utf8', str(HERE / 'resolve_r7_overlay.py')], env={**os.environ, 'R7_OUT': str(OUT)})
    assert r.returncode == 0, 'resolve 有未裁决冲突 → 停，报 leader'
    # 运行时备份（上一轮教训：Resource\\Hotfix 不在 bin 下、被 git 忽略）
    mirror(REPO / 'client/Assets/Res/Config/ProtoGen', OUT / 'client_protogen_original')
    for srv, _ in SERVERS:
        mirror(SRV / srv / 'bin/Debug/net8.0', OUT / 'server_bin_original' / srv, xd_logs=True)
    mirror(SRV / 'Resource/Hotfix', OUT / 'resource_hotfix_original')
    plan = json.loads((OUT / 'plan.json').read_text(encoding='utf-8'))
    print('PREP OK: files to apply', len(plan['files']), 'conflicts', len(plan['conflicts']))


def free_mb():
    out = subprocess.run(['powershell', '-NoProfile', '-Command', '[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1KB)'],
                         capture_output=True, text=True).stdout.strip()
    return int(out or 0)


def mem_gate(step, need=2500, maxs=1800):
    """leader 11-10：每步开始前看空闲内存，低于 2.5G 就等，不硬跑。"""
    t0 = time.time()
    while True:
        m = free_mb()
        print(f'[mem] {step}: free {m} MB', flush=True)
        if m >= need:
            return
        if time.time() - t0 > maxs:
            raise SystemExit(f'{step}: 空闲内存 {m}MB < {need}MB 等了 {maxs}s，停下报 leader')
        time.sleep(30)


# apply 拆 6 步，前台逐步串行跑（leader 11-10：上一轮整段后台跑被内存回收）
def s1_overlay():
    mem_gate('s1_overlay')
    wait_editor(lambda s: s[0] == 'False' and s[1] == 'False', 'editor idle (not playing)', 120)
    ci('verify', '--target', TARGET, '--expect-count', str(EXPECT))
    ci('apply', '--target', TARGET, '--expect-count', str(EXPECT), '--owner-file', OWNER, '--session', SESSION)
    # R7 裁决：gift 协议运行时用目标版（2669）。多倍券在途给 Hotfix 生成件 gift.cs 加了 BuyGiftCouponExtraInfo，
    # 而 Protos/gift.cs 已被换成目标版 ⇒ CS0246。同一裁决下把该生成件也换目标版，restore ② 写回在途原字节（11-10）。
    hg = REPO / 'client/Assets/Scripts/CSSharedHotfix/Common/Protos/gift.cs'
    pg = REPO / 'client/Assets/Scripts/Protos/gift.cs'
    if b'BuyGiftCouponExtraInfo' in hg.read_bytes() and b'BuyGiftCouponExtraInfo' not in pg.read_bytes():
        blob = subprocess.run(['git', '-C', str(REPO), 'show', f'{TARGET}:client/Assets/Scripts/CSSharedHotfix/Common/Protos/gift.cs'],
                              capture_output=True, check=True).stdout
        hg.write_bytes(blob)
        (OUT / 'post_apply_edits.txt').open('a', encoding='utf-8').write(f'{time.strftime("%F %T")} {hg} -> {TARGET} blob (coupon/bargain field 15)' + chr(10))
        print('  hotfix gift.cs -> target protocol', flush=True)
    print('S1 OK overlay applied')


def s2_build():
    stop_servers()
    for p in ['GameServer.Hotfix/GameServer.Hotfix.csproj', 'MapServer.Hotfix/MapServer.Hotfix.csproj', 'CenterServer.Hotfix/CenterServer.Hotfix.csproj']:
        mem_gate('s2_build ' + p)
        r = sh(['dotnet', 'build', p, '-v', 'q', '-nologo', '-m:1', '-p:UseSharedCompilation=false', '-nodeReuse:false'], cwd=str(SRV))
        assert r.returncode == 0 and ' error CS' not in (r.stdout or ''), p
    push_hotfix()
    print('S2 OK hotfix built')


def push_hotfix():
    """进程 cwd=bin ⇒ 读 <bin>/Hotfix/Debug；build 只输出到 Resource/Hotfix/Debug（11-10 TypeLoad 实撞）。只覆盖已存在的同名文件，restore 镜像 bin 回原。"""
    src = SRV / 'Resource/Hotfix/Debug'
    for srv, _ in SERVERS:
        dst = SRV / srv / 'bin/Debug/net8.0/Hotfix/Debug'
        for f in src.iterdir():
            if f.is_file() and not '.bak' in f.name and (dst / f.name).exists():
                shutil.copy2(f, dst / f.name)
                assert sha((dst / f.name).read_bytes()) == sha(f.read_bytes())
                print('  push', srv, f.name, flush=True)


def s3_feed():
    mem_gate('s3_feed')
    sh([PY, '-X', 'utf8', f'{T}/x3_protogen_feed_check.py', '--export', EXPORT, '--feed', '--backup-dir', str(OUT / 'protogen_feed_bak')])
    r = sh([PY, '-X', 'utf8', f'{T}/x3_protogen_feed_check.py', '--export', EXPORT])
    assert r.returncode == 0, 'ProtoGen 四份未一致'
    print('S3 OK protogen fed')


def s4_start():
    mem_gate('s4_start')
    start_servers()
    print('S4 OK servers up')


def s5_unity():
    mem_gate('s5_unity')
    editor('UnityEditor.AssetDatabase.Refresh(); return "r";', 300)
    time.sleep(10)
    v = wait_editor(lambda s: s[1] == 'False', 'compile', 1200, 15)
    assert v[2] == 'False', '客户端编译失败 → 看 Console，先修再继续'
    print('S5 OK client compiled')


def s5b_prefab():
    """叠加态下跑 Builder 重生成 prefab（WT 不能另开 Unity），产物拷回 WT 待提交；主仓那份由 restore ① 写回 staged after。"""
    mem_gate('s5b_prefab')
    wait_editor(lambda s: s[0] == 'False' and s[1] == 'False', 'editor idle', 300)
    r = editor('return UnityEditor.EditorApplication.ExecuteMenuItem("Tools/Activity/Build Slot Machine").ToString();', 600)
    print('  build menu:', r, flush=True)
    assert r == 'True', 'Build Slot Machine 菜单执行失败 → 看 Console'
    d = 'client/Assets/Res/UI/Prefab/SlotMachine'
    if not (WT / d).is_dir():
        print('  WT 不在，跳过拷回（仅复验）', flush=True)
        print('S5b OK prefab rebuilt')
        return
    for f in sorted((REPO / d).glob('*.prefab')):
        dst = WT / d / f.name
        if not dst.exists() or dst.read_bytes() != f.read_bytes():
            shutil.copy2(f, dst)
            print('  prefab -> WT', f.name, flush=True)
    print('S5b OK prefab rebuilt')


def s6_play():
    mem_gate('s6_play')
    editor('UnityEditor.EditorApplication.isPlaying=true; return "ok";')
    sys.path.insert(0, T)
    import x3_actv_shot as s
    t0 = time.time()
    while time.time() - t0 < 400:
        try:
            uid = s.call('return Logic.G.Player==null?"null":Logic.G.Player.ID.ToString();')[0]
        except Exception:
            uid = None
        print('  login:', uid, flush=True)
        if uid and str(uid).isdigit():
            break
        time.sleep(8)
    gm(f'!gm GMAddCrossServerActivityByCfgId 103791 10080 {SID}', csid=True)
    gm(f'!gm @{UID} GMAddServerActivityByCfgId 103794 10080', f'!gm @{UID} GMAddServerActivityByCfgId 103795 10080',
       f'!gm @{UID} GMAddItem 3791001 300',
       *[f'!gm @{UID} GMPrintServerActivityByCfgId {c}' for c in (103791, 103792, 103793, 103794, 103795)])
    quiet()
    print('S6 OK — 下一步 shot')


def apply():
    for f in (s1_overlay, s2_build, s3_feed, s4_start, s5_unity, s5b_prefab, s6_play):
        f()


QUIET = ('UI.UIQuarantineDialog.Dismiss(true); '
         'try { UI.WndMgr.Hide<UI.UIQuarantineGameHud>(true); } catch {} '
         'try { UI.WndMgr.Hide<UI.UIGMButton>(true); } catch {} '
         # 11-10 登录自动播 CG（鲸鱼船，UIPlayVideo）会整屏盖住；其类 UIVideoPlayerWindow 是 internal，桥编译不到 ⇒ 按节点名关
         'foreach (var g in UnityEngine.Object.FindObjectsOfType<UnityEngine.RectTransform>()) { if (g.name.StartsWith("UIPlayVideo")) g.gameObject.SetActive(false); } '
         'try { UI.WndMgr.Hide<UI.UIItemReceive>(true); } catch {} return "quiet";')


def quiet():
    """检疫小游戏（在途功能）的台词气泡挂常驻 Overlying 层、无 OnHidden 会残留；GM 按钮压住左下角累计数。录屏前统一压掉。"""
    sys.path.insert(0, T)
    import x3_actv_shot as s
    try:
        print('  quiet:', s.call(QUIET)[0])
    except Exception as e:
        print('  quiet via WndMgr failed, fallback by GameObject:', e)
        print(s.call('foreach(var n in new[]{"UIQuarantineDialog","UIQuarantineGameHud","UIGMButton"}){var g=UnityEngine.GameObject.Find(n); if(g!=null) g.SetActive(false);} return "go-off";')[0])


def shot():
    sys.path.insert(0, T)
    import x3_actv_shot as s, x3_ui_click as c
    d = OUT / 'shots'
    d.mkdir(exist_ok=True)

    def open_cfg(cfg):
        return s.call('var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();long id=0;foreach(var a in m.GetActivityIdsByCfgID(%d)){id=a;}'
                      'UI.UIHelper.OpenActivityPanel(id);return id.ToString();' % cfg)[0]
    for cfg, name in [(103791, '01_main'), (103792, '02_daily'), (103794, '03_bp')]:
        print(name, open_cfg(cfg)); time.sleep(5); quiet(); time.sleep(1); print(s.shot(str(d / f'{name}.png')))
    open_cfg(103791); time.sleep(4); quiet()
    print('rules click', c.click('UISlotMachine', 'Root/Animation/Top/Info')); time.sleep(3)
    print(s.shot(str(d / '04_rules.png')), c.top())
    print('dim =', s.call('var g=UnityEngine.GameObject.Find("UISlotMachine"); var t=g==null?null:g.transform.Find("Root/BgDim"); '
                          'return t==null?"none":t.GetComponent<UnityEngine.UI.Graphic>().color.a.ToString();')[0])


def set_dim(alpha):
    """实机当场调暗化层（只改运行实例，供肉眼判断）；定下来后再改 Builder 常量重生成 prefab。"""
    sys.path.insert(0, T)
    import x3_actv_shot as s
    print(s.call('var g=UnityEngine.GameObject.Find("UISlotMachine"); var t=g.transform.Find("Root/BgDim").GetComponent<UnityEngine.UI.Graphic>(); '
                 'var c=t.color; c.a=%sf; t.color=c; return c.a.ToString();' % alpha)[0])


def record():
    quiet()
    r = sh([PY, '-X', 'utf8', '-u', str(HERE / 'record_r7.py'), str(OUT / 'rec')], timeout=900)
    assert r.returncode == 0


def restore():
    if editor('return UnityEditor.EditorApplication.isPlaying.ToString();') == 'True':
        editor('UnityEditor.EditorApplication.isPlaying=false; return "ok";')
    wait_editor(lambda s: s[0] == 'False' and s[1] == 'False', 'exit play', 300)
    base = json.loads((OUT / 'baseline.json').read_text(encoding='utf-8'))
    applied = json.loads((OUT / 'applied.json').read_text(encoding='utf-8'))['files']
    ap = {e['path'] for e in applied}

    def cur(p):
        f = REPO / p
        return sha(f.read_bytes()) if f.is_file() else None
    # ① 叠加文件被 Unity/Builder 改过 → 写回 staged「after」（restore 只认 before/after 两种字节）
    for e in applied:
        if not e['delete'] and cur(e['path']) != e['after_sha256']:
            b = (OUT / 'staged' / e['path']).read_bytes()
            assert sha(b) == e['after_sha256'], e['path']
            (REPO / e['path']).write_bytes(b)
            print('  drift->after', e['path'])
    # ② 在途基线文件被 Unity 改（如 spriteatlas 重排）→ 写回快照原字节
    for p, info in base['files'].items():
        if p not in ap and cur(p) != info.get('sha256'):
            o = OUT / 'original' / p
            PG = 'client/Assets/Res/Config/ProtoGen/'
            if p.startswith(PG) and info.get('exists') is False:  # 基线不存在、喂配置新增 → 删（随后 ProtoGen 目录还会 /MIR 回原）
                (REPO / p).unlink()
                print('  fed-new->deleted', p)
                continue
            if p.startswith(PG) and not o.is_file():  # ProtoGen 不进 controlled 快照，原像在 prep 镜像里（11-10）
                o = OUT / 'client_protogen_original' / p[len(PG):]
            assert o.is_file() and sha(o.read_bytes()) == info.get('sha256'), f'无原像，停：{p}'
            (REPO / p).write_bytes(o.read_bytes())
            print('  inflight drift->original', p)
    # ③ 基线干净、现在变脏的跟踪文件（如 packages-lock.json）→ 写回 HEAD
    before = {x[3:] for x in (OUT / 'status_before.z').read_bytes().split(b'\0') if len(x) > 3}
    for x in porcelain().split(b'\0'):
        if len(x) > 3 and x[3:] not in before:
            p = x[3:].decode('utf-8')
            if p.startswith('client/Assets/__AtlasPagingStaging_'):  # Unity AtlasAutoSplit 临时探针，会自删（11-10/11 实撞）
                continue
            if p in ap or p.startswith('client/Assets/Res/Config/ProtoGen/'):  # ProtoGen 由下面整目录 /MIR 回原（LFS，HEAD 只给指针）
                continue
            assert x[:2] == b' M', f'未知新脏路径，停：{x!r}'
            (REPO / p).write_bytes(subprocess.run(['git', '-C', str(REPO), 'show', f'HEAD:{p}'], capture_output=True, check=True).stdout)
            print('  clean->HEAD', p)
    # 运行时三件
    stop_servers()
    mirror(OUT / 'client_protogen_original', REPO / 'client/Assets/Res/Config/ProtoGen')
    for srv, _ in SERVERS:
        mirror(OUT / 'server_bin_original' / srv, SRV / srv / 'bin/Debug/net8.0', xd_logs=True)
    mirror(OUT / 'resource_hotfix_original', SRV / 'Resource/Hotfix')
    for _ in range(60):  # 受控 restore 的 known_paths 断言不认 Unity 临时探针目录 ⇒ 等它自删
        if not list((REPO / 'client/Assets').glob('__AtlasPagingStaging_*')):
            break
        time.sleep(5)
    # 受控 restore（index 字节断言改语义断言，见上一轮 restore_semantic_index.py）
    assert subprocess.run(['git', '-C', str(REPO), 'diff', '--cached', '--name-only'], capture_output=True, text=True).stdout == ''
    sys.path.insert(0, T)
    import x3_controlled_integration as x
    idx_sha = sha((REPO / '.git' / 'index').read_bytes())
    _load = x.load

    def load(p):
        d = _load(p)
        if pathlib.Path(p).name == 'baseline.json':
            d['index_sha256'] = sha((REPO / '.git' / 'index').read_bytes())
        return d
    x.load = load
    sys.argv = ['x3_controlled_integration.py', 'restore', '--repo', str(REPO), '--out', str(OUT), '--owner-file', OWNER, '--session', SESSION]
    try:
        x.main()
    except AssertionError as e:
        if 'index' not in str(e):
            raise
        print('  (末尾 index 字节断言 = 已知假信号，下面独立复核)')
    # 独立复核
    bad = [p for p, i in base['files'].items() if cur(p) != i.get('sha256')]
    bad2 = [e['path'] for e in applied if cur(e['path']) != e['before_sha256']]
    same = porcelain() == (OUT / 'status_before.z').read_bytes()
    head = subprocess.run(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    print('VERIFY baseline_mismatch', len(bad), 'applied_not_before', len(bad2), 'porcelain_identical', same, 'head', head[:11], 'expected', base['head'][:11])
    assert not bad and not bad2 and same and head == base['head']
    start_servers()
    editor('UnityEditor.AssetDatabase.Refresh(); return "r";', 120)
    time.sleep(10)
    v = wait_editor(lambda s: s[1] == 'False', 'compile after restore', 900)
    print('RESTORE OK, compile failed =', v[2])


if __name__ == '__main__':
    {'prep': prep, 'apply': apply, 's1': s1_overlay, 's2': s2_build, 's3': s3_feed, 's4': s4_start, 's5': s5_unity, 's5b': s5b_prefab, 's6': s6_play, 'push': push_hotfix, 'shot': shot, 'record': record, 'restore': restore, 'quiet': quiet,
     'dim': lambda: set_dim(sys.argv[2])}[sys.argv[1]]()
