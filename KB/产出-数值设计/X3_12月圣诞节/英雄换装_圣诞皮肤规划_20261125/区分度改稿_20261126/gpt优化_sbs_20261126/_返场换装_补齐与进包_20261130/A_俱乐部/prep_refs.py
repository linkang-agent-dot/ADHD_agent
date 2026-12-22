"""1) 原皮锚点：原皮现役 idle 首帧（RGB+alpha）→ #555555 灰底 → 1080x1440（= 上一轮 make_anchor.py 做法），作为图生图的底图。
2) 效果图参考：FA/FB 绿幕本地 chroma_key（x3-media/scripts/chroma_key.py）；LS/LN/YM 带场景背景，交 GRFal remove_background（另建 task）。
   去背后统一铺 #555555 灰底，只当配色/材质参考喂给图生图。路径一律正斜杠。"""
import json, subprocess, sys, cv2, numpy as np
from pathlib import Path
from PIL import Image
R = Path(__file__).parent; REF = R / 'references'; REF.mkdir(exist_ok=True)
SRC = Path('C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/英雄换装_圣诞皮肤规划_20261125/区分度改稿_20261126/gpt优化_sbs_20261126/_FINAL_圣诞双至尊资源整理/03_返场换装与活动')
SETS = {'LS': ('RoleF1043_104301', '01_普通染色_高覆盖老皮/01_凌霜_104301_圣夜松翠_GPT.png'),
        'LN': ('RoleF1045_104502', '01_普通染色_高覆盖老皮/02_露娜_104502_霜夜星穹_GPT.png'),
        'YM': ('RoleF1042_104205', '01_普通染色_高覆盖老皮/03_夜玫瑰_104205_圣夜绯绒_GPT.png'),
        'FA': ('RoleF1030_103001', '02_老圣诞返场_弗莱彻103001/01_弗莱彻_103001_换装A_霜夜雪莓_冰蓝_GPT绿幕.png'),
        'FB': ('RoleF1030_103001', '02_老圣诞返场_弗莱彻103001/02_弗莱彻_103001_换装B_曜夜甜心_黑金_GPT绿幕.png')}
CK = Path('C:/Users/linkang/.agents/skills/x3-media/scripts/chroma_key.py')


def on_grey(rgba):
    bg = Image.new('RGBA', rgba.size, '#555555'); bg.alpha_composite(rgba); return bg.convert('RGB')


man = {}
for code, (orig, eff) in SETS.items():
    c = cv2.VideoCapture((R / 'source_orig' / f'{orig}_idle_sbs.mp4').as_posix()); ok, f = c.read(); c.release(); assert ok
    f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
    rgba = np.dstack([f[:, :810], f[:, 810:, 0]]).astype(np.uint8)
    rgba = Image.fromarray(cv2.resize(rgba, (1080, 1440), interpolation=cv2.INTER_LANCZOS4), 'RGBA')
    rgba.save(REF / f'{code}_orig_idle_rgba.png'); on_grey(rgba).save(REF / f'{code}_orig_idle_anchor.png')
    man[code] = {'orig_idle': (R / 'source_orig' / f'{orig}_idle_sbs.mp4').as_posix(), 'effect_src': (SRC / eff).as_posix()}
    if code in ('FA', 'FB'):
        out = REF / f'{code}_effect_cutout.png'
        subprocess.run([sys.executable, CK.as_posix(), '--in', (SRC / eff).as_posix(), '--out', out.as_posix()], check=True, capture_output=True)
        on_grey(Image.open(out).convert('RGBA')).save(REF / f'{code}_effect_ref.png'); man[code]['effect_cutout'] = 'chroma_key local'
(R / 'refs_manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding='utf-8'); print('ok')
