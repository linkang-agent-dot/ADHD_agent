import concurrent.futures, json, os, ssl, subprocess, sys, urllib.request

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
OUT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\tavern_A_final\ui_icons"
os.makedirs(OUT, exist_ok=True)

ICON_STYLE = (
    "Clean mobile game item icon sheet arranged strictly in an exact 2x2 grid on a solid uniform warm cream-parchment background (#F5E9CE) with generous blank margin around each centered object. "
    "High-detail polished 2.5D realistic game-item illustration (immediately recognizable to modern mobile players at small size, vibrant, clean silhouette, soft warm studio lighting, subtle drop shadow). "
    "STRICT: NO borders, NO dividing lines, NO text, NO labels, NO numbers, NO watermarks."
)

IMG_JOBS = [
    (
        "icons_care_2x2",
        "Exact 2x2 grid of 4 centered, instantly recognizable game item icons on solid #F5E9CE cream background: "
        "TOP-LEFT: a neatly folded thick fluffy white cotton bath towel. "
        "TOP-RIGHT: a classic polished wooden hair comb. "
        "BOTTOM-LEFT: a bright warm yellow porous bath sponge. "
        "BOTTOM-RIGHT: a folded cozy thick burgundy velvet cloak with plush brown fur trim. " + ICON_STYLE,
    ),
    (
        "icons_drinks_2x2",
        "Exact 2x2 grid of 4 centered, instantly recognizable game item icons on solid #F5E9CE cream background: "
        "TOP-LEFT: a clear glass bottle of plain cold water with water droplets. "
        "TOP-RIGHT: a warm steaming golden-brass mug filled with hot red spiced mulled wine, orange slice, cinnamon stick, and prominent curling white hot steam rising above it. "
        "BOTTOM-LEFT: a heavily frosted cold mug/glass brimming with iced drink and large glistening translucent ice cubes and frost. "
        "BOTTOM-RIGHT: a frosty blue wooden hand fan with icy snowflake mist (cold air). " + ICON_STYLE,
    ),
]

SFX_JOBS = [
    ("sfx_ui_click", "Short crisp wooden medieval game UI button tap click sound, clean responsive tactile pop", 0.5),
    ("sfx_wrong_buzz", "Short playful lighthearted game wrong-choice error buzzer thud sound, cute mobile game fail cue, not scary", 0.9),
]

def run_img(item):
    prefix, prompt = item
    cmd = [sys.executable, GEN, "--model", "gpt", "--num", "1", "--aspect", "1:1", "--prompt", prompt, "--out-dir", OUT, "--prefix", prefix]
    return prefix, subprocess.call(cmd)

def run_sfx(item):
    name, text, dur = item
    dest = os.path.join(OUT, f"{name}.mp3")
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        return name, 0
    params = {"text": text, "duration_seconds": dur, "prompt_influence": 0.5, "model": "elevenlabs"}
    p = subprocess.run([sys.executable, CALL_GRFAL, "--tool", "generate_sound_effect", "--params", json.dumps(params)], capture_output=True, text=True, encoding="utf-8")
    out = p.stdout
    data = json.loads(out[out.find("{"):])
    url = data.get("result")
    if isinstance(url, list): url = url[0]
    elif isinstance(url, dict): url = url.get("url") or url.get("audio_url")
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), context=ctx) as r:
        open(dest, "wb").write(r.read())
    print("SAVED SFX:", dest, os.path.getsize(dest), flush=True)
    return name, 0

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    futs = [ex.submit(run_img, x) for x in IMG_JOBS] + [ex.submit(run_sfx, x) for x in SFX_JOBS]
    print("ASSETS_DONE:", [f.result() for f in futs])
