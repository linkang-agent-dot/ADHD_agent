"""B 站视频 → 截帧拼图 + 台词转写（看参考视频 / 竞品攻略用）。

yt-dlp 抓 B 站会报 412，这里直接走 B 站公开 API（view + playurl platform=html5）拿 mp4 直链。

用法：
    python bili_video_digest.py <BV号或视频链接> <输出目录> [--every 4] [--model small]

产出（都在输出目录里）：
    v.mp4                原视频（要留底的话放 D:\\KB_录屏过程稿\\<KB相对路径>）
    sheet_01.png ...     每 N 秒一帧，8x2 拼成一张，直接用 Read 看图
    asr.txt              faster-whisper 中文转写，带时间戳
依赖：ffmpeg 在 PATH；pip 装了 faster-whisper。
"""
import argparse
import json
import os
import re
import subprocess
import urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://www.bilibili.com/"})
    return urllib.request.urlopen(req, timeout=60).read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--every", type=int, default=4, help="每几秒截一帧")
    ap.add_argument("--model", default="small", help="faster-whisper 模型")
    a = ap.parse_args()

    bvid = re.search(r"BV[0-9A-Za-z]{10}", a.video).group(0)
    os.makedirs(a.out, exist_ok=True)
    view = json.loads(get(f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}").decode("utf-8"))["data"]
    print(view["title"], view["duration"], "s")
    cid = view["pages"][0]["cid"]
    play = json.loads(get(f"https://api.bilibili.com/x/player/playurl?bvid={bvid}&cid={cid}&qn=64&fnval=1&platform=html5").decode("utf-8"))
    mp4 = os.path.join(a.out, "v.mp4")
    with open(mp4, "wb") as f:
        f.write(get(play["data"]["durl"][0]["url"]))

    fdir = os.path.join(a.out, "f")
    os.makedirs(fdir, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vf", f"fps=1/{a.every},scale=294:-1", os.path.join(fdir, "%03d.png")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(fdir, "%03d.png"), "-vf", "tile=8x2", os.path.join(a.out, "sheet_%02d.png")], check=True)

    wav = os.path.join(a.out, "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-ac", "1", "-ar", "16000", wav], check=True)
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel(a.model, device="cpu", compute_type="int8").transcribe(
        wav, language="zh", initial_prompt="以下是普通话的句子。")
    with open(os.path.join(a.out, "asr.txt"), "w", encoding="utf-8") as f:
        for s in segs:
            f.write("[%05.1f] %s\n" % (s.start, s.text))
    print("done:", a.out)


if __name__ == "__main__":
    main()
