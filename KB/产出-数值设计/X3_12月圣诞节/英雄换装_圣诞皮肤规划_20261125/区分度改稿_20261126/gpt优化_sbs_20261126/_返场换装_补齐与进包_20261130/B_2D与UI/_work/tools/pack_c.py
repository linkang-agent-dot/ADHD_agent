"""活动 C（凌霜圣夜松翠换装礼包）入包件：弹窗外框 / 礼包视频 / 封面首帧 / 切配色过场原片裁切。
规格以黑五哈妮黑金 2081007 现役件为准（见 README）。"""
import os, subprocess, glob, json
import numpy as np
from PIL import Image

BS = chr(92)
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
REF = B + '/_现役参考'
SRC = os.path.dirname(os.path.dirname(B)) + '/_FINAL_圣诞双至尊资源整理/03_返场换装与活动/03_圣诞换装礼包活动_凌霜104301'
OUT = B + '/C_凌霜换装礼包'
os.makedirs(OUT, exist_ok=True)
os.makedirs(B + '/_work/pack', exist_ok=True)

def frame():
    """GPT 外框 1360x2048 → 现役 983x1600 画布。四角按统一比例缩放（不变形），只把 15%~85% 的中段竖向拉长补齐高度；
    外框落在现役同样的外接框 (0,1)-(972,1582)，右/下留同样的透明边。"""
    src = Image.open(glob.glob(SRC + '/03_*.png')[0]).convert('RGBA')
    a = np.array(src)[..., 3]; ys, xs = np.where(a > 0)
    src = src.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    tw, th = 973, 1582            # 现役外接框 bbox(0,1,972,1582)
    s = tw / src.width
    sc = src.resize((tw, round(src.height * s)), Image.LANCZOS)
    y0, y1 = round(sc.height * 0.15), round(sc.height * 0.85)
    mid = sc.crop((0, y0, tw, y1)).resize((tw, th - y0 - (sc.height - y1)), Image.LANCZOS)
    out = Image.new('RGBA', (tw, th))
    out.paste(sc.crop((0, 0, tw, y0)), (0, 0))
    out.paste(mid, (0, y0))
    out.paste(sc.crop((0, y1, tw, sc.height)), (0, y0 + mid.height))
    can = Image.new('RGBA', (983, 1600), (0, 0, 0, 0)); can.paste(out, (0, 1))
    p = OUT + '/LS_pack_popup_frame_983x1600.png'; can.save(p)
    return p, {'uniform_scale': round(s, 4), 'mid_band_stretch': round(mid.height / (y1 - y0), 4)}

def video():
    """10s 变装片 → 照现役 HoneyBlackGold_DressingAndCheer.mp4：608x1080 / 24fps / H.264 High / yuv420p / ~1.43Mbps / 无音轨。"""
    src = glob.glob(SRC + '/02_*10s.mp4')[0]
    p = OUT + '/LS_pack_video_608x1080_24fps.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-vf', 'fps=24,scale=608:1080:flags=lanczos,format=yuv420p',
                    '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-b:v', '1430k', '-maxrate', '2000k',
                    '-bufsize', '3000k', '-pass', '1', '-passlogfile', B + '/_work/pack/x264', '-f', 'mp4', 'NUL'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-vf', 'fps=24,scale=608:1080:flags=lanczos,format=yuv420p',
                    '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-b:v', '1430k', '-maxrate', '2000k',
                    '-bufsize', '3000k', '-pass', '2', '-passlogfile', B + '/_work/pack/x264', '-movflags', '+faststart', p], check=True)
    cover = OUT + '/LS_pack_cover_608x1080.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-frames:v', '1', cover], check=True)
    Image.open(cover).convert('RGB').save(cover)
    return p, cover

def transition_cut():
    """从 10s 片高潮段（丝带缠绕→变装完成）截 3.5s，作切配色过场原片（opaque），后续去背转 SBS。"""
    src = glob.glob(SRC + '/02_*10s.mp4')[0]
    p = B + '/_work/pack/LS_transition_cut_opaque.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '3.0', '-i', src, '-t', '3.5', '-an', '-c:v', 'libx264',
                    '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', p], check=True)
    return p

if __name__ == '__main__':
    fp, finfo = frame(); v, c = video(); t = transition_cut()
    print(json.dumps({'frame': fp, 'frame_info': finfo, 'video': v, 'cover': c, 'transition_cut': t}, ensure_ascii=False, indent=1))
