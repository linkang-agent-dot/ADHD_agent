"""obtain 尾帧：至尊主画 + 已验收首帧（锁同一场景/机位）。用法: python make_jobs_kf2.py <S_start.png> <A_start.png>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_jobs_kf1 import C, S_SUP, A_SUP, STYLE, NOTXT
s_start, a_start = sys.argv[1], sys.argv[2]
CH2 = ("The FIRST reference image is the character's approved supreme design: she must match it EXACTLY — same face, hair, outfit, colors, trims, props, body proportions. "
       "The SECOND reference image is ONLY the background/scene and lighting to reuse: keep the same environment, same camera height and same color mood; "
       "do NOT copy the outfit from the second image. ")
jobs = []
def job(name, refs, prompt):
    jobs.append({"name": name, "tool": "generate_image", "timeout": 1200, "out_dir": os.path.join(C, "keyframes", name),
                 "params": {"prompt": prompt, "model": "gpt", "num_images": 2, "aspect_ratio": "portrait_16_9", "background": "opaque"},
                 "files": {"reference_images": refs}})
job("S_obtain_end", [S_SUP, s_start], STYLE + CH2 +
    "Final evolved form after a transformation: she rides her white reindeer with crystal ice antlers and navy-silver star harness, the reindeer rearing up on its hind legs in the same snowy Christmas forest clearing under the full moon and aurora, "
    "she raises the ice spear high, pink hair and the long navy-and-crimson layered skirt flowing dramatically, glittering frost particles and swirling snow around them, magical moonlight rim light. "
    "Rider and reindeer fully in frame, about 75% of frame height, centered, slightly low camera. Reindeer has exactly four legs and two antlers. " + NOTXT)
job("A_obtain_end", [A_SUP, a_start], STYLE + CH2 +
    "Final evolved form after a transformation: in the same frozen crystal palace hall with the giant glowing ice Christmas tree, she stands as the Eternal Winter Goddess, "
    "tall ice crystal crown, sheer flowing veil, crimson and gold bodice with high slit, translucent layered ice-crystal train, one hand raising the glowing golden-framed snowflake crystal orb, other hand on hip, "
    "long silver-white hair flowing, sparkling snowflakes and frost light swirling around her. Full body visible head to toe, about 72% of frame height, centered. " + NOTXT)
json.dump(jobs, open(os.path.join(C, "jobs", "kf2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(jobs))
