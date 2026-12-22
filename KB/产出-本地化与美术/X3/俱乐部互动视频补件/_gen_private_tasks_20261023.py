# -*- coding: utf-8 -*-
"""10-23 万圣私密皮 104204/102205 俱乐部互动 9 支 × 2 的 x3-media 任务 json 生成（动作句沿用 10-10 露娜那版定稿措辞）。"""
import json, os, datetime, random, string
T = os.path.expanduser(r"~\.claude\skills\x3-media\state\tasks")
B = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\俱乐部互动视频补件"
SK = {
 "1042_104204": dict(dir="夜玫瑰私密_104204", bg="green", hex="#00B140", screen="SOLID CHROMA GREEN #00B140",
   ff="RoleF1042_104204_首帧_绿幕_1080x1440.png",
   who="a slender pale vampire woman with short black bob hair, small dark curved horns and a jeweled hair ornament on one side, red eyes, red lips, wearing a black lace bodysuit with a white ruffled lace jabot and a red gem at the neck, long black lace fingerless gloves, black lace thigh-high stockings with garter straps and black high heels. Her left hand rests on her hip; her right arm hangs relaxed at her side",
   free="her relaxed right arm (the arm hanging down on the viewer's left)", keep="The left hand stays on her hip the whole time, the horns and hair ornament stay on her head."),
 "1022_102205": dict(dir="阿迪娜私密_102205", bg="magenta", hex="#FF00FF", screen="SOLID MAGENTA #FF00FF",
   ff="RoleF1022_102205_首帧_品红幕_1080x1440.png",
   who="a woman with deep brown skin, a long dark braided high ponytail with a gold headband, gold hoop earrings, red lips, wearing a black leather corset bodysuit with a gold crescent pendant and choker, sheer dark stockings with garter straps, black strappy high heels, and a long sheer dark teal robe with gold rune trim draped open off her shoulders. Her right hand rests on her chest; her left arm extends down and out to the side, hand open",
   free="her extended left arm (the arm reaching out on the viewer's right)", keep="The right hand stays on her chest the whole time, the robe stays draped on her arms and does not fall off."),
}
ACT = {
 "idle": "almost perfectly still idle: only gentle breathing and a slow soft blink. NO wind: hair and robe hang naturally and do not blow or fly sideways. Her body does not rotate, sway or lean. She keeps exactly the starting pose the whole time; first and last frame identical for a seamless loop.",
 "greet": "she notices the viewer, smiles warmly and gives a graceful small nod with a slight curtsy-like dip, then straightens back into the starting pose. No big gestures.",
 "reject": "with a teasing smirk she shakes her head slightly and turns her face a little away as a playful refusal, then returns to the starting pose. Arms stay where they are.",
 "touch_head_low": "ONLY her head moves: she blinks, gives a small surprised smile and a slight tilt of the head, then returns to the starting pose. Both arms stay exactly where they are, no body movement.",
 "touch_head_high": "ONLY her head and hair move: she tilts her head to one side into the touch, closes her eyes for a moment with a happy blissful smile, then opens her eyes and looks back at the viewer in the starting pose. Both arms stay exactly where they are, no body movement, no big action. NO glow, NO light aura, NO magic effect.",
 "touch_hand_low": "ONLY {free} moves: she lifts that hand slightly toward the viewer in a gentle acknowledging gesture, then lowers it back to the starting pose. The other hand does not move. No turn, no big gesture, no body movement.",
 "touch_hand_high": "ONLY {free} moves: with a warm pleased smile she raises that hand gracefully, palm down toward the viewer as if offering it for a hand-kiss, holds it a moment, then lowers it back to the starting pose. The other hand does not move. No turn, no big action, no body movement.",
 "touch_body_low": "slightly startled, she draws her shoulders in a little shyly and glances away bashfully with a small blush, without stepping, then relaxes back into the starting pose. Feet stay planted, small movement only.",
 "touch_body_high": "confident and proud, she rolls her shoulders back and sways her hips once in a small elegant showy pose, then settles back into the starting pose. No turn, no step, feet stay planted.",
}
ids = []
now = datetime.datetime.now()
for i, (key, s) in enumerate([(k, v) for k, v in SK.items() for _ in ACT]):
    pass
n = 0
for key, s in SK.items():
    d = os.path.join(B, s["dir"]); ff = os.path.join(d, s["ff"])
    for act, a in ACT.items():
        n += 1
        tid = (now + datetime.timedelta(seconds=n)).strftime("%Y%m%d-%H%M%S-") + "".join(random.choices(string.hexdigits.lower()[:16], k=4))
        prompt = (f"Full-body 2D game character on a {s['screen']} background: {s['who']}. LOCKED static camera, no zoom, no pan, same framing and scale throughout. "
                  f"The clip STARTS and ENDS in exactly the pose of the first frame so it can cut back to an idle loop. She stays in place and stays fully inside the frame. "
                  f"Action in the middle: {a.format(free=s['free'])} {s['keep']} Keep her face, hairstyle, outfit, colours and body exactly as the first frame. "
                  f"Do NOT add ANY new object, prop, accessory, eyewear or jewelry, and do NOT remove any. Outfit stays exactly as the first frame, no extra clothing. "
                  f"Background stays perfectly flat solid {s['hex']}, no shadows, no floor, no gradient. No text.")
        out = f"RoleF{key}_{act}_{s['bg']}_v1.mp4"
        task = {"schema_version": 1, "task_id": tid, "status": "pending", "type": "game_video",
                "user_prompt": f"万圣私密 {key} 女仆俱乐部互动视频 {act}",
                "goal": f"{act}，首尾帧双锁同图，同装同人不morph，全程纯色幕{s['hex']}，后续本地色键转SBS",
                "params": {"model": "seedance", "prompt": prompt, "reference_images": [ff], "first_frame": ff, "last_frame": ff,
                           "ref_types": "首帧图像,尾帧图像", "duration_seconds": 5, "aspect_ratio": "3:4",
                           "output_dir": os.path.join(d, "视频源片"), "output_filename": out, "postprocess": "none",
                           "notes": "首帧1080x1440=3:4，首尾帧双锁同图；只提交：提交成功写 params._grfal_task_id 后即返回，由主会话 x3_media_batch_poll.py 下载；内容安全拒绝把原文写入 error，不要自行改写 prompt。"},
                "started_at": None, "finished_at": None,
                "result": {"saved_to": [], "candidates": [], "history_lines_appended": 0, "backend": None},
                "error": None, "retry_count": 0, "created_by": "main-agent"}
        os.makedirs(task["params"]["output_dir"], exist_ok=True)
        json.dump(task, open(os.path.join(T, tid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        ids.append((tid, key, act))
open(os.path.join(B, "_batch_private_20261023.tsv"), "w").write("\n".join("\t".join(x) for x in ids) + "\n")
print("\n".join(" ".join(x) for x in ids))
