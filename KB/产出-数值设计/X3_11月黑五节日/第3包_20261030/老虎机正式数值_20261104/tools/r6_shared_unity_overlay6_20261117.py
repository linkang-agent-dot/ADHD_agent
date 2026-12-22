# -*- coding: utf-8 -*-
"""老虎机第6轮 !5766 实机：共享主仓临时叠加 / 逐字节还原（2026-11-17 写，轮到再跑）。
主仓 HEAD 42cf8fcaf8e（无 !5760 / 互动预览 / 第6轮）。叠法 = 整文件取 !5766 tip 5abd6582f6e（df b028d36f6f3 + 第6轮）：
- 客户端：老虎机全部脚本 + 两个 prefab + GuiLayout + ActivityMeta(.SlotMachine).cs + 互动预览依赖（同 run5 文件集）+ A2 ogg(LFS)
- 配置：本分支官方导出 temp_dev/ProtoGen 里与老虎机/连锁/礼包相关的表整表替换 + i18n 16 语整表替换 + 重算 AllTableDataMd5
  （CfgProtos 主仓 vs tip 只差 HeroSkinRankCard，不涉及这些表）；服务端非软链的 bin ProtoGen 同步（不含 i18n）
- prefab 里新引用的 GUID 主仓都有（11-17 已核，0 个新 GUID）
python overlay6.py snapshot|apply|restore     先 snapshot → 离线编译 → apply；restore 后核 sha + git status 与基线一致
"""
import hashlib, json, os, shutil, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REPO = r'C:\x3-project'
TIP = '5abd6582f6e'
EXP = r'D:\X3Worktrees\slot-r6-df-20261117\gdconfig\temp_dev\ProtoGen'
OUT = r'D:\x3slot_overlay\run6'
BAK = os.path.join(OUT, 'backup'); STAGE = os.path.join(OUT, 'stage'); MOVED = os.path.join(OUT, 'moved_new_files')
SPLICE = r'C:\ADHD_agent\KB\方法论\tools\x3_table_bytes_splice.py'
PG = r'client\Assets\Res\Config\ProtoGen'
S = r'client\Assets\Scripts'
CLIENT_FILES = [
    r'client\Assets\Res\UI\Prefab\SlotMachine\UISlotMachine.prefab',
    r'client\Assets\Res\UI\Prefab\SlotMachine\UISlotMachineRules.prefab',
    r'client\Assets\GameMainLogicEditor\SlotMachine\SlotMachineGuiLayout.json',
    S + r'\Entity\Player\Activity\ActivityMeta.cs',
    S + r'\Entity\Player\Activity\ActivityMeta.SlotMachine.cs',
    S + r'\UI\SlotMachine\UISlotMachine.cs',
    S + r'\UI\SlotMachine\UISlotMachine.Controls.cs',
    S + r'\UI\SlotMachine\UISlotMachine.V5.cs',
    S + r'\UI\SlotMachine\UISlotMachine.InteractPreview.cs',
    S + r'\UI\SlotMachine\UISlotMachine.InteractPreview.cs.meta',
    S + r'\UI\SlotMachine\UISlotMachine.GiftEntry.cs',
    S + r'\UI\SlotMachine\UISlotMachine.GiftEntry.cs.meta',
    S + r'\UI\SlotMachine\UISlotMachineRules.cs',
    S + r'\UI\Actv\UIActvCrafting.InteractPreview.cs',
    S + r'\UI\Club\HeroClubQtePreviewEntry.cs',
    S + r'\UI\Club\HeroClubQtePreviewEntry.cs.meta',
    S + r'\UI\Club\HeroClubQtePreviewPopup.cs',
    r'client\Assets\Res\Audio\HeroClubQte\104404\RoleF1044_104404_interact_intimate_qte.json',
]
LFS_FILES = [r'client\Assets\Res\Audio\HeroClubQte\104404\heroclub_qte_react_celeste_kiss_long_vid_A2.ogg']
META_FILES = [p + '.meta' for p in LFS_FILES]
TABLES = ['ActvExchange', 'ActvOnline', 'RankRewardSlotCfg', 'Reward', 'ChainPack', 'Pack', 'PackAllowance', 'PackTypeInfo',
          'ItemObtain', 'Item', 'ActvTask', 'ActvGroup', 'RuleTips', 'PlayerTitle']
LANGS = 'cn en sp fr id de kr zh ru ua jp it pl po tr th'.split()
SERVER_BINS = [os.path.join('server', n, r'bin\Debug\net8.0\Assets\Res\Config\ProtoGen') for n in ('GameServer', 'MapServer', 'CenterServer')]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.exists(p) else None


def git(*a, text=False):
    return subprocess.run(['git', '-C', REPO] + list(a), capture_output=True, text=text)


def status_raw():
    return git('status', '--porcelain', '-z', '-uall').stdout


def server_bins():
    out = []
    for b in SERVER_BINS:
        p = os.path.join(REPO, b)
        if os.path.isdir(p) and not os.path.islink(p) and not os.path.realpath(p).lower().startswith(os.path.join(REPO, PG).lower()):
            out.append(b)
    return out


def targets():
    t = CLIENT_FILES + LFS_FILES + META_FILES
    t += [r'%s\%s.bytes' % (PG, x) for x in TABLES] + [r'%s\i18n\%s.bytes' % (PG, l) for l in LANGS] + [PG + r'\AllTableDataMd5.txt']
    for b in server_bins():
        t += [os.path.join(b, x + '.bytes') for x in TABLES] + [os.path.join(b, 'AllTableDataMd5.txt')]
    return t


def splice(*a):
    r = subprocess.run([sys.executable, SPLICE] + list(a), capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    print(r.stdout.strip())
    if r.returncode:
        sys.exit(r.stderr)


def snapshot():
    os.makedirs(OUT, exist_ok=True)
    st = status_raw()
    open(os.path.join(OUT, 'baseline_status.bin'), 'wb').write(st)
    base = {p: sha(os.path.join(REPO, p)) for p in targets()}
    json.dump(base, open(os.path.join(OUT, 'baseline_sha.json'), 'w', encoding='utf-8'), indent=1)
    print('HEAD', git('rev-parse', '--short', 'HEAD', text=True).stdout.strip(), 'status entries', st.count(b'\0'),
          'targets', len(base), 'new', [p for p, h in base.items() if h is None], 'server bins', server_bins())
    for t in TABLES:
        assert os.path.exists(os.path.join(EXP, t + '.bytes')), t


def tip_bytes(p):
    return git('show', '%s:%s' % (TIP, p.replace('\\', '/'))).stdout


def apply():
    base = json.load(open(os.path.join(OUT, 'baseline_sha.json'), encoding='utf-8'))
    assert status_raw() == open(os.path.join(OUT, 'baseline_status.bin'), 'rb').read(), 'git status changed since snapshot - stop'
    for p, h in base.items():
        assert sha(os.path.join(REPO, p)) == h, ('changed since snapshot', p)
    os.makedirs(BAK, exist_ok=False); os.makedirs(STAGE, exist_ok=True)
    for p, h in base.items():
        if h:
            d = os.path.join(BAK, p); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(os.path.join(REPO, p), d)
    for p in CLIENT_FILES + META_FILES:
        data = tip_bytes(p); assert data, p
        os.makedirs(os.path.dirname(os.path.join(REPO, p)), exist_ok=True)
        open(os.path.join(REPO, p), 'wb').write(data)
    for p in LFS_FILES:
        data = subprocess.run(['git', '-C', REPO, 'lfs', 'smudge'], input=tip_bytes(p), capture_output=True, check=True).stdout
        assert len(data) > 1000, (p, len(data))
        open(os.path.join(REPO, p), 'wb').write(data)

    def build(dst_dir, stage_dir, with_i18n):
        os.makedirs(os.path.join(stage_dir, 'i18n'), exist_ok=True)
        pairs = []
        for t in TABLES:
            shutil.copyfile(os.path.join(EXP, t + '.bytes'), os.path.join(stage_dir, t + '.bytes'))
            pairs.append('%s.bytes=%s' % (t, os.path.join(stage_dir, t + '.bytes')))
        if with_i18n:
            for l in LANGS:
                shutil.copyfile(os.path.join(EXP, 'i18n', l + '.bytes'), os.path.join(stage_dir, 'i18n', l + '.bytes'))
                pairs.append(r'i18n\%s.bytes=%s' % (l, os.path.join(stage_dir, 'i18n', l + '.bytes')))
        splice('md5', '--md5', os.path.join(dst_dir, 'AllTableDataMd5.txt'), '--out', os.path.join(stage_dir, 'AllTableDataMd5.txt'), *pairs)
        for t in TABLES:
            shutil.copyfile(os.path.join(stage_dir, t + '.bytes'), os.path.join(dst_dir, t + '.bytes'))
        if with_i18n:
            for l in LANGS:
                shutil.copyfile(os.path.join(stage_dir, 'i18n', l + '.bytes'), os.path.join(dst_dir, 'i18n', l + '.bytes'))
        shutil.copyfile(os.path.join(stage_dir, 'AllTableDataMd5.txt'), os.path.join(dst_dir, 'AllTableDataMd5.txt'))
    build(os.path.join(REPO, PG), os.path.join(STAGE, 'client'), True)
    for b in server_bins():
        build(os.path.join(REPO, b), os.path.join(STAGE, b), False)
    print('APPLIED run6; status entries now', status_raw().count(b'\0'))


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
    print('git status identical to baseline:', same, 'entries', status_raw().count(b'\0'))


if __name__ == '__main__':
    {'snapshot': snapshot, 'apply': apply, 'restore': restore}[sys.argv[1]]()
