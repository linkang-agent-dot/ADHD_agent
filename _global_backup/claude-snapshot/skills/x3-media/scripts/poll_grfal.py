# -*- coding: utf-8 -*-
"""轮询 GRFal 异步任务直到出结果并下载。

为什么要有这个脚本：media-worker 的 Bash 工具禁用前台 sleep，没法自己等；
主 agent 可以起后台命令，所以轮询这活归主 agent。
判完成一律看 JSON 的 status 字段，别 grep "success"——响应体里恒有 "success": true（那是HTTP层成功），会假阳性。
"""
import json, re, subprocess, sys, time, os, urllib.request

GRFAL = r'C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py'


def check(task_id):
    r = subprocess.run([sys.executable, GRFAL, '--check-task', task_id],
                       capture_output=True)
    txt = r.stdout.decode('utf-8', errors='replace')
    m = re.search(r'\{.*\}', txt, re.S)
    return json.loads(m.group(0)) if m else {'status': 'unparsed', '_raw': txt[:400]}


BASES = ('https://grfal.tap4fun.com', 'http://172.20.90.45:6018')


def urls_of(d):
    """从完成响应里把所有结果 URL 抠出来（结构随工具变，做通用递归）。

    ⚠️后端返回的常是**相对路径** `/api/output/...`（gradio.Server 改版后如此），
    必须补 host 才能下载——只认 http 开头会把完成的任务当成"没结果"。
    """
    out = []
    def walk(v):
        if isinstance(v, str) and re.search(r'\.(mp4|png|jpg|jpeg|webm|webp|glb|gltf|fbx|obj|zip|usdz)$', v.split('?')[0], re.I):
            out.append(v if v.startswith('http') else BASES[0] + v)
        elif isinstance(v, dict):
            for x in v.values(): walk(x)
        elif isinstance(v, list):
            for x in v: walk(x)
    walk(d)
    return list(dict.fromkeys(out))


def is_done(d):
    """判完成。

    🪤后端对「运行中」和「已完成」返回**两种不同结构**：
      运行中: {"success":true, "status":"running", "progress":..., "elapsed_seconds":...}
      已完成: {"success":true, "result":"/api/output/xxx.mp4"}        <- 压根没有 status 字段!
    所以只看 status 会让完成的任务一直判成 '?' 直到假超时（2026-07-29 实测踩到）。
    正确判据 = status 命中完成词 **或** 已经能抠出结果文件。
    """
    st = str(d.get('status', '')).lower()
    return st in ('completed', 'success', 'succeeded', 'finished') or bool(urls_of(d))


def main():
    task_id, outdir, fname = sys.argv[1], sys.argv[2], sys.argv[3]
    tries = int(sys.argv[4]) if len(sys.argv) > 4 else 24
    os.makedirs(outdir, exist_ok=True)
    for i in range(1, tries + 1):
        d = check(task_id)
        # 🪤内容安全拦截识别（2026-08-19）：被拦响应 = success:false + error含"安全"，无 status 无 URL，
        # 不识别会被下面"无status=多半已完成"误导空转到 tries 耗尽。拦截也分两层：提交拦(秒拦无图) /
        # 交付层拦(生成完才拦, elapsed曾正常增长, 图在桶里可 grfal_rescue.py 捞)——都直接退出交人工处置。
        # 判据不依赖中文匹配——子进程 stdout 可能是 GBK，'安全' 二字会被 utf-8 errors=replace 弄花(2026-08-19 实证补丁没触发的根因)
        # 只有带 rescue/subject 的才是真内容拦截；裸 success:false + timeout 类 error = 瞬时网络错，跳过本轮继续
        if d.get('success') is False and (d.get('rescue') or d.get('subject')):
            print(f"[{i}/{tries}] BLOCKED 内容安全拦截: {d.get('error')} (rescue.suggested 见 --check-task 原始响应; 交付层拦可试 grfal_rescue.py)")
            sys.exit(2)
        # 🪤后端执行失败（2026-10-21 rig_model 实证）：{"result":null,"success":false,"error":"3D模型绑骨失败..."}
        # 无 status 无 URL，旧逻辑会当"多半已完成"空转到 tries 耗尽。有 error 且 result 为空 ⇒ 判失败退出。
        # ⚠️ 轮询本身超时也长这样（"Poll failed: The read operation timed out"）= 瞬时网络错，要跳过别判失败（10-21 实证 11 个任务被误杀）
        _err = str(d.get('error') or '')
        _transient = any(x in _err for x in ('Poll failed', 'timed out', 'Timeout', 'Connection', 'temporar', '502', '503', '504'))
        if d.get('success') is False and d.get('error') and not d.get('result') and 'status' not in d and not _transient:
            print(f"[{i}/{tries}] FAILED 后端报错: {d.get('error')}", flush=True)
            return 1
        st = str(d.get('status', '(无status=多半已完成)')).lower()
        print(f'[{i}/{tries}] status={st} elapsed={d.get("elapsed_seconds")}', flush=True)
        if is_done(d):
            us = urls_of(d)
            print(f'  结果 URL {len(us)} 个', flush=True)
            if not us:
                print('  !! 完成但没抠到 URL，原始响应：', flush=True)
                print(json.dumps(d, ensure_ascii=False)[:1500], flush=True)
                return 2
            for n, u in enumerate(us):
                ext = os.path.splitext(u.split('?')[0])[1] or '.mp4'
                base, e0 = os.path.splitext(fname)
                # 3D 结果常 glb+fbx 混返：fname 不带扩展名时每个文件按 URL 扩展名落盘（2026-10-21 加，原逻辑会把 fbx 存成 .glb 名）
                if not e0:
                    dst = os.path.join(outdir, f'{base}{ext}' if n == 0 else f'{base}_alt{n}{ext}')
                else:
                    dst = os.path.join(outdir, fname if n == 0 else f'{base}_alt{n}{e0 or ext}')
                urllib.request.urlretrieve(u, dst)
                print(f'  ✔ {dst}  ({os.path.getsize(dst)} bytes)', flush=True)
            return 0
        if st in ('failed', 'error'):
            print('  !! 生成失败：' + json.dumps(d, ensure_ascii=False)[:800], flush=True)
            return 1
        if i < tries:
            time.sleep(60)
    print('!! 超时，任务仍未完成（未重新提交，可继续用同一 task_id 查）', flush=True)
    return 3


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
