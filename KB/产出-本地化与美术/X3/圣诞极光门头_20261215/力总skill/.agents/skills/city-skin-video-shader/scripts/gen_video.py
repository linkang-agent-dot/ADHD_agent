"""第 3 步：seadance25 出循环视频（提交 → 轮询 → 下载一步完成，可续）。

用法:
  python gen_video.py <workdir> <变体名> [--base] [--mode first|firstlast]
  python gen_video.py <workdir> <变体名> ... --dry-run  # 只打印 prompt 与参数，不提交
  python gen_video.py <workdir> <变体名> --resume       # 已提交过（job.video.<变体>.task_id 有值），只轮询+下载
  --base     用重画底座的首帧（input/first_frame_base.png），并在 prompt 里加「黑色是水面、岩脚一圈持续浪花」
  --mode     first = 只给首帧（默认，动作自然，循环靠提取阶段交叉淡化）；firstlast = 首尾帧同图（闭环，但画里本来就有的漂浮物会原地抽搐）
  --edit-from <已出变体>  拿 video/<已出变体>.mp4 当「参考视频」改写：动效大体沿用原片，只改 job.prompt.edit 里写的问题
             （中文写，「视频1」= 原片，「图片1」= 首帧图，首帧图作元素参考锁建筑结构）。
             ⚠️ 改不动运动轨迹（2026-12-04 实测与原片逐帧灰度差均值 1.3~5，原样复刻），只用于换物体 / 换颜色；
             「拿 D2 重做」改轨迹要改 job.prompt 后从首帧重出
输出: video/<变体>.mp4、video/<变体>.json（task_id、prompt、参数）；写回 job.video.<变体>。
模型只用 seadance25（用户定）；5 秒、3:4、1080p（实出 834x1112、24fps、带音轨）。
"""
import argparse
import json
import os
import subprocess
import time

import imageio_ffmpeg

from _common import download, flat_urls, grfal, grfal_check_task, load_job, rel, rpath, save_job

BASE = ("Keep the exact same {subject}, composition, colors, lighting and the plain pure-black background as the first "
        "frame. Locked-off static camera: no zoom, no pan, no rotation, no cut. The island itself does not move, bob, "
        "tilt or rotate; {static_parts} stay perfectly still and keep every detail. {lead}{effects} ")
# 默认只要「轻微、缓慢的氛围特效」；要做机械部件运动（传送带上的礼物、转动的发条）或更强烈的动效时，
# 在 job.prompt.lead 里覆盖这一句（2026-12-03 圣诞工坊两款主城加入：用户要礼物走传送带、发条转动、炫彩款更炫）
LEAD = "Only subtle, slow, ambient magical effects animate, continuously through the whole clip: "
FOAM = ("The pure black background is the dark water surface the island stands in, and it stays pitch black. "
        "Continuously, white sea foam and small waves wash against and break on the rocky base of the cliffs all around "
        "the island, the foam swirls, fades and forms again along the waterline, with a few thin white ripples "
        "spreading outward a little. ")
TAIL = {"first": "Seamless ambient loop, the effects keep moving until the very end. ",
        "firstlast": "Seamless loop: the last frame matches the first frame exactly. "}
NEG = "No new objects, no characters, no birds, no text, no camera movement, the background stays pure black."
NEG_SEA = ("No new objects, no characters, no birds, no boats, no text, no camera movement; the water stays pure black, "
           "no blue water, only white foam is visible on it.")


def save_rec(wd, variant, rec):
    """只把本变体的记录写回 job.json：先重读磁盘上的最新版再改这一条。
    几条 gen_video 同时跑时，各进程启动时读到的 job 是旧的；整份写回会互相冲掉对方的 video 记录，
    还会把期间改过的 job.prompt 改回去（2026-12-07 雪橇 K/L 两种口味并发出片时踩到）。
    读改写整段持 job.json.lock（O_EXCL 建文件当锁，超过 60 秒的锁视为崩溃残留）；
    save_job 是整体替换写入，Windows 上替换瞬间读可能撞 PermissionError，短暂重试。"""
    lock = wd / "job.json.lock"
    for i in range(600):
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > 60:
                    lock.unlink()
                    continue
            except FileNotFoundError:
                continue
            if i == 599:
                raise SystemExit(f"{lock} 一直被占用：确认没有别的 gen_video 在跑后删掉它")
            time.sleep(0.1)
    try:
        for i in range(50):
            try:
                _, fresh = load_job(wd)
                break
            except (json.JSONDecodeError, PermissionError):
                if i == 49:
                    raise
                time.sleep(0.1)
        fresh.setdefault("video", {})[variant] = rec
        save_job(wd, fresh)
    finally:
        try:
            lock.unlink()
        except FileNotFoundError:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("variant")
    ap.add_argument("--base", action="store_true")
    ap.add_argument("--mode", choices=["first", "firstlast"], default="first")
    ap.add_argument("--edit-from", metavar="VARIANT", help="拿已出的 video/<VARIANT>.mp4 当参考视频改写（指令写在 job.prompt.edit）")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="只打印 prompt，不提交")
    ap.add_argument("--max-wait", type=int, default=40 * 60)
    ap.add_argument("--frame", help="首帧图（默认 input/first_frame[_base].png）。firstlast 闭环时可用已审视频里特效齐全的一帧，"
                                    "否则首尾都是没特效的原图，特效会在每个循环里淡出再淡入")
    ap.add_argument("--duration", type=int, default=5,
                    help="秒（seadance 4~15）；firstlast 闭环时整段就是一个循环，24fps 下帧数 = 秒 × 24，按图集容量选")
    a = ap.parse_args()
    wd, job = load_job(a.workdir)
    vdir = wd / "video"
    vdir.mkdir(exist_ok=True)
    rec = job.setdefault("video", {}).get(a.variant, {})

    if not a.resume:
        pr = job["prompt"]
        if any("TODO" in pr[k] for k in ("subject", "static_parts", "effects")):
            raise SystemExit("job.prompt 还有 TODO，先写好")
        tag = "_base" if a.base else ""
        frame = rpath(a.frame) if a.frame else wd / "input" / f"first_frame{tag}.png"
        if not frame.exists():
            raise SystemExit(f"缺 {frame}：先 prep_input.py {'--base' if a.base else ''}")
        if a.edit_from:
            src = vdir / f"{a.edit_from}.mp4"
            if not src.exists():
                raise SystemExit(f"缺 {src}")
            prompt = (pr.get("edit") or "").strip()
            if not prompt or "TODO" in prompt:
                raise SystemExit("改写模式先在 job.prompt.edit 写中文改写指令（视频1 = 原片，图片1 = 首帧图）")
            params = {"prompt": prompt, "model": "seadance25", "ref_types": "参考视频,元素参考",
                      "duration": a.duration, "aspect_ratio": "3:4", "resolution": "1080p", "reference_images": []}
            files = [("reference_images", str(src)), ("reference_images", str(frame))]
        else:
            subject = pr["subject"]
            prompt = BASE.format(subject=subject, static_parts=pr["static_parts"], effects=pr["effects"],
                                 lead=pr.get("lead") or LEAD)
            if a.base:
                prompt = prompt.replace("floating ", "")          # 别再暗示"浮空"
                prompt += FOAM
            prompt += TAIL[a.mode] + (NEG_SEA if a.base else NEG)
            params = {"prompt": prompt, "model": "seadance25",
                      "ref_types": "首帧图像,尾帧图像" if a.mode == "firstlast" else "首帧图像",
                      "duration": a.duration, "aspect_ratio": "3:4", "resolution": "1080p", "reference_images": []}
            files = [("reference_images", str(frame))] * (2 if a.mode == "firstlast" else 1)
        if a.dry_run:
            print(json.dumps({k: v for k, v in params.items() if k != "reference_images"}, ensure_ascii=False, indent=1))
            print("首帧:", frame)
            return
        j, raw = grfal("generate_video", params, files=files, sync=False, timeout=1200)
        task = (j or {}).get("task_id")
        if not task:
            raise SystemExit("提交失败（30s 超时返回 submitted_maybe 时先 --list-tasks 按时间+prompt 找回 task_id，"
                             "别直接重提）：\n" + raw[-600:])
        rec = {"task_id": task, "mode": a.mode, "base": a.base, "tag": tag, "prompt": prompt, "duration": a.duration,
               "first_frame": rel(frame), "submitted": time.strftime("%Y-%m-%d %H:%M:%S")}
        if a.edit_from:
            rec["edit_from"] = a.edit_from
        # 先落 video/<变体>.json 并打印 task_id 再写 job.json：GRFal 任务撤不回，写 job 出错也不能丢 task_id
        (vdir / f"{a.variant}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
        print("submitted", task, flush=True)
        save_rec(wd, a.variant, rec)

    task = rec.get("task_id")
    if not task:
        raise SystemExit(f"job.video.{a.variant} 没有 task_id")
    deadline = time.time() + a.max_wait
    while time.time() < deadline:
        j, raw = grfal_check_task(task)
        urls = [u for u in flat_urls(j) if ".mp4" in u] if j else []
        if urls:                                   # seadance25 完成时可能不带 status 字段，以出现 mp4 链接为准
            mp4 = download(urls[0], vdir / f"{a.variant}.mp4")
            rec["url"] = urls[0]
            save_rec(wd, a.variant, rec)
            strip = wd / "frames" / "check" / f"{a.variant}_strip.png"
            strip.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(mp4),
                            "-vf", "select='eq(n\\,0)+eq(n\\,30)+eq(n\\,60)+eq(n\\,90)+eq(n\\,119)',scale=278:-1,tile=5x1",
                            "-frames:v", "1", str(strip)])
            print("DONE", mp4)
            print("关键帧条（第 0/30/60/90/119 帧）:", strip, "→ Read 它看岛有没有动、特效是否持续到最后、有没有乱加东西")
            return
        st = (j or {}).get("status", "")
        if st in ("failed", "error"):
            raise SystemExit("FAILED " + raw[-800:])      # 内容审核拒绝也走这里，换措辞重提
        time.sleep(30)                                     # 轮询超时 / 502 是网络抖动，继续等
    raise SystemExit(f"等了 {a.max_wait}s 还没出片，稍后 --resume 续等（不要重提）")


if __name__ == "__main__":
    main()
