import os, subprocess, sys

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
OUT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\tavern_A_final"
A7 = os.path.join(OUT, "A7_whisper_1.png")

PROMPT = (
    "Vertical 9:16 grounded AAA medieval-fantasy cinematic CG intimate close-up directly continuing the EXACT reference image. "
    "KEEP IDENTICAL: the exact silver-haired braided woman (F40, same face, silver braids, diamond silver earring, plush deep-burgundy velvet cloak with soft brown fur collar trim), "
    "the exact warm crackling orange stone hearth fireplace softly blurred on the far LEFT background, and the exact arched rain-streaked blue-night tavern window softly blurred in the upper-RIGHT background. "
    "COMPOSITION (Intimate Ear-Whisper Climax, natural face-to-face spatial continuity): "
    "Having leaned all the way forward across the candlelit tavern booth right beside the tavern keeper, the silver-haired woman occupies the center-left 75% of the frame in a close-up profile/three-quarter angle facing RIGHT. "
    "Her eyes are gently half-closed with a soft, warm, playful teasing smile as her lips lean inches from the tavern keeper's ear/cheek on the far RIGHT edge of the frame to whisper a secret. "
    "On the far right edge of the frame (only ~20% width, softly out-of-focus foreground), we see the side profile of the male tavern keeper's cheek, jawline, short dark hair, and left ear facing slightly toward her (NOT turned away showing his back!). "
    "Warm golden orange firelight from the left stone hearth illuminates her braided hair, fur collar, and flushed cheek with romantic shallow depth-of-field bokeh. "
    "Photorealistic AAA skin texture, natural lighting. NO text, NO speech bubble, NO UI, NO HUD, NO watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT,
    "--out-dir", OUT,
    "--prefix", "A8_ear_whisper_v2",
    "--ref", A7,
]
sys.exit(subprocess.call(cmd))
