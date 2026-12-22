"""Archive a stopped continuous capture; no connection to the Unity runtime."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_game_rec as rec
import x3_review_rec as review

parser = argparse.ArgumentParser()
parser.add_argument('case', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--title', required=True)
parser.add_argument('--steps', type=Path, help='Reviewed annotations; preserve capture timestamps and original steps.')
args = parser.parse_args()
assert (args.case / 'result.json').is_file()
assert not args.output.exists(), 'Preserve existing final files; use a new version.'
steps = json.loads((args.steps or args.case / 'steps.json').read_text(encoding='utf-8'))
args.output.parent.mkdir(parents=True, exist_ok=True)
raw = args.case / 'continuous.mp4'
print(rec.build(str(args.case / 'raw'), str(raw), fps=30), flush=True)
print(review.compose(str(raw), steps, str(args.output), title=args.title,
      rules=['3080服／30978，真实连续录屏', 'QA配置与奖品；不作正式投放放行',
             '步骤与服务端、持久化证据配套查看']), flush=True)
probe = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format',
                        '-of', 'json', str(args.output)], capture_output=True, check=True)
info = json.loads(probe.stdout)
stream = next(s for s in info['streams'] if s['codec_type'] == 'video')
assert stream['codec_name'] == 'h264' and stream['pix_fmt'] == 'yuv420p'
assert stream['color_range'] == 'tv' and stream['r_frame_rate'] == '30/1'
assert (stream['width'], stream['height']) == (2000, 1740)
subprocess.run(['ffmpeg', '-v', 'error', '-i', str(args.output), '-f', 'null', '-'], check=True)
frames = sorted((args.case / 'raw').glob('f_*.jpg'))
span = (int(frames[-1].stem[2:]) - int(frames[0].stem[2:])) / 1000
verification = {'case': str(args.case), 'file': str(args.output),
    'sha256': hashlib.file_digest(args.output.open('rb'), 'sha256').hexdigest(),
    'source_frames': len(frames), 'source_span_seconds': span,
    'source_fps': len(frames) / span, 'ffprobe': info,
    'full_decode_exit': 0, 'visual_review': 'PENDING'}
args.output.with_suffix('.verification.json').write_text(
    json.dumps(verification, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k:v for k,v in verification.items() if k != 'ffprobe'}, ensure_ascii=False), flush=True)
