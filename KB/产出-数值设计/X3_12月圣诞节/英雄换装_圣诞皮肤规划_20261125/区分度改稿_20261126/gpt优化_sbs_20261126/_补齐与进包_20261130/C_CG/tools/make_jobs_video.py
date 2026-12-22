"""4 支 CG × 每支 2 条候选（同 prompt 双发择优）。seadance25 / 9:16 / 720p / 带音。
用法: python make_jobs_video.py  (读取 keyframes/_approved.json)"""
import json, os
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = json.load(open(os.path.join(C, "keyframes", "_approved.json"), encoding="utf-8"))
STYLE = ("STYLE LOCK (whole video, every shot, especially close-ups): keep EXACTLY the 2D game-illustration semi-painted anime-influenced art style of the reference keyframes, "
         "clean outlines, painterly shading; NEVER turn photorealistic, NEVER live-action, NEVER 3D-render look, no realistic skin pores. "
         "The character's face, hair, outfit, colors and props stay identical to the keyframes in every frame; no costume elements appear or disappear except the described transformation. ")
NEG = ("Absolutely NO text, NO letters, NO subtitles, NO logo, NO watermark, NO UI. Only ONE character (plus her reindeer where described); no extra people, no extra limbs. ")
AUD = ("Audio: epic orchestral Christmas fantasy score with sleigh bells and choir-like pads (no lyrics), magical shimmer, wind and snow whoosh sound effects. NO voice, NO dialogue, NO speech, NO singing words. ")
jobs = []
def job(name, refs, types, dur, prompt):
    for k in (1, 2):
        jobs.append({"name": f"{name}_c{k}", "tool": "generate_video", "timeout": 1800,
                     "out_dir": os.path.join(C, "raw", name),
                     "params": {"prompt": prompt, "model": "seadance25", "ref_types": types, "aspect_ratio": "9:16",
                                "duration": dur, "resolution": "720p", "skip_prompt_enhance": True},
                     "files": {"reference_images": refs}})
job("samira_obtain", [ap["S_obtain_start"], ap["S_obtain_end"]], "首帧图像,尾帧图像", 12,
    "12-second full-screen transformation CG for a game, vertical 9:16, one continuous cinematic take. @Image 1 is the first frame, @Image 2 is the final frame. "
    "0-2s: Christmas Eve snowy pine forest under the full moon and aurora; she stands with her ice sword, camera slowly pushes in from a low angle, wind rises, snow begins to swirl around her. "
    "2-5s: she raises the ice sword toward the moon, moonlight and frost gather into a spiral of glittering ice crystals and snow around her body, the golden star ornaments on the pine trees flare brighter, "
    "a white reindeer with crystal ice antlers forms out of the swirling snow behind her. "
    "5-8s: a blinding burst of moonlit frost — backlit silhouette — her outfit flows into the long navy-and-crimson layered armored gown, the sword reforms into a long ice spear, she leaps onto the reindeer's back. "
    "8-12s: the reindeer rears up, she raises the spear high, snow explodes outward, the camera arcs and settles exactly on the final composition of @Image 2 and holds for the last second. "
    "Camera: dynamic but smooth, shallow depth of field, foreground snowflakes, motion blur on the burst. " + STYLE + NEG + AUD)
job("samira_promo", [ap["S_promo_start"]], "首帧图像", 10,
    "10-second hero promo trailer for a game skin, vertical 9:16, @Image 1 is the first frame. Three cuts: "
    "Shot 1 (0-3.5s): wide tracking shot, she rides the crystal-antlered white reindeer at full gallop down the snowy Christmas forest slope, snow spraying from the hooves, the camera tracks alongside, moon and aurora behind. "
    "Shot 2 (3.5-6s): medium close-up from a low side angle of her face and shoulders as she grips the ice spear, pink hair whipping in the wind, a frost glint runs along the spear blade, she gives a confident smile — keep her face exactly as in @Image 1, same illustrated style. "
    "Shot 3 (6-10s): the reindeer leaps high across the full moon, she thrusts the spear forward and a sweeping wave of frost light bursts out, lighting up all the golden star ornaments across the snowy forest below; "
    "they land on a snowy ridge, reindeer rears, she raises the spear in a heroic final pose, camera pulls back slightly and holds. Reindeer always has four legs and two crystal antlers. " + STYLE + NEG + AUD)
job("alicia_obtain", [ap["A_obtain_start"], ap["A_obtain_end"]], "首帧图像,尾帧图像", 12,
    "12-second full-screen transformation CG for a game, vertical 9:16, one continuous cinematic take. @Image 1 is the first frame, @Image 2 is the final frame. "
    "0-2s: grand frozen crystal palace hall on Christmas night, giant ice Christmas tree glowing behind her; the winter princess stands with a hand at her chest, camera slowly pushes in, snowflakes begin to drift and swirl. "
    "2-5s: she closes her eyes and opens her arms, the Christmas tree's star flares, ribbons of frost light and snowflakes spiral up around her like a blizzard, ice crystals grow across the floor, her cream ball gown begins to glow and dissolve into light. "
    "5-8s: a blinding burst of white-gold frost light — backlit silhouette — the gown re-forms into the crimson-and-gold bodice with the translucent layered ice-crystal train and sheer veil, a tall ice crystal crown forms on her head, "
    "a golden-framed snowflake crystal orb materializes above her palm. "
    "8-12s: she opens her eyes, raises the glowing orb, her long silver-white hair and veil flow, the camera arcs and settles exactly on the final composition of @Image 2 and holds for the last second. "
    "Camera: dynamic but smooth, shallow depth of field, foreground snowflakes. " + STYLE + NEG + AUD)
job("alicia_promo", [ap["A_promo_start"]], "首帧图像", 10,
    "10-second hero promo trailer for a game skin, vertical 9:16, @Image 1 is the first frame. Three cuts: "
    "Shot 1 (0-3.5s): low-angle slow push-in, she stands at the top of the grand ice staircase of the frozen palace on Christmas night, aurora sky, giant glowing ice Christmas tree beside the palace, heavy glittering snow, veil and hair flowing. "
    "Shot 2 (3.5-6s): medium close-up of her face and the golden snowflake crystal orb in her raised hand, the orb glows and snowflake light reflects in her eyes, a serene confident smile — keep her face and crown exactly as in @Image 1, same illustrated style. "
    "Shot 3 (6-10s): she lifts the orb high, a ring of frost light and snowflakes bursts outward, the whole palace and the giant Christmas tree light up in gold and icy blue, ice crystals bloom along the staircase; "
    "the camera pulls back to a full-body heroic final pose against the aurora and holds. " + STYLE + NEG + AUD)
json.dump(jobs, open(os.path.join(C, "jobs", "video.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(jobs))
