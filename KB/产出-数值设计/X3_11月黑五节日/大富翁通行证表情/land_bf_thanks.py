# -*- coding: utf-8 -*-
r"""黑五签到第 7 天「感恩节表情」BfThanks01 落库（只动 client，tsv / 16 语已在分支上，不改）。
照 land_bf_emotes.py 的 client 段：Gif/BfThanks01.bytes + Emoticons/Icon/icon_global_BfThanks01.png（meta 用 BfShopBag01 的模板换 guid），
DK 双写：Editor/Config/DisplayKey/Display_Emoticons.asset 追加 2 条；Res/Config/DisplayKey/Path_Emoticons.asset 按字母序同位插 keys/values。
目标 WT：D:/X3Worktrees/bf-thanks-emote-20261118（分支 feature/bf-coupon-2period-checkin-df-20261118b，MR !5806）。
用法：python -X utf8 land_bf_thanks.py
"""
import io, os, re, uuid, shutil, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
WT = 'D:/X3Worktrees/bf-thanks-emote-20261118/'; CL = WT + 'client/Assets/'
A = 'C:/ADHD_agent/KB/产出-本地化与美术/X3/黑五动态表情_20261019/'
RES = 'BfThanks01'; TPL = 'BfShopBag01'

allg = subprocess.run(['git', '-C', WT, 'grep', '-h', '-o', '^guid: [0-9a-f]*', 'HEAD', '--', 'client/Assets'],
                      capture_output=True, text=True).stdout
used = set(x.split()[-1] for x in allg.split('\n') if x)
def ng():
    while True:
        g = uuid.uuid4().hex
        if g not in used: used.add(g); return g

GIF = CL + 'Res/UI/Gif/'; ICO = CL + 'Res/UI/Spirits/Emoticons/Icon/'
mb = io.open(GIF + TPL + '.bytes.meta', encoding='utf-8').read()
mi = io.open(ICO + f'icon_global_{TPL}.png.meta', encoding='utf-8').read()
disp, newk = [], []
for dst, src, tpl, key, obj in [(GIF + RES + '.bytes', A + RES + '.bytes', mb, RES, f'Assets/Res/UI/Gif/{RES}.bytes'),
                                 (ICO + f'icon_global_{RES}.png', A + f'icon_global_{RES}.png', mi, f'icon_global_{RES}',
                                  f'Assets/Res/UI/Spirits/Emoticons/Icon/icon_global_{RES}.png')]:
    assert not os.path.exists(dst), dst
    shutil.copyfile(src, dst); g = ng()
    m = re.sub(r'^guid: [0-9a-f]+', 'guid: ' + g, tpl, count=1, flags=re.M)
    m = re.sub(r'spriteID: [0-9a-f]+', lambda _: 'spriteID: ' + uuid.uuid4().hex, m)
    io.open(dst + '.meta', 'w', encoding='utf-8', newline='\n').write(m)
    disp.append(f'  - key: {key}\n    type: Emoticons\n    desc: \n    guid: {g}\n    exportCode: 0\n'); newk.append(('DK_' + key, obj))

p = CL + 'Editor/Config/DisplayKey/Display_Emoticons.asset'; s = io.open(p, encoding='utf-8', newline='').read()
assert s.endswith('\n') and RES not in s
io.open(p, 'w', encoding='utf-8', newline='').write(s + ''.join(disp))

p = CL + 'Res/Config/DisplayKey/Path_Emoticons.asset'; s = io.open(p, encoding='utf-8', newline='').read()
for k, obj in newk:
    keys = re.findall(r'^    - (DK_\S+)$', s, re.M); assert k not in keys
    nxt = next(x for x in keys if x.lower() > k.lower())
    s = s.replace(f'    - {nxt}\n', f'    - {k}\n    - {nxt}\n', 1)
    s = s.replace(f'    - key: {nxt}\n', f'    - key: {k}\n      objPath: {obj}\n    - key: {nxt}\n', 1)
ks = re.findall(r'^    - (DK_\S+)$', s, re.M); vs = re.findall(r'^    - key: (DK_\S+)$', s, re.M)
assert ks == vs, 'Path keys/values 错位'
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok: 2 files + 2 meta + Display 2 + Path 2 ->', [k for k, _ in newk])
