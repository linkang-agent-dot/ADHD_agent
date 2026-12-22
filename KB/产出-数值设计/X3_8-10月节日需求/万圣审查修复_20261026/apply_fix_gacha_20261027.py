# -*- coding: utf-8 -*-
"""万圣扭蛋机审查修复（2026-10-27，并入万圣审查修复合集 !4403 master / !4383 df）。
用法: python apply_fix_gacha_20261027.py <worktree根> [--puzzle]   幂等，可重跑。
  ①礼包链 713 名称 key：TXT_ChainPack_Name_713 缺 ⇒ 弹窗标题空（UICombinationPack.cs:118）。复制 TXT_Pack_Name_13042 的 16 语。
  ②1211 扭蛋币 / 1212 高级券 获取途径还指马戏礼包（100522→13031-33 / 100508→13034-38）。
    100522 还被 8501002 打捞币引用 ⇒ 不改老行，新增 100595/100596（ObtainType 10=ACTV_WINDOW_PACK，Value=13042|13043|13044，
    链包走 UIHelper.ItemObtain.TryShowActvWindowPack 的 ChainPack 反查分支），Item 1211/1212 的 ObtainID 改指新行。
    号段：各分支 ItemObtain 最大 dev=100592、df11=100594 ⇒ 用 100595/100596。
  --puzzle：同步 df 43355c9f336（拼图组 115 第 5 格 11504 累计登录4天 → 累计完成情报50次），只 master 需要。
不做（用户 10-27）：101044 补 ItemRecycle；1212 回收补偿改钻×100（未定）。
"""
import io, sys, os

WT = sys.argv[1]
T = os.path.join(WT, 'gdconfig', 'tsv')


def load(name):
    with io.open(os.path.join(T, name), encoding='utf-8', newline='') as f:
        return f.read().split('\n')


def save(name, lines):
    with io.open(os.path.join(T, name), 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(lines))


def row_of(lines, key, col=0):
    hit = [i for i, l in enumerate(lines) if l.split('\t')[col:col + 1] == [key]]
    assert len(hit) <= 1, (key, hit)
    return hit[0] if hit else None


def append_row(lines, new):
    # 文件末尾可能是空行，插在最后一个非空行之后
    k = len(lines)
    while k > 0 and lines[k - 1] == '':
        k -= 1
    lines.insert(k, new)


# ---- ItemObtain 新增 100595 / 100596 ----
io_lines = load('ItemObtain__ItemObtain.tsv')
for new_id, src_id, note, icon in (
        ('100595', '100522', '26万圣节-节日扭蛋币-扭蛋机礼包链713', None),
        ('100596', '100508', '26万圣节-高级扭蛋券-扭蛋机礼包链713', 'DK_img_Activity_halloween_gacha_icon')):
    if row_of(io_lines, new_id) is not None:
        continue
    src = io_lines[row_of(io_lines, src_id)].split('\t')
    hdr = next(l for l in io_lines if l.startswith('ID\t')).split('\t')
    c = {n: j for j, n in enumerate(hdr) if n}
    r = list(src)
    r[0], r[c['备注']] = new_id, note
    r[c['ObtainType']], r[c['Value']] = '10', '13042|13043|13044'
    r[c['ObtainDesc']] = '通过活动获取'
    if icon:
        r[c['ObtainIcon']] = icon
    append_row(io_lines, '\t'.join(r))
save('ItemObtain__ItemObtain.tsv', io_lines)

# ---- Item 1211/1212 ObtainID ----
it = load('Item__Item.tsv')
hdr = next(l for l in it if l.startswith('ID\t')).split('\t')
oc = hdr.index('ObtainID')
for iid, old, new in (('1211', '100522', '100595'), ('1212', '100508', '100596')):
    i = row_of(it, iid)
    r = it[i].split('\t')
    assert r[oc] in (old, new), (iid, r[oc])
    r[oc] = new
    it[i] = '\t'.join(r)
save('Item__Item.tsv', it)

# ---- i18n ----
tx = load(os.path.join('i18n', 'Text__Text.tsv'))


def first_with_cn(cn, prefer_key=None):
    for l in tx:
        p = l.split('\t')
        if len(p) > 3 and p[3] == cn and (prefer_key is None or prefer_key in p[0].split('|')):
            return p
    raise SystemExit('找不到文案源行: %s' % cn)


keys_have = {k for l in tx for k in l.split('\t')[0].split('|')}
for key, cn, pref in (
        ('TXT_ChainPack_Name_713', '高级扭蛋券礼包', 'TXT_Pack_Name_13042'),
        ('TXT_ItemObtain_ObtainName_100595', '节日扭蛋币', 'TXT_Item_Name_1211'),
        ('TXT_ItemObtain_ObtainName_100596', '高级扭蛋券', 'TXT_Item_Name_1212'),
        ('TXT_ItemObtain_ObtainDesc_100595', '通过活动获取', 'TXT_ItemObtain_ObtainDesc_101043'),
        ('TXT_ItemObtain_ObtainDesc_100596', '通过活动获取', 'TXT_ItemObtain_ObtainDesc_101043')):
    if key in keys_have:
        continue
    src = first_with_cn(cn, pref)
    append_row(tx, '\t'.join([key] + src[1:]))
save(os.path.join('i18n', 'Text__Text.tsv'), tx)

# ---- 拼图 11504（只 master）----
if '--puzzle' in sys.argv:
    # 逐字节取 df 提交里那一行（含行尾 \t），不手写
    import subprocess
    df = subprocess.run(['git', '-C', r'C:\x3-project', 'show',
                         '43355c9f336:gdconfig/tsv/ActvPuzzle__ActvPuzzleTask.tsv'],
                        capture_output=True).stdout.decode('utf-8').split('\n')
    new = df[row_of(df, '11504')]
    pz = load('ActvPuzzle__ActvPuzzleTask.tsv')
    i = row_of(pz, '11504')
    assert pz[i] == new or pz[i].split('\t')[1] in ('累计登录{0}天', '累计完成情报{0}次'), repr(pz[i])
    pz[i] = new
    save('ActvPuzzle__ActvPuzzleTask.tsv', pz)
print('done', WT)
