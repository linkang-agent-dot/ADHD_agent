# -*- coding: utf-8 -*-
"""录屏验收视频生成器：左 = 实机画面，右 = 标注面板（标题 / 当前状态大字 / 说明 / 黄框特写 / 事件时间线 / 规则）。

为什么：用户 10-10 给的验收范式（「主界面任务条提示」那张）——光截图 + 文字清单，看的人得来回对照；
左右并排 + 黄框特写 + 时间线，一眼知道「看哪、该发生什么、实际发生了什么」，改 BUG 直接按这个对。

输入：一个 JSON（见下），每个 step 一张实机截图（1080×1920 竖屏，Unity ScreenCapture 即可）。
输出：<out>/frames/NN.png（合成帧） + <out>/review.mp4（每帧停 hold 秒，需要 ffmpeg） + <out>/review.gif（兜底）。

JSON 结构：
{
  "title": "公会远航赛 · 任务板",            // 右上大标题（全程不变）
  "rules": ["选中格子才出详情面板", "..."],   // 右下规则区（全程不变，可空）
  "hold": 2.5,                              // 每步停留秒数（可被 step.hold 覆盖）
  "steps": [
    {
      "shot": "frames_raw/01.png",          // 实机截图路径（相对 JSON 所在目录）
      "state": "打开任务页",                 // 右侧绿色大字：这一步在干嘛
      "note": "② 点格子：底部出详情面板",      // 状态下的小字说明
      "box": [100, 1500, 880, 300],          // 黄框特写区域（截图像素坐标 x,y,w,h），可省略
      "caption": "详情面板特写（黄框）",       // 特写下方说明
      "verdict": "ok" | "bug" | "warn",     // 可省；bug=红【BUG】 warn=橙【待优化】 ok=绿【通过】
      "issue": "面板盖住第 4 行",             // verdict 非 ok 时写问题
      "hold": 3
    }
  ]
}
时间线：自动按 step 顺序生成「t秒 state」列表，当前步高亮黄、已过绿、未到灰（同用户范式）。

用法：python x3_review_video.py <spec.json> <out_dir> [--no-video]
"""
import json, os, subprocess, sys, shutil
from PIL import Image, ImageDraw, ImageFont

W, H = 2000, 1740
LEFT_W = 938
BG = (24, 24, 27)
FONT = 'C:/Windows/Fonts/msyh.ttc'
FONT_B = 'C:/Windows/Fonts/msyhbd.ttc'
GREEN, YELLOW, GREY, WHITE, RED, ORANGE = (110, 220, 70), (240, 196, 40), (130, 130, 130), (225, 225, 225), (240, 80, 70), (245, 150, 50)


def font(sz, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, sz)


def wrap(draw, text, f, width):
    if '\n' in text:  # 说明里的显式换行：逐段折行（PIL 不量多行文本）
        return [ln for part in text.split('\n') for ln in (wrap(draw, part, f, width) or [''])]
    lines, cur = [], ''
    for ch in text:
        if draw.textlength(cur + ch, font=f) > width:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def render(spec, base, idx, times):
    st = spec['steps'][idx]
    img = Image.new('RGB', (W, H), BG)
    shot = Image.open(os.path.join(base, st['shot'])).convert('RGB')
    sw = LEFT_W
    sh = round(shot.height * sw / shot.width)
    if sh > H:
        sh = H
        sw = round(shot.width * sh / shot.height)
    img.paste(shot.resize((sw, sh), Image.LANCZOS), ((LEFT_W - sw) // 2, (H - sh) // 2))
    d = ImageDraw.Draw(img)
    x0, y = LEFT_W + 40, 18
    rw = W - x0 - 30
    d.text((x0, y), spec.get('title', ''), font=font(46), fill=WHITE)
    y += 78
    d.text((x0, y), st.get('state', ''), font=font(68, True), fill=GREEN)
    y += 108
    if st.get('note'):
        for ln in wrap(d, st['note'], font(32), rw):
            d.text((x0, y), ln, font=font(32), fill=GREEN)
            y += 46
    v = st.get('verdict')
    if v:
        tag, col = {'ok': ('【通过】符合预期', GREEN), 'bug': ('【BUG】', RED), 'warn': ('【待优化】', ORANGE)}[v]   # 雅黑没有 ✓✗⚠ 字形，会画成方框
        d.text((x0, y + 8), tag, font=font(46, True), fill=col)
        y += 70
        if st.get('issue') and v != 'ok':
            for ln in wrap(d, st['issue'], font(32), rw):
                d.text((x0, y), ln, font=font(32), fill=col)
                y += 46
    y += 16
    # 黄框特写：左侧原图画黄框 + 右侧放大
    if st.get('box'):
        bx, by, bw, bh = st['box']
        k = sw / shot.width
        ox = (LEFT_W - sw) // 2
        oy = (H - sh) // 2
        d.rectangle((ox + bx * k, oy + by * k, ox + (bx + bw) * k, oy + (by + bh) * k), outline=YELLOW, width=4)
        crop = shot.crop((bx, by, bx + bw, by + bh))
        cw = W - LEFT_W
        ch = min(380, round(bh * cw / bw))
        cw2 = round(bw * ch / bh)
        crop = crop.resize((cw2, ch), Image.LANCZOS)
        cx = LEFT_W + (W - LEFT_W - cw2) // 2
        img.paste(crop, (cx, y))
        d.rectangle((cx, y, cx + cw2 - 1, y + ch - 1), outline=YELLOW, width=4)
        y += ch + 14
        d.text((x0, y), st.get('caption', '特写（黄框）'), font=font(30), fill=GREY)
        y += 70
    # 事件时间线
    d.text((x0, y), '事件时间线（秒）', font=font(36), fill=WHITE)
    y += 56
    # 连拍时连续同名步骤合成一行（否则每帧占一行、列表溢出不滚动）；行数超出就以当前行为中心开窗
    rows = []  # [首步下标, 末步下标]
    for i, s in enumerate(spec['steps']):
        if rows and spec['steps'][rows[-1][0]].get('state') == s.get('state'):
            rows[-1][1] = i
        else:
            rows.append([i, i])
    cap = max(1, int((H - 60 - 46 * len(spec.get('rules', [])) - y) // 54))
    cur = next(k for k, (a, b) in enumerate(rows) if a <= idx <= b)
    start = min(max(0, cur - cap // 2), max(0, len(rows) - cap))
    for a, b in rows[start:start + cap]:
        col = YELLOW if a <= idx <= b else (GREEN if b < idx else GREY)
        vs = [spec['steps'][j].get('verdict') for j in range(a, b + 1)] if a <= idx else []
        mark = '  [BUG]' if 'bug' in vs else ('  [待优化]' if 'warn' in vs else '')
        d.text((x0 + 30, y), '%.1f  %s%s' % (times[a], spec['steps'][a].get('state', ''), mark), font=font(34), fill=col)
        y += 54
    # 规则
    rules = spec.get('rules', [])
    if rules:
        ry = H - 30 - 46 * len(rules)
        for r in rules:
            d.text((x0, ry), r, font=font(30), fill=(200, 200, 200))
            ry += 46
    return img


def main():
    spec_path, out = sys.argv[1], sys.argv[2]
    base = os.path.dirname(os.path.abspath(spec_path))
    spec = json.load(open(spec_path, encoding='utf-8'))
    hold = spec.get('hold', 2.5)
    holds = [s.get('hold', hold) for s in spec['steps']]
    times, t = [], 0.0
    for h in holds:
        times.append(round(t, 1))
        t += h
    fdir = os.path.join(out, 'frames')
    os.makedirs(fdir, exist_ok=True)
    paths = []
    for i in range(len(spec['steps'])):
        p = os.path.join(fdir, '%02d.png' % (i + 1))
        render(spec, base, i, times).save(p)
        paths.append(p)
    # gif 兜底（缩半）
    ims = [Image.open(p).resize((W // 2, H // 2), Image.LANCZOS) for p in paths]
    ims[0].save(os.path.join(out, 'review.gif'), save_all=True, append_images=ims[1:], duration=[int(h * 1000) for h in holds], loop=0)
    if '--no-video' not in sys.argv and shutil.which('ffmpeg'):
        lst = os.path.join(out, 'concat.txt')
        with open(lst, 'w', encoding='utf-8') as f:
            # ☠ ffmpeg concat 按「concat.txt 所在目录」解析相对路径：写相对 out 的路径，别写相对 cwd 的（会叠成 out/out/frames）
            rel = lambda p: os.path.relpath(p, out).replace('\\', '/')
            for p, h in zip(paths, holds):
                f.write("file '%s'\nduration %s\n" % (rel(p), h))
            f.write("file '%s'\n" % rel(paths[-1]))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-vf', 'scale=1500:-2,format=yuv420p',
                        '-r', '30', os.path.join(out, 'review.mp4')], check=True)
        os.remove(lst)
    print('frames:', len(paths), '->', out)


if __name__ == '__main__':
    main()
