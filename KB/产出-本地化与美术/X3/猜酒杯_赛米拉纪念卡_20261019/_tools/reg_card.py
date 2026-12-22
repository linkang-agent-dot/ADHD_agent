# 猜酒杯赛米拉纪念卡落库：图片 4 张 + 道具图标 + 视频（--video），双写 Display_*/Path_*（keys/values 同锚插入）。
# 照 KB\产出-数值设计\X3_万圣大富翁4期\reg_r2.py / reg_vid.py。卡号改了就改 CID 重跑（先 git checkout 掉旧条目）。
# usage: python reg_card.py <client_root> [--video]
import io, os, re, shutil, subprocess, sys, uuid

CID = 110
CL = sys.argv[1].rstrip('/\\') + '/Assets/'
SRC = r'C:/ADHD_agent/KB/产出-本地化与美术/X3/猜酒杯_赛米拉纪念卡_20261019/_FINAL/'
VID = r'C:/ADHD_agent/KB/产出-本地化与美术/X3/猜酒杯_赛米拉纪念卡_20261019/动态卡面/samira_t3_face2_dynamic.mp4'
U = CL + 'Resources/MemorialCardUpgrade/Samira/'
DESC = 'Memorial card %d %%s (Samira wine cup sommelier)' % CID

allg = subprocess.run(['git', '-C', 'C:/x3-project', 'grep', '-h', '-o', '^guid: [0-9a-f]*', 'origin/dev_festival', '--', 'client/Assets/Resources', 'client/Assets/Res'],
                      capture_output=True, text=True).stdout
used = set(x.split()[-1] for x in allg.split('\n') if x)


def ng():
    while True:
        g = uuid.uuid4().hex
        if g not in used:
            used.add(g)
            return g


def put(src, dst, meta_tmpl, sprite=True):
    assert not os.path.exists(dst), dst
    shutil.copyfile(src, dst)
    g = ng()
    m = re.sub(r'^guid: [0-9a-f]+', 'guid: ' + g, io.open(meta_tmpl, encoding='utf-8').read(), count=1, flags=re.M)
    if sprite:
        m = re.sub(r'spriteID: [0-9a-f]+', 'spriteID: ' + uuid.uuid4().hex, m)
    io.open(dst + '.meta', 'w', encoding='utf-8', newline='\n').write(m)
    return g


def register(ns, entries, disp_anchor, key_anchor):
    """entries: [(key_without_DK, guid, objPath, desc)]；Display 插在 disp_anchor 条目之后，Path keys/values 都插在 key_anchor 之后。"""
    p = CL + 'Editor/Config/DisplayKey/Display_%s.asset' % ns
    s = io.open(p, encoding='utf-8', newline='').read()
    a = '  - key: %s\n' % disp_anchor
    assert s.count(a) == 1, (p, disp_anchor)
    i = s.index(a)
    j = s.find('  - key:', i + len(a))
    j = len(s) if j < 0 else j
    blk = ''.join('  - key: %s\n    type: %s\n    desc: %s\n    guid: %s\n    exportCode: 0\n' % (k, ns, d, g) for k, g, _, d in entries)
    s = s[:j] + blk + s[j:]
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
    p = CL + 'Res/Config/DisplayKey/Path_%s.asset' % ns
    s = io.open(p, encoding='utf-8', newline='').read()
    a = '    - DK_%s\n' % key_anchor
    assert s.count(a) == 1, (p, key_anchor)
    i = s.index(a) + len(a)
    s = s[:i] + ''.join('    - DK_%s\n' % k for k, _, _, _ in entries) + s[i:]
    b = '    - key: DK_%s\n' % key_anchor
    i = s.index(b) + len(b)
    i = s.index('\n', i) + 1
    s = s[:i] + ''.join('    - key: DK_%s\n      objPath: %s\n' % (k, o) for k, _, o, _ in entries) + s[i:]
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
    ks = re.findall(r'^    - (DK_\S+)$', s, re.M)
    vs = re.findall(r'^    - key: (DK_\S+)$', s, re.M)
    print(ns, 'aligned', ks == vs, len(ks))


if '--video1' in sys.argv:  # 一阶动态卡面（v2 投放照卡 92 补的 dynamic1），锚在 face2 后面
    dst = CL + 'Res/Video/Memory/samira_t3_face1_dynamic.mp4'
    g = put(VID.replace('face2', 'face1'), dst, CL + 'Res/Video/Memory/nightrose_t2_face2_dynamic.mp4.meta', sprite=False)
    register('Video', [('video_memorial_card_%d_face1' % CID, g, 'Assets/Res/Video/Memory/samira_t3_face1_dynamic.mp4', DESC % 'face1 dynamic')],
             'video_memorial_card_%d_face2' % CID, 'video_memorial_card_%d_face2' % CID)
    sys.exit(0)

if '--video' in sys.argv:
    dst = CL + 'Res/Video/Memory/samira_t3_face2_dynamic.mp4'
    g = put(VID, dst, CL + 'Res/Video/Memory/nightrose_t2_face2_dynamic.mp4.meta', sprite=False)
    register('Video', [('video_memorial_card_%d_face2' % CID, g, 'Assets/Res/Video/Memory/samira_t3_face2_dynamic.mp4', DESC % 'face2 dynamic')],
             'video_memorial_card_95_face2', 'video_memorial_card_95_face2')
    sys.exit(0)

tmpl = U + 'samira_t2_face1.png.meta'
mem = []
for src, fn, key, d in [('samira_t3_face1_680x1024.png', 'samira_t3_face1.png', 'face1', 'face1'),
                        ('samira_t3_face2_680x1024.png', 'samira_t3_face2.png', 'face2', 'face2'),
                        ('samira_t3_memory_1.png', 'samira_t3_memory_1.png', 'memory1', 'memory1'),
                        ('samira_t3_memory_2.png', 'samira_t3_memory_2.png', 'memory2', 'memory2')]:
    g = put(SRC + src, U + fn, tmpl)
    mem.append(('img_memorial_card_%d_%s' % (CID, key), g, 'Assets/Resources/MemorialCardUpgrade/Samira/' + fn, DESC % d))
register('Memory', mem, 'img_memorial_card_92_memory2', 'img_memorial_card_95_memory2')

g = put(SRC + 'icon_card_image_%d.png' % CID, CL + 'Res/UI/Spirits/ItemIcons/icon_card_image_%d.png' % CID,
        CL + 'Res/UI/Spirits/ItemIcons/icon_card_image_93.png.meta')
register('Item', [('icon_card_image_%d' % CID, g, 'Assets/Res/UI/Spirits/ItemIcons/icon_card_image_%d.png' % CID, DESC % 'item icon')],
         'icon_card_image_95', 'icon_card_image_96')
