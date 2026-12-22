"""按 GRFal 任务 id 轮询并下载结果（兼容 result 为完整 https URL 或 /api/output 相对路径）。

用法：python x3_grfal_fetch.py <grfal_task_id> <输出文件路径> [最多轮数=40] [间隔秒=30]
成功 exit 0 并打印大小；GRFal 明确失败（含内容安全拦截）exit 2 并打印 error/rescue.explanation；超时 exit 3。

为什么（2026-11-10）：x3-media 的 poll_grfal.py 对「result 是完整 https URL」的 TTS 任务会一直判「无 status」到超时；
各会话又反复手搓 bash 轮询。统一成这个脚本。认证读 ~/.config/grfal-api/token_store.json 的 bearer token。
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import ssl

CALL = os.path.expanduser("~/.claude/skills/grfal-api/scripts/call_grfal.py")
HOST = "https://grfal.tap4fun.com"


def token():
    d = json.load(open(os.path.expanduser("~/.config/grfal-api/token_store.json"), encoding="utf-8"))
    return d.get("access_token") or d.get("token") or ""


def check(tid):
    p = subprocess.run([sys.executable, CALL, "--check-task", tid], capture_output=True)
    return p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")


def main():
    tid, out = sys.argv[1], sys.argv[2]
    tries = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    gap = int(sys.argv[4]) if len(sys.argv) > 4 else 30
    for _ in range(tries):
        r = check(tid)
        # result 可能是单个字符串，也可能是列表（gpt 生图一次返多张）：都取出来，第 1 张存 out，其余存 _alt1/_alt2…
        urls = re.findall(r'"((?:https?://|/api/output/)[^"]+\.(?:mp4|wav|mp3|png|jpg|webp|glb|fbx))"', r)
        if urls and '"success": false' not in r:
            stem, ext = os.path.splitext(out)
            for i, url in enumerate(dict.fromkeys(urls)):
                if not url.startswith("http"):
                    url = HOST + url
                dst = out if i == 0 else f"{stem}_alt{i}{ext}"
                req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token()})
                ctx = ssl.create_default_context()
                with urllib.request.urlopen(req, context=ctx) as resp, open(dst, "wb") as fh:
                    fh.write(resp.read())
                print("got", dst, os.path.getsize(dst))
            return 0
        if '"success": false' in r:
            em = re.search(r'"error":\s*"([^"]*)"', r)
            ex = re.search(r'"explanation":\s*"([^"]*)"', r)
            print("FAIL", em.group(1) if em else r[:300], "|", ex.group(1) if ex else "")
            return 2
        time.sleep(gap)
    print("TIMEOUT", tid)
    return 3


if __name__ == "__main__":
    sys.exit(main())
