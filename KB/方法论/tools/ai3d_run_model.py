"""一条命令出一个 3D 模型的「面数探测 + 转台对照图 + 家园镜头站姿图」：python ai3d_run_model.py <glb|fbx> <输出目录> <前缀> [朝向修正度数，Tripo=-90]。"""
# driver: probe + turntable sheet + home-camera still for one model
# usage: python run_model.py <model> <outdir> <prefix> [face_deg] [extra blender args...]
import subprocess, sys, os, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
BL = r'D:\Tools\Blender\blender.exe'
model, out, pre = sys.argv[1], sys.argv[2], sys.argv[3]
face = sys.argv[4] if len(sys.argv) > 4 else '0'
extra = sys.argv[5:]
os.makedirs(out, exist_ok=True)

def bl(args):
    r = subprocess.run([BL, '-b', '--python', os.path.join(HERE, 'ai3d_blender_render.py'), '--', '--model', model, '--out', out] + args,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    for l in r.stdout.splitlines():
        if any(k in l for k in ('Traceback', 'Error', 'NORMALISED', 'ACTIONS')): print(l[:300])
    if r.returncode: print(r.stderr[-1500:])

probe = subprocess.run([BL, '-b', '--python', os.path.join(HERE, 'ai3d_probe.py'), '--', model], capture_output=True, text=True, encoding='utf-8', errors='replace')
info = [l for l in probe.stdout.splitlines() if any(k in l for k in ('MESH', 'ARM', 'ACTION', 'IMG', 'total'))]
open(os.path.join(out, f'{pre}_probe.txt'), 'w', encoding='utf-8').write('\n'.join(info))
print('\n'.join(info[-12:]))

bl(['--mode', 'turntable', '--prefix', pre, '--res', '640', '--face', face] + extra)
ims = [Image.open(f) for f in sorted(glob.glob(os.path.join(out, f'{pre}_turn_*.png')))]
cw = 360
sheet = Image.new('RGBA', (cw * len(ims), 640), (236, 236, 236, 255))
for i, im in enumerate(ims):
    x0 = (im.width - cw) // 2
    sheet.alpha_composite(im.crop((x0, 0, x0 + cw, 640)), (cw * i, 0))
sheet.convert('RGB').save(os.path.join(out, f'{pre}_turntable.jpg'), quality=92)
for f in glob.glob(os.path.join(out, f'{pre}_turn_*.png')): os.remove(f)
bl(['--mode', 'home', '--prefix', pre + '_home', '--res', '768', '--face', face, '--yaw', '-20'] + extra)
print('OK', out)
