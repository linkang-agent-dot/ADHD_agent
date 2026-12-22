"""第二轮精准重出最后 3 支 104009（greet / reject / touch_hand_high），
把动作收尾时间提前到 3.5 秒，留足 1.5 秒静止回帧，全自动跑完 raw -> 抽帧 -> matte -> sbs -> 归一化终验。"""
import concurrent.futures
import importlib.util
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
import cv2
from PIL import Image, ImageDraw, ImageFont

os.environ.pop("GRFAL_COOKIE", None)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
POLL_MOD_PATH = Path(r"C:\Users\linkang\.agents\skills\x3-media\scripts\poll_grfal.py")
spec = importlib.util.spec_from_file_location("pg", POLL_MOD_PATH)
pg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg)
pg.GRFAL = CALL_GRFAL

A_DIR = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部")
WORK = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部_17支重修")
R2 = WORK / "r2"
for d in (R2 / "raw", R2 / "matte", R2 / "native_sbs"):
    d.mkdir(parents=True, exist_ok=True)

DESC_104009 = (
    "成年冰雪女神，银白色及地长发向身后右侧飘散、头后垂着金色透明薄纱头纱；金色王冠；"
    "右手托举一颗金色发光的星纹晶球在肩旁，左手叉腰；白金与深翡翠绿胸衣；"
    "深翡翠绿高开衩内裙外罩金色透纱多层裙摆，金色描边；金色细高跟鞋"
)

ACTIONS_R2 = {
    "greet": (
        "0~0.5秒原姿势完全静停；0.5~1.4秒看向观众露出灿烂微笑，上身优雅微欠身约8度、轻点一次头；"
        "1.4~2.6秒叉在腰间的左手抬到肩旁向观众轻快挥手两次；"
        "2.6~3.5秒左手平稳放回腰间、上身完全回正；"
        "3.5~5.0秒整整1.5秒完全静止定格在与首帧和尾帧一模一样的姿态，发梢与金色薄纱彻底停稳不动。"
    ),
    "reject": (
        "0~0.5秒原姿势完全静停；0.5~1.5秒带着礼貌微笑，把叉在腰间的左手抬到胸前掌心朝外轻轻左右摆动两次，同时头轻微摇头约8度；"
        "1.5~2.5秒上身略后仰约4度保持礼貌微笑看着观众；"
        "2.5~3.5秒左手平稳放回腰间、头和上身完全回正；"
        "3.5~5.0秒整整1.5秒完全静止定格在与首帧和尾帧一模一样的姿态，发梢与金色薄纱彻底停稳不动。"
    ),
    "touch_hand_high": (
        "0~0.5秒原姿势完全静停；0.5~2.2秒叉在腰间的左手向观众方向轻柔伸出约18厘米、掌心朝上像要牵手，同时温柔微笑轻点一次头；"
        "2.2~3.5秒左手平稳收回腰间原位、头回正；"
        "3.5~5.0秒整整1.5秒完全静止定格在与首帧和尾帧一模一样的姿态，发梢与金色薄纱彻底停稳不动。"
    ),
}


def build_prompt(act):
    return (
        f"5秒单一成年游戏角色俱乐部互动短动作。完全忠于首帧已确认的角色外貌与造型：{DESC_104009}。"
        f"{ACTIONS_R2[act]}右手托举的金色晶球始终稳稳托在掌上，不变形、不脱手、不换手。双脚完全粘地不动。"
        "画面中绝对不出现任何其他人的手、手臂或身体，只有角色本人。"
        "全身高度和双脚脚底位置全程不升不降，不踮脚、不挪脚、不换重心。"
        "金色透纱头纱、金色外裙摆和银白长发全程保持质感稳定不闪烁，最后1.5秒完全静止并精准贴合首尾帧的褶皱与位置。"
        "全程睁眼看镜头，不长闭眼不说话。镜头完全固定，人物大小和中心位置固定。"
        "全身、王冠、头纱、长发、晶球、长裙和高跟鞋始终完整在画内。不变装不变色，保持原立绘插画画风、光照与色调。"
        "均匀纯灰#555555背景，无地面、阴影、粒子、场景、文字、字幕、UI、水印。"
        "ABSOLUTELY NO text or letters. No camera motion, zoom, walking, extra limb or extra prop."
    )


def call_grfal(tool, params, files=None):
    cmd = [sys.executable, CALL_GRFAL, "--tool", tool, "--params", json.dumps(params, ensure_ascii=False)]
    for f in (files or []):
        cmd.extend(["--file", f])
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads(p.stdout)
    except Exception:
        return {"success": False, "raw": p.stdout[:300], "stderr": p.stderr[:300]}


def download(url, dst: Path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        dst.write_bytes(r.read())


def wait_all(stage, tasks, out_dir: Path, suffix: str):
    res = {}
    for rnd in range(1, 100):
        pending = []
        for k, t in tasks.items():
            if k in res:
                continue
            tid = t.get("task_id")
            if not tid:
                res[k] = {"status": "no_tid"}
                continue
            d = pg.check(tid)
            st = str(d.get("status", "")).lower()
            if pg.is_done(d):
                us = pg.urls_of(d)
                if us:
                    dst = out_dir / f"{k}{suffix}"
                    download(us[0], dst)
                    res[k] = {"status": "success", "task_id": tid, "url": us[0], "local_path": dst.as_posix()}
                    print(f"  [{stage} R{rnd}] DONE {k} ({dst.stat().st_size // 1024} KB)", flush=True)
                else:
                    res[k] = {"status": "no_url", "detail": d}
            elif st in ("failed", "error", "cancelled"):
                res[k] = {"status": "failed", "detail": d}
            else:
                pending.append(k)
        if not pending:
            break
        print(f"  [{stage} R{rnd} {time.strftime('%H:%M:%S')}] pending={pending}", flush=True)
        time.sleep(20)
    return res


def main():
    ref = (A_DIR / "references" / "104009_idle_anchor.png").as_posix()
    acts = ["greet", "reject", "touch_hand_high"]
    raw_tasks = {}
    for act in acts:
        k = f"104009_{act}"
        params = {
            "prompt": build_prompt(act), "model": "seadance25",
            "ref_types": "首帧图像,尾帧图像", "aspect_ratio": "3:4",
            "duration": 5, "resolution": "720p", "skip_prompt_enhance": True,
        }
        d = call_grfal("generate_video", params, [f"reference_images={ref}", f"reference_images={ref}"])
        raw_tasks[k] = d
        print(f"[raw] SUBMIT {k}: ok={d.get('success')} tid={d.get('task_id')}", flush=True)

    raw_res = wait_all("raw", raw_tasks, R2 / "raw", "_raw.mp4")

    # Quick raw contact sheet for visual verification
    FONT = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 15)
    sh = Image.new("RGB", (200 + 5 * 162, 3 * 240 + 30), "#1e2028")
    dr = ImageDraw.Draw(sh)
    dr.text((8, 6), "R2 3x 104009 RAW Review (0% | 25% | 50% | 75% | 100%)", font=FONT, fill="#eee")
    for i, act in enumerate(acts):
        k = f"104009_{act}"
        dr.text((8, 30 + i * 240 + 80), k, font=FONT, fill="#ffd966")
        if raw_res[k].get("status") != "success":
            continue
        cap = cv2.VideoCapture(raw_res[k]["local_path"])
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        for j, idx in enumerate([0, n // 4, n // 2, (3 * n) // 4, n - 1]):
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, bgr = cap.read()
            if ok:
                im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).resize((162, 216), Image.Resampling.LANCZOS)
                sh.paste(im, (200 + j * 162, 30 + i * 240 + 18))
        cap.release()
    sh.save(WORK / "qa" / "r2_104009_3_raw_review.jpg", quality=88)

    # Matte
    matte_tasks = {k: call_grfal("video_remove_background", {"video_path": v["url"]}) for k, v in raw_res.items() if v.get("status") == "success"}
    matte_res = wait_all("matte", matte_tasks, R2 / "matte", "_alpha.webm")

    # SBS
    sbs_tasks = {k: call_grfal("export_sbs_video", {"input_videos": [v["url"]], "quality": 18}) for k, v in matte_res.items() if v.get("status") == "success"}
    sbs_res = wait_all("sbs", sbs_tasks, R2 / "native_sbs", "_native_sbs.mp4")

    (R2 / "r2_sbs_results.json").write_text(json.dumps(sbs_res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("R2 DONE:", {k: v.get("status") for k, v in sbs_res.items()}, flush=True)


if __name__ == "__main__":
    main()
