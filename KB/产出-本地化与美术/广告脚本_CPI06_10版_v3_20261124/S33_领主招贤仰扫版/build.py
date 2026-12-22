# S33 assemble: per-act video (speed ramps + UI overlays) -> concat -> 2-pass clean audio master
import subprocess, json, os, sys
from ui import *
FF = 'ffmpeg'


def run(a):
    r = subprocess.run(a, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        print(r.stderr[-3000:])
        sys.exit(1)
    return r.stderr


def act(src, vsegs, asegs, overlays, out, clean=False):
    """vsegs/asegs: [(start,end,speed)], overlays: [(png,t0,t1)]"""
    fc = []
    n = len(vsegs)
    for i, (s, e, sp) in enumerate(vsegs):
        fc.append(f"[0:v]trim={s}:{e},setpts=(PTS-STARTPTS)/{sp}[v{i}]")
    fc.append(''.join(f'[v{i}]' for i in range(n)) + f"concat=n={n}:v=1:a=0,fps=30,scale=720:1280:flags=lanczos,setsar=1,format=yuv420p[vb0]")
    for i, (s, e, sp) in enumerate(asegs):
        fc.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,atempo={sp},afade=t=in:d=0.012,afade=t=out:st={(e - s) / sp - 0.012:.3f}:d=0.012[a{i}]")
    post = "aresample=48000,aformat=channel_layouts=stereo"
    if clean:
        post = "highpass=f=85,afftdn=nr=16:nf=-28:tn=1,lowpass=f=13000,equalizer=f=3200:t=q:w=1:g=1.5," + post
    fc.append(''.join(f'[a{i}]' for i in range(len(asegs))) + f"concat=n={len(asegs)}:v=0:a=1,{post}[ao]")
    cmd = [FF, '-v', 'error', '-y', '-i', src]
    cur = 'vb0'
    for k, (png, t0, t1) in enumerate(overlays):
        cmd += ['-loop', '1', '-i', png]
        fc.append(f"[{cur}][{k + 1}:v]overlay=0:0:enable=between(t\\,{t0:.3f}\\,{t1 - 0.001:.3f})[vb{k + 1}]")
        cur = f'vb{k + 1}'
    dur = sum((e - s) / sp for s, e, sp in vsegs)
    cmd += ['-filter_complex', ';'.join(fc), '-map', f'[{cur}]', '-map', '[ao]', '-t', f'{dur:.3f}',
            '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-r', '30', '-c:a', 'pcm_s16le', out]
    run(cmd)
    print(out, round(dur, 3))
    return dur


def loud2pass(inp, out, fade_dur=None):
    err = run([FF, '-hide_banner', '-y', '-i', inp, '-vn', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'])
    j = json.loads(err[err.rindex('{'):err.rindex('}') + 1])
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.92")
    if fade_dur:
        af += f",afade=t=in:d=0.025,afade=t=out:st={fade_dur - 0.025:.3f}:d=0.025"
    run([FF, '-v', 'error', '-y', '-i', inp, '-vn', '-af', af, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', out])
    return j


def slim(left, right, col, prog):
    im = canvas()
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((19, 8, 702, 58), radius=8, fill=(34, 8, 14, 255) if col == RED else (24, 16, 12, 255), outline=col + (255,), width=3)
    d.text((32, 14), left, font=F(16), fill=col + (255,))
    w = d.textlength(right, font=F(16))
    d.text((688 - w, 14), right, font=F(16), fill=col + (255,))
    d.rounded_rectangle((32, 38, 689, 49), radius=5, fill=(12, 8, 10, 255))
    if prog > 0:
        d.rounded_rectangle((32, 38, 32 + int(657 * prog), 49), radius=5, fill=col + (255,))
    return im


os.makedirs('build', exist_ok=True)
S = lambda im, n: save(im, n, 'ui')
GR = (96, 220, 128)

# ---------- ACT 1 (reuse S15 v9 0-6.30) ----------
A1 = 6.30
ov1 = [(S(topbar('HERO SCAN', 'APPLICANT 1/3 · SCANNING...', GOLD, p), f'a1_bar{i}'), t0, t1)
       for i, (p, t0, t1) in enumerate([(0.2, 0, 1.0), (0.5, 1.0, 2.0), (0.8, 2.0, 3.033)])]
ov1.append((S(tag('SCAN UP'), 'a1_tag'), 0, 3.033))
act('ref/src_s15v9.mp4', [(0, A1, 1)], [(0, A1, 1)], ov1, 'build/act1.mov')

# ---------- ACT 2 (new: fake-knight thief) ----------
v2 = [(0.15, 3.30, 1.4), (3.30, 5.30, 1.1), (5.30, 7.70, 1.6)]
d1 = (3.30 - 0.15) / 1.4
tsp = d1 + (3.5 - 3.30) / 1.1
D2 = sum((e - s) / sp for s, e, sp in v2)
ov2 = [(S(slim('HERO SCAN', 'APPLICANT 2/3 · SCANNING...', GOLD, p), f'a2_bar{i}'), t0, t1)
       for i, (p, t0, t1) in enumerate([(0.2, 0, 0.8), (0.5, 0.8, 1.6), (0.8, 1.6, tsp)])]
ov2 += [(S(slim('DANGER!', 'THIEF!', RED, 1.0), 'a2_bar_red'), tsp, D2),
        (S(bubble(['Those were', 'gifts!!'], (450, 292, 690, 372)), 'a2_bubble'), d1 + (3.9 - 3.3) / 1.1, d1 + (5.25 - 3.3) / 1.1),
        (S(panel('THIEF DETECTED!', 'STOLEN SILVER FOUND!', RED), 'a2_panel'), tsp + 0.75, D2),
        (S(buttons('HIRE', 'REJECT'), 'a2_btn0'), tsp + 0.75, tsp + 1.3),
        (S(buttons('HIRE', 'REJECT', 1), 'a2_btn1'), tsp + 1.3, D2)]
act('clips/a2_thief_v1.mp4', v2, v2, ov2, 'build/act2_raw.mov', clean=True)

# ---------- ACT 3 (new: hooded dragon girl, v2 take) ----------
v3 = [(0.10, 2.05, 1.3), (3.10, 3.60, 1.0), (3.60, 4.20, 3.0), (4.20, 4.45, 1.0), (4.45, 5.20, 1.0), (5.20, 9.95, 1.25)]
a3 = [(0.10, 2.05, 1.3), (2.75, 3.70, 1.0), (4.45, 5.20, 1.0), (5.20, 9.95, 1.25)]
e1 = (2.05 - 0.10) / 1.3
e2 = e1 + 0.95
e3 = e2 + 0.75
D3 = e3 + (9.95 - 5.20) / 1.25
ov3 = [(S(slim('HERO SCAN', 'APPLICANT 3/3 · SCANNING...', GOLD, p), f'a3_bar{i}'), t0, t1)
       for i, (p, t0, t1) in enumerate([(0.2, 0, 0.6), (0.5, 0.6, 1.2), (0.8, 1.2, e1 + 0.5)])]
ov3 += [(S(slim('LEGEND FOUND!', 'DRAGON BLOOD!', GR, 1.0), 'a3_bar_green'), e1 + 0.5, D3),
        (S(bubble(['Just a traveler...', 'looking for work.'], (452, 100, 704, 180)), 'a3_bubble'), 0.55, e1),
        (S(panel('DRAGON BLOOD DETECTED!', 'TAIL · SCALES · HORNS — LEGENDARY HERO!', GR, bg=(8, 34, 18, 235)), 'a3_panel'), e1 + 0.5, e3),
        (S(buttons('REJECT', 'HIRE HER!'), 'a3_btn0'), e1 + 0.5, e2 + 0.1),
        (S(buttons('REJECT', 'HIRE HER!', 1, hlcol=(120, 226, 140)), 'a3_btn1'), e2 + 0.1, e3),
        (S(banner('YOU GOT A LEGEND!', 'HERO RECRUITED'), 'a3_banner'), e3 + 1.3, D3)]
act('clips/a3_dragon_v2.mp4', v3, a3, ov3, 'build/act3_raw.mov', clean=True)

# per-act loudness for the new acts (2-pass linear) so they sit with the reused acts
for n in ('act2', 'act3'):
    loud2pass(f'build/{n}_raw.mov', f'build/{n}_a.wav')
    run([FF, '-v', 'error', '-y', '-i', f'build/{n}_raw.mov', '-i', f'build/{n}_a.wav', '-map', '0:v', '-map', '1:a',
         '-c:v', 'copy', '-c:a', 'pcm_s16le', f'build/{n}.mov'])

# ---------- TAIL (T4875 upgrade + official end card, from S26A v3 18.233-end) ----------
run([FF, '-v', 'error', '-y', '-ss', '18.233', '-i', 'ref/src_s26a.mp4', '-vf', 'fps=30,scale=720:1280,setsar=1,format=yuv420p',
     '-af', 'aresample=48000,aformat=channel_layouts=stereo', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-c:a', 'pcm_s16le', 'build/tail.mov'])

# ---------- CONCAT ----------
parts = ['build/act1.mov', 'build/act2.mov', 'build/act3.mov', 'build/tail.mov']
cmd = [FF, '-v', 'error', '-y']
for p in parts:
    cmd += ['-i', p]
fc = ''.join(f'[{i}:v]setpts=PTS-STARTPTS[v{i}];[{i}:a]asetpts=PTS-STARTPTS[a{i}];' for i in range(4)) \
     + ''.join(f'[v{i}][a{i}]' for i in range(4)) + 'concat=n=4:v=1:a=1[v][a]'
cmd += ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
        '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'pcm_s16le', 'build/concat.mov']
run(cmd)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'build/concat.mov'],
                           capture_output=True, text=True).stdout)
j = loud2pass('build/concat.mov', 'build/master.wav', fade_dur=dur)
err = run([FF, '-hide_banner', '-y', '-i', 'build/master.wav', '-af', 'ebur128', '-f', 'null', '-'])
import re
I = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', err)[-1])
run([FF, '-v', 'error', '-y', '-i', 'build/master.wav', '-af', f'volume={-16 - I:.2f}dB', '-c:a', 'pcm_s16le', 'build/master16.wav'])
print('trim gain dB', round(-16 - I, 2))
run([FF, '-v', 'error', '-y', '-i', 'build/concat.mov', '-i', 'build/master16.wav', '-map', '0:v', '-map', '1:a',
     '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', 'build/S33_v1.mp4'])
print('acts', A1, round(D2, 3), round(D3, 3), 'total', dur, 'tsp', round(tsp, 3), 'e1', round(e1, 3), 'e2', round(e2, 3), 'e3', round(e3, 3))
print('master in', j)
