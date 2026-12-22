"""Correct the existing video's water-contact geometry without regenerating motion.

The numerical FFmpeg remap is identity outside the upper-right water/line region.
Keep the original and all AI candidates; this writes a review candidate only.
"""
from pathlib import Path
import json
import subprocess
import numpy as np

case = Path(__file__).parent
out = case / 'fixed-water-media' / 'local-geometry-v1'
out.mkdir(exist_ok=True)
source = Path('C:/x3-project/client/Assets/Res/Video/VideoRes/FishingGame/AminaSternIdleV7.mp4')
destination = out / 'idle_fixed_water.mp4'
assert not destination.exists(), 'Preserve previous candidates'
w, h = 1080, 1920
old = np.array([871., 535.], dtype=np.float32)
target = np.array([w * .695, h * .341], dtype=np.float32)
delta = target - old
y, x = np.mgrid[:h, :w].astype(np.float32)

def smooth(v):
    t = np.clip(v, 0, 1)
    return t * t * (3 - 2 * t)

def weight(u, v):
    # Along the line, linear displacement keeps one continuous line from the
    # unchanged rod tip. The sea below the contact fades smoothly back to identity.
    vertical = np.where(v <= old[1], np.clip((v - 180.) / (old[1] - 180.), 0, 1),
                        1 - smooth((v - old[1]) / (900. - old[1])))
    horizontal = smooth((u - 500.) / 220.) * smooth((1080. - u) / 100.)
    return vertical * horizontal

# Invert the forward deformation F(p)=p+delta*weight(p). No source crop,
# composited still patch, or replacement character is introduced.
u, v = x.copy(), y.copy()
for _ in range(100):
    amount = weight(u, v)
    u = np.clip(x - delta[0] * amount, 0, w - 1)
    v = np.clip(y - delta[1] * amount, 0, h - 1)
assert np.max(np.abs(u[:, :500] - x[:, :500])) == 0
assert np.max(np.abs(v[900:] - y[900:])) == 0
for name, data in [('xmap.pgm', u), ('ymap.pgm', v)]:
    (out / name).write_bytes(f'P5\n{w} {h}\n65535\n'.encode('ascii') + np.rint(data).astype('>u2').tobytes())
args = ['ffmpeg', '-v', 'error', '-i', str(source), '-i', str(out/'xmap.pgm'), '-i', str(out/'ymap.pgm'),
        '-filter_complex', '[0:v][1:v][2:v]remap,scale=720:1280:flags=lanczos,fps=24[v]',
        '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(destination)]
result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
(out / 'encode.log').write_bytes(result.stdout)
assert result.returncode == 0, result.stdout.decode('utf-8', 'replace')
subprocess.run(['ffmpeg', '-v', 'error', '-i', str(destination), '-f', 'null', '-'], check=True)
probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(destination)]))
for label, timestamp in [('first', '0'), ('mid', '4'), ('last', '8')]:
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', timestamp, '-i', str(destination), '-frames:v', '1', str(out/(label+'.png'))], check=True)
(out/'geometry.json').write_text(json.dumps({'source': str(source), 'destination': str(destination), 'old_contact': old.tolist(),
    'target_contact': target.tolist(), 'delta': delta.tolist(), 'identity_below_y': 900, 'identity_left_of_x': 500,
    'decode_exit': 0, 'probe': probe, 'status': 'candidate_pending_visual_review'}, ensure_ascii=False, indent=2), encoding='utf-8')
print(destination, flush=True)
