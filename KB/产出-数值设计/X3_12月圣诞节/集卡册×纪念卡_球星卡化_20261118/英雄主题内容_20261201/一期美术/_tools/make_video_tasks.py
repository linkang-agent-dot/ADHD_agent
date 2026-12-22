# -*- coding: utf-8 -*-
"""传说动态卡面：首帧准备 + 写 seedance task json（每位英雄 2 条择优）。
首帧 = <英雄>/_传说_art.png（无框原画）→ 680x1024 → 左右各补 44px 边缘延展成 768x1024(3:4)，防 seedance 裁高。
首尾帧锁同一张图（首帧图像,尾帧图像）做无缝循环。出片后由 video_post.py 裁回 2:3、剪 3s、逐帧叠框。
用法：python -X utf8 make_video_tasks.py <hero,...>
"""
import json, sys, os, datetime, secrets, time
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KF = os.path.join(BASE, "_tools", "keyframes")
AIO = os.path.join(BASE, "AI原件")
TASKS = r"C:\Users\linkang\.claude\skills\x3-media\state\tasks"
CN = {"fletcher": "弗莱彻", "frost": "凌霜", "nightrose": "夜玫瑰", "liuliu": "柳柳", "hani": "哈妮"}
MOTION = {
    "fletcher": "her short cape and golden drill ringlets sway gently in the wind, the shako plume flutters, snowflakes drift down, fireworks in the far sky softly twinkle",
    "frost": "her long black ponytail and the red sash ribbons ripple in the wind, swirling snow drifts around her, the distant lanterns sway slightly",
    "nightrose": "her long black cape ripples softly, the candle flames flicker, snowflakes drift down through the moonlight, light from the rose window shimmers slightly",
    "liuliu": "her fur stole and the hem of her gown drift softly, the aurora slowly flows in the sky, snowflakes drift down, reflections on the ice shimmer",
    "hani": "the lantern lights twinkle, floating golden light motes drift upward, the squirrel's tail sways slightly, her hair moves softly in the breeze",
}


def keyframe(h):
    os.makedirs(KF, exist_ok=True)
    src = Image.open(os.path.join(BASE, CN[h], "_传说_art.png")).convert("RGB")
    W, H = 680, 1024
    s = max(W / src.width, H / src.height)
    im = src.resize((round(src.width * s), round(src.height * s)), Image.LANCZOS)
    x0 = (im.width - W) // 2; y0 = (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H))
    im.save(os.path.join(KF, f"{h}_legend_680x1024.png"))
    pad = 44
    c = Image.new("RGB", (W + 2 * pad, H))
    c.paste(im, (pad, 0))
    c.paste(im.crop((0, 0, 1, H)).resize((pad, H)), (0, 0))
    c.paste(im.crop((W - 1, 0, W, H)).resize((pad, H)), (pad + W, 0))
    p = os.path.join(KF, f"{h}_legend_pad3x4.png"); c.save(p)
    return p


def prompt(h):
    return ("STYLE LOCK: keep the exact 2D semi-realistic painterly game-illustration style of the input image, do NOT turn it photorealistic or 3D, do NOT change faces, colours or lighting. "
            "Vertical illustrated card art, subtle idle loop. The camera and the whole background composition stay COMPLETELY STILL: no pan, no zoom, no parallax, no camera shake. "
            "The character keeps the same pose and stays in place; only subtle living motion: slow calm breathing, a gentle blink, " + MOTION[h] + ". "
            "Motion amplitude small and continuous. The last frame returns exactly to the first frame for a seamless loop. "
            "Keep the character's face, hairstyle, outfit, accessories, colours and every design detail IDENTICAL to the input image. "
            "Do NOT add ANY new object, prop, accessory, eyewear, jewelry, weapon or item that is not already in the input image; hands must not pick up anything new. "
            "Absolutely NO text, NO letters, NO words anywhere.")


def write(h, take):
    kf = keyframe(h)
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S"); tid = f"{ts}-{secrets.token_hex(2)}"
    task = {
        "schema_version": 1, "task_id": tid, "status": "pending", "type": "general",
        "user_prompt": f"X3 圣诞收藏卡一期 {CN[h]} 传说卡 3 秒动态卡面（第 {take} 条，择优用）",
        "goal": "同现役纪念卡动态卡面：卡内角色微动（呼吸/眨眼/发丝衣摆/雪与灯光），镜头背景不动，首尾无缝，画风不漂写实，不加道具",
        "params": {
            "model": "seadance", "aspect_ratio": "3:4", "ref_types": "首帧图像,尾帧图像",
            "reference_images": [kf, kf], "prompt": prompt(h),
            "output_dir": AIO, "output_filename": f"{h}_legend_video_t{take}.mp4", "postprocess": "none",
            "target_spec": {"width": 680, "height": 1024, "fps": 24, "duration_sec": 3.0, "codec": "h264", "pix_fmt": "yuv420p", "audio": "none",
                            "spec_anchor": "client/Assets/Res/Video/Memory/adina_t2_face1_dynamic.mp4"},
            "notes": ("Image-to-video with model seadance (seedance), aspect_ratio 3:4, the SAME keyframe passed twice as first frame and last frame (ref_types '首帧图像,尾帧图像'). "
                      "Shortest duration the model allows (main agent cuts 3s). Postprocess: NONE - do NOT crop/scale/compress, do NOT run remove_background; just download the raw mp4 into output_dir with output_filename. "
                      "If the first+last frame combination is rejected, retry once with only the first frame (ref_types '首帧图像', one reference image) and note it. "
                      "All temp files in scratchpad/<task_id>/ only; print first 120 chars of prompt + ref names before submit. Write params._grfal_task_id immediately after submit; never submit twice. "
                      "After submitting, hand back with TASK_DONE <id> pending_poll <grfal_id>; the main agent polls and downloads."),
        },
        "started_at": None, "finished_at": None,
        "result": {"saved_to": [], "candidates": [], "history_lines_appended": 0, "backend": None},
        "error": None, "retry_count": 0, "created_by": "main-agent",
    }
    with open(os.path.join(TASKS, tid + ".json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(task, ensure_ascii=False, indent=2))
    print(tid, h, take)
    time.sleep(1.1)


if __name__ == "__main__":
    for h in sys.argv[1].split(","):
        for t in (1, 2):
            write(h, t)
