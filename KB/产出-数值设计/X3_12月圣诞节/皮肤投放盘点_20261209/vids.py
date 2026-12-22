# 入场视频（SBS：左彩色右 alpha）→ 合成到深色底的小 mp4 + 封面帧；换装礼包展示视频直接压缩
import json, os, re, subprocess, sys
REPO, REF = 'C:/x3-project', 'origin/dev_festival'
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'demo', 'vid'); TMP = os.path.join(HERE, 'vid')
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
D = json.load(open(os.path.join(HERE, 'data.json'), encoding='utf-8'))
def dkpath(k):
    t = subprocess.run(['git', '-C', REPO, 'grep', '-h', '-A1', f'key: {k}$', REF, '--', 'client/Assets/Res/Config/DisplayKey/'], capture_output=True).stdout.decode('utf-8', 'replace')
    m = re.search(r'objPath: (.+)', t); return m.group(1).strip() if m else None
def pull(p, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 1000: return True
    ptr = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:client/{p}'], capture_output=True).stdout
    data = subprocess.run(['git', '-C', REPO, 'lfs', 'smudge'], input=ptr, capture_output=True).stdout if ptr.startswith(b'version https://git-lfs') else ptr
    if len(data) < 1000: return False
    open(dst, 'wb').write(data); return True
def ff(*a): return subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], capture_output=True).returncode == 0
res = {}
def do(tag, dk, sbs=None, h=540):
    p = dkpath(dk)
    if not p: res[tag] = None; print(tag, 'DK 未注册', file=sys.stderr); return
    src = os.path.join(TMP, tag + '.mp4')
    if not pull(p, src): res[tag] = None; print(tag, 'pull fail', file=sys.stderr); return
    if sbs is None: sbs = 'sbs' in p.lower()
    out, poster = os.path.join(OUT, tag + '.mp4'), os.path.join(OUT, tag + '.webp')
    if sbs:
        vf = (f'[0:v]split[a][b];[a]crop=iw/2:ih:0:0[rgb];[b]crop=iw/2:ih:iw/2:0,format=gray[al];[rgb][al]alphamerge,scale=-2:{h}[fg];'
              f'color=c=0x1a2438:s=16x16[bg0];[bg0][fg]scale2ref[bg][fg2];[bg][fg2]overlay=shortest=1:format=auto,format=yuv420p[v]')
    else:
        vf = f'[0:v]scale=-2:{h},format=yuv420p[v]'
    ok = ff('-i', src, '-filter_complex', vf, '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'medium', '-t', '15', '-crf', '30', '-movflags', '+faststart', out)
    if ok: ff('-ss', '1.5', '-i', out, '-frames:v', '1', '-c:v', 'libwebp', '-quality', '75', poster)
    res[tag] = dict(v=f'vid/{tag}.mp4', p=f'vid/{tag}.webp') if ok else None
    print(tag, 'ok' if ok else 'ffmpeg fail', round(os.path.getsize(out) / 1024) if ok else '', file=sys.stderr)
for hh in D['heroes']:
    if hh['video']: do('e' + hh['id'], hh['video'])
do('t104305', 'DK_video_frost_skin05_chroma_transition_sbs')
do('p2081008', 'DK_video_skin_pack_frost_xmaspine', sbs=False, h=640)
do('p2081012', 'DK_video_skin_pack_elysia_icesilver', sbs=False, h=640)
json.dump(res, open(os.path.join(HERE, 'vids.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
