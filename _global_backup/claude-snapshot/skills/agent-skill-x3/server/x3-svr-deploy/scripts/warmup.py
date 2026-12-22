"""停服部署前的镜像预热:提交维护单前让各宿主机先拉好新镜像,「启动服务器」那步不用再现拉。

契约取自 iGame 前端(2026-11-17 igame-dev bundle 的 mirror-warm-up 组件 + maintenance_config/submit):
  主机 = 所选 service 的 hostName 去重(+ 迁服目标;本工具不迁服)
  GET  /maintain_image/warmUpList?imageTag=   同 tag 进行中的预热;前端弹确认后照样继续
  POST /maintain_image/warmUp {imageTag, hostNames, serverIds} → {id, status, successCount, totalCount, opsUrl}
  GET  /maintain_image/getImageWarmUp/{id}    每 10 秒轮询,status = END_WARM_UP 即结束(进行中 = WARMING_UP)
  提交维护单时 imageTag == serverVersion 才带 warmUpId。
预热不是表单必填项,失败不拦部署:启动服务器那步会自己拉镜像,只是慢。

调用时机由 pipeline 保证:构建门禁之后(master 是覆盖式 tag,门禁前预热可能把旧镜像拉进主机缓存)、
排时刻表之前(预热等待会吃掉 --stop-in 的余量)。
"""

from __future__ import annotations

import time
import urllib.parse

R_WARMUP = "/maintain_image/warmUp"
R_WARMUP_GET = "/maintain_image/getImageWarmUp/{id}"
R_WARMUP_LIST = "/maintain_image/warmUpList?imageTag={tag}"
END = "END_WARM_UP"
POLL_SECONDS = 10
DEFAULT_WAIT_MIN = 10
# dev 实测(2026-11-17):POST 失败时平台已先落记录,之后永远 WARMING_UP、opsUrl 为空、0 进度
ZOMBIE_AGE_SECONDS = 3600
SLEEP = time.sleep


def enabled(env, args):
    """auto = dev 不预热:dev 运维端没接(POST 必 500),每次都会在平台留一条永远「预热中」的记录,挡住同事在网页上点预热。"""
    mode = getattr(args, "warmup", "auto") or "auto"
    return mode == "on" or (mode == "auto" and env != "dev")


def _skip(d, env, tag, why):
    d.state_put(env, "warmup", {"ts": int(time.time()), "tag": tag, "result": "跳过:" + why})


def hosts_of(recs):
    hosts = list(dict.fromkeys(r.get("hostName") for r in recs if r.get("hostName")))
    missing = [str(r.get("id")) for r in recs if not r.get("hostName")]
    return hosts, missing


def _progress(w):
    return "%s/%s" % (w.get("successCount") or 0, w.get("totalCount") or 0)


def _print_scope(tag, hosts, missing):
    print("  tag=%s  主机 %d 台:%s" % (tag, len(hosts), ",".join(hosts)))
    if missing:
        print("  ℹ %d 个 service 没有 hostName,不在预热范围(启动时现拉):%s" % (len(missing), ",".join(missing)))


def _show_running(d, env, tag):
    r = d.ark(env, R_WARMUP_LIST, method="GET", path_args={"tag": urllib.parse.quote(str(tag), safe="")})
    if not d.ok(r):
        print("  ⚠ 查进行中的预热失败(不影响发起):%s" % (r.get("message") or r.get("code")))
        return
    now = time.time()
    for w in r.get("data") or []:
        age = now - (w.get("createdAt") or 0) / 1000
        zombie = not w.get("opsUrl") and not w.get("successCount") and age > ZOMBIE_AGE_SECONDS
        print("  ℹ 同 tag 已有进行中的预热 id=%s 进度 %s 发起人 %s 发起于 %s%s" % (
            w.get("id"), _progress(w), w.get("createdByName") or w.get("createdBy"),
            time.strftime("%m-%d %H:%M", time.localtime((w.get("createdAt") or 0) / 1000)),
            "(疑似僵尸记录:无运维链接、0 进度、已超 1 小时,忽略)" if zombie else ""))


def plan(d, env, tag, recs, args):
    """dry-run:只读,打印 --apply 时会预热哪些主机。"""
    print("\n=== 镜像预热 ===")
    if not enabled(env, args):
        print("  关(--warmup %s,env=%s)" % (getattr(args, "warmup", "auto"), env))
        return
    hosts, missing = hosts_of(recs)
    if not hosts:
        print("  ⚠ 所选 service 都没有 hostName,iGame 无法预热;--apply 时跳过,启动服务器那步现拉镜像")
        return
    _print_scope(tag, hosts, missing)
    _show_running(d, env, tag)
    print("  --apply 时在构建门禁之后发起,最多等 %d 分钟(--warmup-wait);停服时刻按预热结束重排,以提交时打印的为准"
          % getattr(args, "warmup_wait", DEFAULT_WAIT_MIN))


def run(d, env, tag, recs, args):
    """--apply:发起预热并等到结束或超时。返回可带进维护单的 warmUpId,不预热 / 发起失败时返回 None。不拦部署。"""
    if not enabled(env, args):
        _skip(d, env, tag, "--warmup %s" % getattr(args, "warmup", "auto"))
        return None
    hosts, missing = hosts_of(recs)
    print("\n=== 镜像预热 ===")
    if not hosts:
        print("  ⚠ 所选 service 都没有 hostName,跳过预热(启动服务器那步现拉镜像)")
        _skip(d, env, tag, "无 hostName")
        return None
    _print_scope(tag, hosts, missing)
    _show_running(d, env, tag)
    wait = getattr(args, "warmup_wait", DEFAULT_WAIT_MIN)

    body = {"imageTag": tag, "hostNames": hosts, "serverIds": [str(r.get("id")) for r in recs]}
    r = d.ark(env, R_WARMUP, body=body)
    w = r.get("data") if d.ok(r) else None
    if not isinstance(w, dict) or not w.get("id"):
        print("  ⚠⚠ 预热发起失败 code=%s msg=%s" % (r.get("code"), " ".join(str(r.get("message")).split())[:200]))
        print("     不带 warmUpId 继续部署:启动服务器那步自己拉镜像,只是更慢。")
        print("     平台先落记录再调运维,失败时可能留下一条永远「预热中」的记录,不要把它当成预热成功。")
        d.state_put(env, "warmup", {"ts": int(time.time()), "tag": tag, "hosts": len(hosts), "result": "发起失败"})
        return None
    wid = w["id"]
    if w.get("imageTag") and str(w["imageTag"]) != str(tag):
        print("  ⚠ 平台回的预热记录 tag=%s ≠ 本次 %s,不带 warmUpId(前端同样只在一致时带)" % (w["imageTag"], tag))
        _skip(d, env, tag, "记录 tag=%s 不一致" % w["imageTag"])
        return None
    print("  ✔ 预热已发起 id=%s,每 %ds 查一次,最多等 %d 分钟" % (wid, POLL_SECONDS, wait))

    deadline = time.time() + wait * 60
    last, fails = None, 0
    while w.get("status") != END and time.time() < deadline:
        SLEEP(POLL_SECONDS)
        g = d.ark(env, R_WARMUP_GET, method="GET", path_args={"id": wid})
        if d.ok(g) and isinstance(g.get("data"), dict):
            w = g["data"]
        else:
            fails += 1
            if fails == 1:
                print("    ⚠ 查预热进度失败(继续轮询):%s" % (g.get("message") or g.get("code")), flush=True)
        if _progress(w) != last:
            last = _progress(w)
            print("    预热进度 %s  %s" % (last, w.get("status")), flush=True)

    done = w.get("status") == END
    polled = ",进度查询失败 %d 次" % fails if fails else ""
    # 0 进度又没有运维链接 = dev 僵尸记录的样子;平台拿 warmUpId 做什么还没确认,不把卡死的带进维护单
    stuck = not done and not w.get("successCount") and not w.get("opsUrl")
    if done and not w.get("totalCount"):
        result = "结束无计数"
        print("  ⚠ 预热结束但平台没回主机数,判断不了成功几台;带上 warmUpId 继续。详情:%s" % w.get("opsUrl"))
    elif done and w.get("successCount") == w.get("totalCount"):
        result = "完成"
        print("  ✔ 预热完成 %s" % _progress(w))
    elif done:
        result = "部分失败"
        print("  ⚠ 预热结束但只有 %s 台主机成功;失败的主机启动时现拉镜像。详情:%s" % (_progress(w), w.get("opsUrl")))
    elif stuck:
        result = "疑似卡住"
        print("  ⚠⚠ 等了 %d 分钟预热仍是 0 进度且没有运维链接,疑似卡住%s;不带 warmUpId 继续,启动服务器那步现拉镜像"
              % (wait, polled))
    else:
        result = "超时"
        print("  ⚠ 等了 %d 分钟预热仍未结束(%s%s),带上 warmUpId 继续(网页上预热中也能提交);未完成的主机启动时现拉。详情:%s"
              % (wait, _progress(w), polled, w.get("opsUrl")))
    d.state_put(env, "warmup", {"ts": int(time.time()), "tag": tag, "id": wid, "hosts": len(hosts),
                                "result": result, "progress": _progress(w)})
    return None if stuck else wid
