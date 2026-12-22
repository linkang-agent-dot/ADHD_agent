# -*- coding: utf-8 -*-
"""x3_sbs_finalize.py -- 抠像出来的 SBS -> 可落库的 X3 皮肤 SBS

背景：GRFal video_remove_background(veed / chroma) 导出的 SBS，左半是**黑底预乘**、
右半是 alpha。而 X3 现役皮肤 SBS(Res/Video/VideoRes/HeroSkin/*_sbs.mp4) 左半一律**白底**
(取样 252~255)，且 alpha 内部必须实心 —— 色键出的片子在角色**内部高对比线**(衣缝/发丝/
剑身)上会留半透明灰线，游戏里表现为"内部透出底色的细缝"。

本脚本一次修掉两件：
  1) 反预乘拿回真彩色 C = L / a，再按新 alpha 合成到白底
  2) 内部实心化：alpha>140 且 3x3 邻域最小值>100 的像素判为"内部" -> alpha 拉到 255，
     外轮廓羽化保留不动

验收(KB 皮肤视频 memory 一·五)：右半"中间灰"占比 <3% = 干净，>8% = 噪点要重压。
实测 玛琳娜 chroma 出片 4.77% -> 本脚本 2.09%。

用法：
  python x3_sbs_finalize.py <in_sbs.mp4> <out.mp4> <单半宽> <单半高> <fps> [white|black]
  第 6 参 black = 女仆俱乐部 idle 规格（Res/Video/HeroClubVideo/RoleF*_idle_sbs.mp4）：左半**黑底+直通色**
  （实测现役 102003/102090 左半透明处≈0、边缘色≈内部色 ⇒ 不预乘）；默认 white = 皮肤展示 SBS。2026-11-16 阿米娜 102004 idle 加。
  例：python x3_sbs_finalize.py marina_chromakey_sbs.mp4 marina_skin03_sbs.mp4 720 1280 24
之后必须再走工程压缩(会自动缩到 1216x1080 + 强制 30fps 防 loop 闪烁 X3NEW-514)：
  python C:/x3-project/client/Tools/VideoTools/compress_video.py -i <out.mp4> --no-backup
"""

import subprocess, sys, numpy as np
FF = r'C:/x3-project/client/Tools/VideoTools/ffmpeg/ffmpeg.exe'
src, dst, W, H, fps = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
BG = sys.argv[6] if len(sys.argv) > 6 else 'white'
FW = W*2; sz = FW*H*3
def mn3(a):                                   # 3x3 最小值（numpy-only）
    p = np.pad(a, 1, mode='edge'); out = p[1:-1,1:-1].copy()
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            out = np.minimum(out, p[1+dy:H+1+dy, 1+dx:W+1+dx])
    return out
rd = subprocess.Popen([FF,'-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'], stdout=subprocess.PIPE, bufsize=10**8)
wr = subprocess.Popen([FF,'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{FW}x{H}','-r',fps,'-i','-',
                       '-c:v','libx264','-crf','12','-preset','slower','-pix_fmt','yuv420p','-an','-movflags','+faststart',dst],
                      stdin=subprocess.PIPE)
n=0
while True:
    buf = rd.stdout.read(sz)
    if len(buf) < sz: break
    f = np.frombuffer(buf, np.uint8).reshape(H, FW, 3).astype(np.float32)
    L, R = f[:, :W], f[:, W:]
    A = R[:, :, 0]
    interior = (A > 140) & (mn3(A) > 100)      # 内部：本身较实 + 邻域也不空 → 判为实心
    A2 = np.where(interior, 255.0, A)
    a  = (A/255.0)[:, :, None]; a2 = (A2/255.0)[:, :, None]
    C  = np.where(a > 0.02, L/np.maximum(a, 1e-3), 255.0)   # 反预乘拿真彩色
    if BG == 'black':
        # 色键底噪 alpha 1~10 会被反预乘放大成青/白色块（11-16 阿米娜 idle 头几帧）⇒ alpha<12 清零，色只在 a>0.05 处出
        A2 = np.where(A2 < 12, 0.0, A2); a2 = (A2/255.0)[:, :, None]
        Lw = np.clip(np.where(a2 > 0.05, C, 0.0), 0, 255)   # 直通色，全透明处 0
    else:
        Lw = np.clip(C*a2 + 255.0*(1.0-a2), 0, 255)
    out = np.concatenate([Lw, np.repeat(A2[:, :, None], 3, axis=2)], axis=1).astype(np.uint8)
    wr.stdin.write(out.tobytes()); n += 1
wr.stdin.close(); wr.wait(); rd.wait()
print('frames', n, '->', dst)
