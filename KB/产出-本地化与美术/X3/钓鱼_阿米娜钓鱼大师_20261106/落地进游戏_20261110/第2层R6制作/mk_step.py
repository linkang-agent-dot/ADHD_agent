# -*- coding: utf-8 -*-
"""R6 串行链路：建一段的 x3-media task json（不派发，打印 task_id；派发由主 agent 起 media-worker）。
用法：
  python mk_step.py action <段名> <首帧png> "<动作描述>" [时长=5]
  python mk_step.py talk   <段名> <首帧png> <台词键 N1/N2/P3..>
  python mk_step.py wait   <段名> <首帧png>
  python mk_step.py lastframe <视频> <输出png>            # 取视频真实末帧（count_frames+select，防 -sseof 空帧）
"""
import datetime, json, os, secrets, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SEG = os.path.join(HERE, "段")
TASKS = os.path.expanduser(r"~\.claude\skills\x3-media\state\tasks")
LINES = json.load(open(os.path.join(HERE, "驱动", "台词清单.json"), encoding="utf-8"))

STYLE = ("STYLE LOCK: keep the exact semi-realistic painted illustration style of the first frame (realistic proportions, natural-size eyes, painted skin texture); "
         "NOT 3D, NOT Pixar, NOT cartoon, NOT anime. ")
KEEP = ("Same adult Amina, same face, plain bright red tricorne with thin gold edging, no emblem; TWO auburn braids, hoop earrings, loose white shirt, "
        "original red swimming costume, same coverage. Same sunset wooden pier by the sea, same colour grading and brightness as the first frame. "
        "Player only as hands/forearms/shoulder at the frame edge, never a face. ONE fishing rod. No new objects, no text or watermark.")


def tid():
    t = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
    time.sleep(1.05)
    return t


def save(t, user_prompt, params):
    d = {"schema_version": 1, "task_id": t, "status": "pending", "type": "general", "user_prompt": user_prompt,
         "goal": "阿米娜第2层 R6 链路段", "params": params, "started_at": None, "finished_at": None, "result": None,
         "error": None, "retry_count": 0, "created_by": "main-agent"}
    json.dump(d, open(os.path.join(TASKS, t + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(t)


def main():
    mode = sys.argv[1]
    os.makedirs(SEG, exist_ok=True)
    if mode == "lastframe":
        v, out = sys.argv[2:4]
        n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                                "stream=nb_read_frames", "-of", "csv=p=0", v], capture_output=True, text=True).stdout.strip())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"select=eq(n\\,{n-1})", "-vsync", "0", "-frames:v", "1", out], check=True)
        print(out)
        return
    name, first = sys.argv[2], sys.argv[3]
    t = tid()
    if mode == "action":
        desc, duration = sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 5
        p = STYLE + (f"{duration}-second single continuous shot starting exactly from the first frame. {desc} Smooth continuous motion, no cut, no jump. "
             "She does not speak; her lips stay softly closed except for a smile. " + KEEP)
        tp = {"prompt": p, "reference_images": [first], "model": "seadance25", "ref_types": "首帧图片", "aspect_ratio": "9:16",
              "duration": duration, "resolution": "720p", "skip_prompt_enhance": True}
        save(t, f"R6 {name} 动作段（seadance 仅首帧）", {"tool": "generate_video", "model": "seadance25", "prompt": p, "tool_params": tp,
             "reference_images": [first], "ref_types": "首帧图片", "aspect_ratio": "9:16", "duration": duration,
             "output_dir": SEG, "output_filename": f"{name}.mp4", "postprocess": "none",
             "notes": "只调一次 generate_video。提交后立刻写 params._grfal_task_id，绝不重复提交；超时返回 pending_poll。内容拦截如实写 error 原文。"})
    elif mode == "talk":
        key = sys.argv[4]
        p = STYLE + ("The adult woman speaks the supplied Mandarin audio to the viewer, intimate and flirtatious: smiling eyes, small eyebrow lifts, "
             "a soft amused breath where the audio laughs; subtle breathing and slight head sway. Lips move naturally but small: no tongue, no wide-open mouth, no big toothy grin. "
             "After the audio ends, a closed-mouth smile. Camera locked. " + KEEP + " Use ONLY the provided driving audio.")
        save(t, f"R6 {name} 说话段 {key}", {"tool": "video_avatar", "model": "auto_photo_audio_omnihuman_v2", "prompt": p,
             "tool_params": {"image_path": first, "audio_path": LINES[key]["driver"], "prompt": p}, "route": "F",
             "output_dir": SEG, "output_filename": f"{name}_raw.mp4", "postprocess": "none",
             "notes": "只调一次 video_avatar（image_path+audio_path+prompt）。提交后立刻写 params._grfal_task_id，绝不重复提交；超时返回 pending_poll。"})
    elif mode == "wait":
        p = STYLE + ("Five-second seamless living-image wait. The FIRST and LAST image are IDENTICAL: same exact camera, pose, face and hands. "
             "Only a tiny natural blink, gentle breathing and soft sea and lantern light motion; her lips stay closed in the same soft smile. "
             "Finish in the exact starting pose so it loops. " + KEEP)
        tp = {"prompt": p, "reference_images": [first, first], "ref_types": "首帧图像,尾帧图像", "model": "kling", "aspect_ratio": "9:16",
              "duration": 5, "resolution": "720p", "skip_prompt_enhance": True}
        save(t, f"R6 {name} 等待循环（kling 首尾同帧）", {"tool": "generate_video", "model": "kling", "prompt": p, "tool_params": tp,
             "reference_images": [first, first], "ref_types": "首帧图像,尾帧图像", "aspect_ratio": "9:16", "duration": 5,
             "output_dir": SEG, "output_filename": f"{name}.mp4", "postprocess": "none",
             "notes": "只调一次 generate_video。提交后立刻写 params._grfal_task_id，绝不重复提交；超时返回 pending_poll。"})


if __name__ == "__main__":
    main()
