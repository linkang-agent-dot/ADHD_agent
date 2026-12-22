# -*- coding: utf-8 -*-
"""X3 英雄卡(半身像 Role_C_* 308x420) 头部基线对齐 —— 量测 / 出审核表 / 落盘三段分离。

## 规范（来自用户给的 21 格总览图，基准 = 该图 #01 格）
在 308x420 画布上：
    发顶 y = 44    (10.5% H)
    下巴 y = 157   (37.6% H)
    头高    = 113 px  (= 157 - 44)
下巴是对齐锚点，发顶只是参考 —— **等比缩放 + 下巴对齐**，不拉伸、不动水平。
推论：头高缩到 113 且下巴落在 157，发顶自动落在 44，三个数一起满足。

    scale = 113 / 当前头高
    缩放后把下巴平移到 y=157（以下巴为锚，不是脚底/底边为锚 —— 与海妖对话立绘
    那套「底边对齐、只平移」的做法不同，别套错脚本）

## 为什么不直接套 hero_skin_derive.py
那个脚本是「从透明主稿**派生**三件」，构图靠 --card-body-ratio 之类比例参数。
本脚本是对**已存在**的英雄卡做基线校正：输入输出都是 308x420 成品，
唯一自由度是缩放系数与下巴落点。两者互补，别混用。

## ☠ 头号坑：下巴位置没法靠单个检测器定死
- haar 正脸框下边 ≈ 下巴，但侧脸/遮挡/大发饰会给出明显错的框
  （实测 Role_C_44_Skin02 只框出 25px 的「脸」，纯噪声）。
- alpha 行宽剖面的「脖子最窄处」在长发/披风/高领角色上根本不存在。
⇒ 本脚本**两个估计器都跑**，一致才算高置信；不一致只报不改，
   由人看审核表（带发顶/下巴横线的叠加图）拍板。
   **禁止**拿单一估计器结果批量落盘 —— 缩错系数是静默毁稿。

## ☠ 第二坑：缩完会留空档 —— 用末段延展补，不当缺陷（2026-09-20）
画布外没像素，下巴上提必在**底部**留透明空档（实测最重 66px）。
别因此判废：`extend_bottom` 取末段 K=40 行整体 LANCZOS 纵向拉伸填满。
判据 = 下沿 12 行占宽只差几像素 = 被画布切断的躯干，延展不造新结构。
不用复制单行：复制会在收窄衣料下沿造出一条突兀直边。

**不透明合成卡**（整幅带背景，alpha 几乎全 255，判据 `(alpha<16).mean() < 0.02`）
缩小时背景被烤进图里一起缩，除了底部还会**左右缩进**；同法用 `extend_sides`
取外侧末段列横向延展补边。→ **不透明卡不再默认跳过**（实测埃及壁画卡 23_Skin01 补边后纹样无拉花），
但这类卡补边后**必须目检**背景纹样。

## ☠ 第四坑：发顶含发量 ⇒ 任何含发顶的量都不能用来反解缩放
合规参考卡自己的头高横跳 **99~138px**（名义 113）。所以「颅顶被帽子挡住→
拿别的量按比例反推头高」必死：`(下巴-眼)/头高` 在参考卡上 0.305~0.448。
⇒ 正解 = **换锚量到「眼→下巴」脸长**（与发型无关），参考卡按各自已知 s
缩放后收敛到 40.6~50.7、**中位数 EYE_BASE=44.31**，缩放 = `44.31 / (下巴 - 眼线)`。
CSV 填了 `eye` 列、或 hairline 为空时自动走这条路。
否决过的反解路（别再试）：瞳距 IPD 对齐后 29.6~44.3 散得太开；
haar 眼睛 16 张参考只 7 张出有效眼对、比值 std 0.0632 噪声盖过信号。

用法：
    # 1) 量测 + 出自包含审核表（不改任何文件）
    python x3_herocard_head_align.py measure --dir <HeroCard目录> --out <报告.html> --csv <量测.csv>
    # 2) 对着审核表标尺人工读数，写一份 visual CSV（列：name,hair_v,chin_v,eye_v），重跑 measure
    python x3_herocard_head_align.py measure --dir <...> --visual <人工读数.csv> --csv <量测.csv> --out <报告.html>
    # 3) 按 CSV 落盘到暂存目录
    python x3_herocard_head_align.py apply --csv <量测.csv> --dst <暂存目录>

visual CSV 两条路（二选一，chin_v 总是必填）：
    hair_v 有值 ⇒ 按头高缩到 113（默认）
    hair_v 空 + eye_v 有值 ⇒ 按眼→下巴脸长缩到 EYE_BASE（颅顶被帽子/羽冠魁住时用）
落盘只写暂存目录 + 复制重试：Unity 会锁 .png，直写 Assets 会静默半途失败。
落盘后**必须量成品下巴是不是真落在 y=157**：人工读数会错且不报错
（实测三张至尊卡错了两张，成品只偏 13px）。
"""
import argparse
import base64
import csv
import glob
import io
import os
import shutil
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

SPEC_H = 420
SPEC_HAIRLINE = 44
SPEC_CHIN = 157
SPEC_HEAD_H = SPEC_CHIN - SPEC_HAIRLINE      # 113
ALPHA_TH = 10

# ☠ 第三坑：现役卡**不都是 308x420**，实测混有 306x418（占多数）。
# 规范给的 44/157/113 是 420 高下的绝对像素，直接套到 418 上会差 ~0.5px 并逐张漂。
# 一律按高度比例换算：hairline 10.476% / chin 37.381% / headH 26.905%。
HAIRLINE_R = SPEC_HAIRLINE / float(SPEC_H)
CHIN_R = SPEC_CHIN / float(SPEC_H)
HEAD_R = SPEC_HEAD_H / float(SPEC_H)

# 头高合理区间（占画布高比例）：实测现役头高 100~210px/420 = 24%~50%。
# 超出这个区间的估计值一律当检测失败——脖子估计器在无脖子角色上会给出
# 25px 的「头高」，换算出 x4.52 这种荒谬系数，必须在源头拦掉。
HEAD_R_MIN, HEAD_R_MAX = 0.18, 0.58

# 眼→下巴（脸长）基线：合规参考卡按各自已知 scale 缩放后的中位数。
# 用途 = 颅顶被头饰完全遮住、头高读不出来时的**替代锚量**（脸长与发型无关）。
# 来源实测：16 张参考卡 40.6~50.7，中位 44.31；不要改成均值（有两张离群拉高）。
EYE_BASE = 44.31

# 空档补齐：取末段多少行/列做整体拉伸
EXTEND_K = 40
OPAQUE_TH = 0.02        # (alpha<16) 占比低于此值 = 背景被烤进图里的不透明合成卡

try:
    import cv2
    _CASC = cv2.CascadeClassifier(
        os.path.join(cv2.data.haarcascades, 'haarcascade_frontalface_alt2.xml'))
except Exception:                                      # pragma: no cover
    cv2, _CASC = None, None


def load_rgba(path):
    return Image.open(path).convert('RGBA')


def row_widths(im):
    """每行的不透明像素数 + alpha 通道。"""
    a = np.array(im)[:, :, 3]
    return (a > ALPHA_TH).sum(1), a


def opaque_ratio(a):
    return float((a > 250).mean())


def hairline_of(widths, min_w=6):
    """发顶 = alpha 行宽第一次达到 min_w 的行。

    用 min_w 而不是 >0：滤掉羽饰/呆毛/抠图残渣那一两个像素的尖，
    否则发顶被顶高十几像素，缩放系数跟着错。
    """
    idx = np.where(widths >= min_w)[0]
    return int(idx[0]) if len(idx) else None


def chin_by_haar(im):
    """haar 正脸框下边当下巴。返回 (chin, 说明) 或 (None, 原因)。"""
    if _CASC is None:
        return None, 'no-cv2'
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    flat = Image.alpha_composite(bg, im).convert('RGB')
    g = cv2.cvtColor(np.array(flat), cv2.COLOR_RGB2GRAY)
    g2 = cv2.resize(g, (g.shape[1] * 2, g.shape[0] * 2), interpolation=cv2.INTER_CUBIC)
    faces = _CASC.detectMultiScale(g2, 1.05, 4, minSize=(40, 40))
    if not len(faces):
        return None, 'no-face'
    # 取最靠上的大框：半身像里脸必在上半部，靠下的命中多是衣饰纹理误检
    faces = sorted(faces, key=lambda r: (r[1], -r[2]))
    x, y, w, h = [int(v) // 2 for v in faces[0]]
    return y + h, 'haar face %dpx' % w


def chin_by_neck(widths, hairline, im_h):
    """脖子最窄处当下巴：头宽平台之后、肩线放宽之前的行宽极小值。

    只在「确实先收窄再放宽」时给值 —— 长发/披风角色没这个特征，宁可返回 None。
    """
    if hairline is None:
        return None, 'no-hairline'
    lo = hairline + int(im_h * 0.06)
    hi = min(len(widths) - 1, hairline + int(im_h * 0.55))
    if hi - lo < 10:
        return None, 'span-too-short'
    seg = widths[lo:hi].astype(float)
    head_plateau = seg[:max(3, len(seg) // 4)].max()
    j = int(np.argmin(seg))
    neck_w = seg[j]
    after = seg[j:]
    if neck_w >= head_plateau * 0.95:
        return None, 'no-narrowing'
    if after.max() <= neck_w * 1.15:
        return None, 'no-shoulder'
    return lo + j, 'neck %dpx' % int(neck_w)


def head_h_scale(head_h, H):
    """目标头高按画布高换算（画布不都是 420 高），返回缩放系数。"""
    return (HEAD_R * H) / head_h


def measure(path):
    im = load_rgba(path)
    W, H = im.size
    widths, a = row_widths(im)
    op = opaque_ratio(a)
    hair = hairline_of(widths)
    c_haar, n_haar = chin_by_haar(im)
    c_neck, n_neck = chin_by_neck(widths, hair, H)

    cands = [c for c in (c_haar, c_neck) if c is not None]
    if c_haar is not None and c_neck is not None:
        agree = abs(c_haar - c_neck) <= max(8, H * 0.025)
        conf = 'high' if agree else 'low'
        chin = int(round((c_haar + c_neck) / 2.0)) if agree else c_haar
    elif cands:
        conf, chin = 'mid', cands[0]
    else:
        conf, chin = 'none', None

    # 不透明合成卡：没有透明边距，缩放会把背景框一起缩，降级为需人工
    if op > 0.92:
        conf = 'opaque'

    head_h = (chin - hair) if (chin is not None and hair is not None) else None

    # 头高闸门：不在合理区间 = 检测失败，别拿它算系数
    if head_h is not None and not (HEAD_R_MIN <= head_h / float(H) <= HEAD_R_MAX):
        conf = 'bad-headh'

    # 顶边裁切：发顶就贴在第 0 行 ⇒ 头顶在画布外被切掉了，
    # 卡内量不出真头高（量到的是「可见部分」），缩放会越缩越错 ⇒ 交人工。
    clipped = hair is not None and hair <= 1 and widths[0] > 0
    if clipped:
        conf = 'top-clipped'

    scale = (head_h_scale(head_h, H) if (head_h and head_h > 0
                                         and conf not in ('bad-headh', 'top-clipped'))
             else None)
    return dict(name=os.path.basename(path), W=W, H=H,
                opaque=round(op, 3), clipped=int(bool(clipped)),
                hairline=hair, chin_haar=c_haar, chin_neck=c_neck,
                chin=chin, head_h=head_h,
                scale=round(scale, 4) if scale else None,
                conf=conf, note='%s / %s' % (n_haar, n_neck), path=path)


def content_box(a):
    """alpha bbox：返回 (top, bottom, left, right)，没有内容时返回 None。"""
    rows = np.where((a > ALPHA_TH).any(axis=1))[0]
    cols = np.where((a > ALPHA_TH).any(axis=0))[0]
    if not len(rows) or not len(cols):
        return None
    return int(rows[0]), int(rows[-1]), int(cols[0]), int(cols[-1])


def extend_bottom(arr, last_row, target_row, k=EXTEND_K):
    """把末段 k 行整体纵向拉伸，填掉底部透明空档。

    ☠ 不要复制单行：收窄的衣料下沿会出现一条突兀直边。整段拉伸保留原 taper，
    接缝处像素连续。判据见模块头「第二坑」。
    """
    src_top = max(0, last_row - k + 1)
    seg = arr[src_top:last_row + 1]
    new_h = target_row - src_top + 1
    if new_h <= seg.shape[0]:
        return arr
    im = Image.fromarray(seg, 'RGBA').resize((arr.shape[1], new_h), Image.LANCZOS)
    out = arr.copy()
    end = min(arr.shape[0], src_top + new_h)
    out[src_top:end] = np.array(im)[:end - src_top]
    return out


def extend_sides(arr, k=EXTEND_K):
    """不透明合成卡缩小后左右会缩进：取外侧末段 k 列横向拉伸补到画布边。

    只对 opaque 卡有意义（透明卡本来就该留透明边距）。补完必须目检背景纹样。
    """
    box = content_box(arr[:, :, 3])
    if box is None:
        return arr
    _, _, l, r = box
    H, W = arr.shape[0], arr.shape[1]
    out = arr.copy()
    if l > 0:
        seg = arr[:, l:l + k]
        nw = k + l
        im = Image.fromarray(seg, 'RGBA').resize((nw, H), Image.LANCZOS)
        out[:, 0:nw] = np.array(im)
    if r < W - 1:
        seg = arr[:, max(0, r - k + 1):r + 1]
        nw = k + (W - 1 - r)
        im = Image.fromarray(seg, 'RGBA').resize((nw, H), Image.LANCZOS)
        out[:, W - nw:W] = np.array(im)
    return out


def fill_gaps(im, src_im, opaque):
    """缩放锚定后补齐画布外缺的像素：底部必补，opaque 卡左右也补。

    返回 (新图, 补前底部空档px, 补后底部空档px)。
    """
    arr = np.array(im.convert('RGBA'))
    box, box0 = content_box(arr[:, :, 3]), content_box(np.array(src_im.convert('RGBA'))[:, :, 3])
    if box is None or box0 is None:
        return im, 0, 0
    H = arr.shape[0]
    b1, b0 = box[1], box0[1]
    # 原图本来就没顶到底边时，只补「因为上移而新增」的那部分
    gap = (H - 1 - b1) if b0 >= H - 1 else max(0, (H - 1 - b1) - (H - 1 - b0))
    if gap > 0:
        arr = extend_bottom(arr, b1, H - 1)
    if opaque:
        arr = extend_sides(arr)
    nb = content_box(arr[:, :, 3])
    return Image.fromarray(arr, 'RGBA'), gap, (H - 1 - nb[1]) if nb else 0


def scale_by_eye(eye, chin):
    """颅顶不可读时的替代缩放：眼→下巴脸长对 EYE_BASE。见模块头「第四坑」。"""
    face = chin - eye
    if face <= 0:
        return None
    return EYE_BASE / float(face)


def align(im, chin, scale):
    """等比缩放 + 下巴对齐到 y=SPEC_CHIN。画布尺寸不变，超出裁掉，空出补透明。"""
    W, H = im.size
    nw = max(1, int(round(W * scale)))
    nh = max(1, int(round(H * scale)))
    sc = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x = (W - nw) // 2                     # 水平保持原中心：规范只管纵向
    y = int(round(CHIN_R * H - chin * scale))
    canvas.paste(sc, (x, y), sc)          # paste 支持负坐标，alpha_composite 不支持
    return canvas


def overlay(im, hairline, chin, ruler=True, eye=None):
    """画实测/规范的发顶下巴横线 + 带刻度的标尺，供人眼验收与**直接读数**。

    标尺是关键：自动测下巴在风格化美术上不可靠（详见模块头「头号坑」），
    所以审核表的真正用途是让人对着刻度把真下巴 y 读出来、填回 CSV 的 chin 列。
    每 10px 一短刻度、每 50px 一长刻度带数字。颅顶被头饰挡住的卡还要读眼线（eye）。

    ☠ 规范基线必须**单独画**，不能夹在 `if y % N == 0` 的刻度循环里 ——
    44 和 157 都不是 5/10 的倍数，那样写两条基线会静默消失、验证图看着正常却没有基准。
    """
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    flat = Image.alpha_composite(bg, im).convert('RGB')
    a = np.array(flat)

    def line(y, col, x0=0, x1=None):
        if y is None:
            return
        y = int(y)
        if 0 <= y < a.shape[0]:
            a[y, x0:(x1 if x1 is not None else a.shape[1]), :] = col

    if ruler:
        for y in range(0, a.shape[0], 10):
            long = (y % 50 == 0)
            line(y, (150, 150, 150) if long else (215, 215, 215),
                 0, 18 if long else 9)

    line(HAIRLINE_R * im.height, (0, 160, 255))   # 规范发顶 蓝
    line(CHIN_R * im.height, (0, 200, 0))         # 规范下巴 绿
    line(hairline, (255, 140, 0))                 # 实测发顶 橙
    line(eye, (170, 0, 220))                      # 实测眼线 紫（脸长锚量用）
    line(chin, (255, 0, 0))                       # 实测下巴 红

    out = Image.fromarray(a)
    if ruler:
        d = ImageDraw.Draw(out)
        for y in range(0, out.height, 50):
            d.text((20, max(0, y - 5)), str(y), fill=(110, 110, 110))
    return out


def b64_thumb(im, h=380):
    w = max(1, int(im.width * h / im.height))
    buf = io.BytesIO()
    im.convert('RGB').resize((w, h), Image.LANCZOS).save(buf, 'JPEG', quality=86)
    return base64.b64encode(buf.getvalue()).decode()


FIELDS = ['name', 'W', 'H', 'opaque', 'clipped', 'hairline', 'eye', 'chin_haar', 'chin_neck',
          'chin', 'head_h', 'scale', 'conf', 'note', 'path']


def load_visual(path):
    """读人工读数 CSV -> {name: (hair, chin, eye)}。

    列：name, chin_v(必填), hair_v(可空), eye_v(可空)。
    hair_v 空 / eye_v 有值 ⇒ 走「眼→下巴」脸长锚量（颅顶被头饰挡住的卡），见模块头第四坑。
    """
    if not path:
        return {}
    out = {}
    with open(path, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            def num(k):
                try:
                    return int(float(r[k]))
                except (KeyError, TypeError, ValueError):
                    return None
            chin = num('chin_v')
            if chin is None:
                continue
            out[r['name']] = (num('hair_v'), chin, num('eye_v'))
    return out


def cmd_measure(a):
    pats = [a.pattern, a.pattern.replace('Skin', 'skin')]
    files = sorted(set(sum([glob.glob(os.path.join(a.dir, p)) for p in pats], [])))
    if not files:
        raise SystemExit('!! %s 里没匹配到 %s' % (a.dir, a.pattern))
    rows = [measure(p) for p in files]

    vis = load_visual(getattr(a, 'visual', None))
    for r in rows:
        if r['name'] in vis:
            hair, chin, eye = vis[r['name']]
            r.update(chin=chin, eye=eye, conf='visual', note='人工读数（标尺读出）')
            if hair is not None:
                r.update(hairline=hair, head_h=chin - hair)
                r['scale'] = round(head_h_scale(chin - hair, r['H']), 4)
            elif eye is not None:
                # 颅顶不可读：换锚量到眼→下巴脸长
                sc = scale_by_eye(eye, chin)
                r.update(hairline=None, head_h=None,
                         note='人工读数·眼→下巴脸长锚（颅顶被头饰遮住）')
                r['scale'] = round(sc, 4) if sc else None
            else:
                r['note'] = '人工读数缺 hair_v/eye_v，算不出缩放'
                r['scale'] = None
    if vis:
        print('人工读数覆盖 %d / %d 张' % (
            sum(1 for r in rows if r['conf'] == 'visual'), len(rows)))

    if a.csv:
        with open(a.csv, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            for r in rows:
                w.writerow(r)
        print('CSV  -> %s' % a.csv)

    if a.out:
        badges = {'high': '#1a7f37', 'mid': '#9a6700', 'low': '#cf222e',
                  'none': '#6e7781', 'opaque': '#8250df',
                  'bad-headh': '#6e7781', 'top-clipped': '#bf3989',
                  'visual': '#0969da'}
        cards = []
        for r in rows:
            im = load_rgba(r['path'])
            before = b64_thumb(overlay(im, r['hairline'], r['chin'], eye=r.get('eye')))
            after = ''
            if r['scale'] and r['chin'] is not None:
                after = b64_thumb(overlay(align(im, r['chin'], r['scale']), None, None))
            dev = ''
            if r['scale']:
                dev = '偏差 %+.1f%%' % ((r['scale'] - 1) * 100)
            cards.append(
                '<div class=c><div class=h>%s</div>'
                '<div class=m>发顶 %s ｜ 下巴 %s ｜ 头高 %s ｜ <b>x%s</b> %s '
                '｜ <span class=b style="background:%s">%s</span></div>'
                '<div class=m2>haar %s ／ neck %s ｜ %s ｜ 不透明 %.0f%%</div>'
                '<div class=p><img src="data:image/jpeg;base64,%s">%s</div></div>' % (
                    r['name'], r['hairline'], r['chin'], r['head_h'],
                    r['scale'] if r['scale'] else '-', dev,
                    badges[r['conf']], r['conf'],
                    r['chin_haar'], r['chin_neck'], r['note'], r['opaque'] * 100,
                    before,
                    ('<img src="data:image/jpeg;base64,%s">' % after) if after
                    else '<span class=na>测不到，无法出校正图</span>'))

        cnt = {}
        for r in rows:
            cnt[r['conf']] = cnt.get(r['conf'], 0) + 1
        summary = ' ｜ '.join('%s %d' % (k, v) for k, v in sorted(cnt.items()))
        html = (
            '<!doctype html><meta charset=utf-8><title>X3 英雄卡头部基线对齐审核</title>\n'
            '<style>body{font:13px/1.6 system-ui,"Microsoft YaHei";margin:16px;'
            'background:#f6f8fa;color:#111}h1{font-size:18px}'
            '.sum{background:#fff;border:1px solid #d0d7de;border-radius:8px;padding:12px;'
            'margin-bottom:14px}'
            '.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px}'
            '.c{background:#fff;border:1px solid #d0d7de;border-radius:8px;padding:8px}'
            '.h{font-weight:700}.m{margin:3px 0}.m2{color:#57606a;font-size:12px}'
            '.p{display:flex;gap:6px;margin-top:6px}'
            '.p img{height:380px;background:#fff;border:1px solid #eee}'
            '.b{color:#fff;padding:0 6px;border-radius:9px;font-size:11px}'
            '.na{color:#cf222e}code{background:#eef;padding:1px 4px}</style>\n'
            '<h1>X3 英雄卡 · 头部基线对齐审核表</h1>\n'
            '<div class=sum>规范（基准 = 总览图 #01 格）：发顶 <code>y=44</code>、'
            '下巴 <code>y=157</code>、头高 <code>113px</code>，等比缩放 + <b>下巴锚定</b>，'
            '不拉伸、不动水平。<br>每格左 = 现状（<span style="color:#e60">橙</span>实测发顶'
            '／<span style="color:red">红</span>实测下巴，'
            '<span style="color:#0af">蓝</span><span style="color:#0a0">绿</span>为规范线），'
            '右 = 按系数校正后。<br>共 %d 张：%s。<br>'
            '<b>high</b> = 两个估计器一致，可直接落盘；<b>low/none</b> = 分歧或测不到，'
            '先在本表核对红线再改；<b>opaque</b> = 带背景框的合成卡，缩放会连框一起缩，'
            '需单独处理；<b>top-clipped</b> = 头顶被画布切掉，卡内量不出真头高；'
            '<b>bad-headh</b> = 量出的头高不合理，检测失败。<br>☠ 低置信别照系数硬缩 —— 缩错是静默毁稿。</div>\n'
            '<div class=g>%s</div>' % (len(rows), summary, ''.join(cards)))
        with open(a.out, 'w', encoding='utf-8') as f:
            f.write(html)
        print('HTML -> %s  (%dKB, 图片全内嵌可单文件转发)'
              % (a.out, os.path.getsize(a.out) // 1024))

    print('\n%-28s %5s %5s %6s %8s  %s' % ('file', 'hair', 'chin', 'headH', 'scale', 'conf'))
    for r in rows:
        print('%-28s %5s %5s %6s %8s  %s' % (
            r['name'], r['hairline'], r['chin'], r['head_h'], r['scale'], r['conf']))
    return rows


def copy_with_retry(src, dst, tries=5):
    """Unity 锁 .png 时 copy 会间歇失败 —— 重试；到底失败就明确报出来，不静默跳过。"""
    for i in range(tries):
        try:
            shutil.copy2(src, dst)
            return True
        except PermissionError:
            time.sleep(0.6 * (i + 1))
    print('  !! 落盘失败（文件被占用）: %s' % dst)
    return False


def cmd_apply(a):
    stage = os.path.join(a.dst, '_stage')
    os.makedirs(stage, exist_ok=True)
    done = skipped = 0
    with open(a.csv, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            name = r['name']
            # opaque 卡不再默认跳过（补边已解决），但仍要求 conf=visual：
            # 自动测下巴不可靠，缩错系数 = 静默毁稿。
            if r.get('conf') != 'visual' and not a.force:
                print('  跳过（conf=%s，非人工读数；自动测下巴不可靠，'
                      '先读标尺填 --visual）: %s' % (r.get('conf'), name))
                skipped += 1
                continue
            def num(k):
                try:
                    return int(float(r[k]))
                except (KeyError, TypeError, ValueError):
                    return None

            chin, hair, eye = num('chin'), num('hairline'), num('eye')
            if chin is None:
                print('  跳过（下巴为空）: %s' % name)
                skipped += 1
                continue
            H = int(float(r['H']))
            basis = '头高'
            if hair is not None:
                head_h = chin - hair
                if head_h <= 0 or not (HEAD_R_MIN <= head_h / float(H) <= HEAD_R_MAX):
                    print('  跳过（头高 %s 不在合理区间，测量无效）: %s' % (head_h, name))
                    skipped += 1
                    continue
                scale = head_h_scale(head_h, H)
            elif eye is not None:
                # 颅顶被头饰遮住：换锚量到眼→下巴脸长（模块头第四坑）
                scale, basis = scale_by_eye(eye, chin), '眼→下巴'
                if not scale:
                    print('  跳过（眼线 >= 下巴，读数无效）: %s' % name)
                    skipped += 1
                    continue
            else:
                print('  跳过（既无发顶也无眼线，算不出缩放）: %s' % name)
                skipped += 1
                continue
            # ☠ 死区必须同时判两件事：缩放系数**和**下巴偏移。
            #   规范是「头高 113 + 下巴落 y=157」两个条件，只判 scale 会漏掉
            #   「头高刚好但整体偏低」的卡——Role_C_34_Skin02 头高 113(scale=1.000)
            #   但下巴在 y=195、比目标低 38px，只判 scale 就被当成免改放过去了。
            dy = CHIN_R * H - chin * scale          # 需要的纵向平移量
            if abs(scale - 1) < a.deadband and abs(dy) <= a.chin_tol:
                print('  复测免改（x%.3f、下巴偏移 %+.1fpx 均在死区内）: %s'
                      % (scale, dy, name))
                skipped += 1
                continue
            src = load_rgba(r['path'])
            out = align(src, chin, scale)
            # 画布外没像素 ⇒ 缩放/上移后底部（opaque 卡还有左右）会留空档，末段延展补满。
            opaque = float(r.get('opaque') or 0) > 0.92
            out, g0, g1 = fill_gaps(out, src, opaque)
            out.save(os.path.join(stage, name))
            flag = ''
            if g0:
                flag = ' 底空 %d→%d' % (g0, g1)
            if opaque:
                flag += ' [opaque 已补边·需目检背景纹样]'
            print('  OK %-28s x%.3f (%s)%s' % (name, scale, basis, flag))
            if g1 > 0:
                print('     !! 底部仍有 %dpx 空档，需人工处理' % g1)
            done += 1
    print('\n暂存 %d 张 -> %s（跳过 %d）' % (done, stage, skipped))
    print('目检通过后再往工程目录复制（copy_with_retry）；直写 Assets 会撞 Unity 文件锁。')
    print('☠ 目检必看两处：① 下巴是否落在 y=157（缩放/读数错了只偏几 px、不报错）'
          '② opaque 卡补边处背景纹样有没有被拉花。')


def main():
    p = argparse.ArgumentParser(description='X3 英雄卡(308x420) 头部基线对齐')
    sub = p.add_subparsers(dest='cmd', required=True)

    m = sub.add_parser('measure', help='量测 + 出审核表（不改任何文件）')
    m.add_argument('--dir', required=True)
    m.add_argument('--pattern', default='Role_C_*Skin*.png')
    m.add_argument('--out', default=None, help='自包含审核 HTML')
    m.add_argument('--csv', default=None, help='量测 CSV（核对后喂 apply）')
    m.add_argument('--visual', default=None,
                   help='人工读数 CSV（列 name,hair_v,chin_v）。'
                        '有此文件时以人工值为准、conf 记 visual —— '
                        '这是本工具的**推荐用法**，自动测下巴不可靠。')
    m.set_defaults(func=cmd_measure)

    ap = sub.add_parser('apply', help='按 CSV 落盘到暂存目录')
    ap.add_argument('--csv', required=True)
    ap.add_argument('--dst', required=True)
    ap.add_argument('--chin-tol', type=float, default=2.0,
                    help='下巴偏移容差(px)，与 --deadband 同时满足才算免改，默认 2')
    ap.add_argument('--deadband', type=float, default=0.02,
                    help='|scale-1| 小于此值视为「复测免改」，默认 0.02')
    ap.add_argument('--force', action='store_true',
                    help='连低置信（conf != visual）也落 —— 自动测下巴不可靠，危险')
    ap.set_defaults(func=cmd_apply)

    a = p.parse_args()
    a.func(a)


if __name__ == '__main__':
    main()
