"""Resolve the current Guild Regatta period from read-only config + warehouse.

Nothing about the period is hard-coded here:
- ActvOnline 109401 -> TimeController (TimeCycle id) + ContentID (ActvGuildRegatta row)
- TimeCycle -> StartTime(UTC) / Duration / ReOpenTime  => period instances
- ActvGuildRegatta -> pass/captain/upgrade pack ids, PassGroup; League lvl1 -> NodeGroup
- ActvGuildRegattaShipSkin -> festival ship theme for the period (e.g. 圣诞)
- servers / activity instance ids -> ods_user_activity records of cfg 109401 in the window
Config is read with `git show origin/master:...` (x3 main repo is read-only; we never checkout).
"""
import csv
import datetime as dt
import io
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = r"C:\x3-project"
REFS = ["origin/master", "origin/dev_festival"]
CFG_ID = "109401"
BJ = dt.timedelta(hours=8)
EXCLUDED_UIDS = ["2105947"]


def _tsv(name):
    last = None
    for ref in REFS:
        r = subprocess.run(["git", "-C", REPO, "show", f"{ref}:gdconfig/tsv/{name}"], capture_output=True)
        if r.returncode == 0 and r.stdout:
            rows = list(csv.reader(io.StringIO(r.stdout.decode("utf-8", "replace")), delimiter="\t"))
            hi = next(i for i, x in enumerate(rows) if x and x[0] == "ID")
            return ref, [dict(zip(rows[hi], x)) for x in rows[hi + 1:] if x and x[0].strip()]
        last = r.stderr.decode("utf-8", "replace")
    raise RuntimeError(f"cannot read {name}: {last}")


def _sha(ref):
    return subprocess.run(["git", "-C", REPO, "rev-parse", ref], capture_output=True, text=True).stdout.strip()


def _dur(text):
    m = re.fullmatch(r"(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", text.strip())
    if not m or not any(m.groups()):
        raise ValueError("bad duration " + text)
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return dt.timedelta(days=d, hours=h, minutes=mi, seconds=s)


def read_config():
    # refresh remote refs only (no checkout, working tree untouched); stale refs are acceptable on failure
    try:
        subprocess.run(["git", "-C", REPO, "fetch", "-q", "origin", "master", "dev_festival"], capture_output=True, timeout=300)
    except Exception:
        pass
    ref, actv = _tsv("ActvOnline__ActvOnline.tsv")
    a = next(x for x in actv if x["ID"] == CFG_ID)
    _, tcs = _tsv("TimeCycle__TimeCycle.tsv")
    tc = next(x for x in tcs if x["ID"] == a["TimeController"])
    _, main = _tsv("ActvGuildRegatta__ActvGuildRegatta.tsv")
    g = next(x for x in main if x["ID"] == a["ContentID"])
    _, leagues = _tsv("ActvGuildRegatta__ActvGuildRegattaLeague.tsv")
    lv1 = min((x for x in leagues if x["LeagueGroup"] == g["LeagueGroup"]), key=lambda x: int(x["Level"]))
    _, passes = _tsv("ActvGuildRegatta__ActvGuildRegattaPass.tsv")
    _, nodes = _tsv("ActvGuildRegatta__ActvGuildRegattaNode.tsv")
    _, tasks = _tsv("ActvGuildRegatta__ActvGuildRegattaTask.tsv")
    _, skins = _tsv("ActvGuildRegatta__ActvGuildRegattaShipSkin.tsv")
    return {
        "ref": ref, "sha": _sha(ref), "actv": a, "timecycle": tc, "regatta": g, "league1": lv1,
        "personal_thresholds": [int(x["Score"]) for x in sorted((x for x in passes if x["PassGroup"] == g["PassGroup"]), key=lambda x: int(x["Level"]))],
        "guild_thresholds": [int(x["Score"]) for x in nodes if x["NodeGroup"] == lv1["NodeGroup"] and x["Owner"] == "2"],
        "tasks": {x["ID"]: {"TaskType": x["TaskType"], "ContentClass": x["ContentClass"], "备注": x.get("备注", "")} for x in tasks},
        "skins": skins,
    }


def periods(conf, until_utc):
    tc = conf["timecycle"]
    start = dt.datetime.strptime(tc["StartTime"], "%Y-%m-%d %H:%M:%S")
    dur, cycle = _dur(tc["Duration"]), _dur(tc["ReOpenTime"] or "0s")
    out, k = [], 0
    while True:
        s = start + cycle * k
        if s > until_utc or (k and not cycle.total_seconds()):
            break
        e = s + dur
        skin = None
        for x in conf["skins"]:
            if x["StartTime"] <= s.strftime("%Y-%m-%d %H:%M:%S") < x["EndTime"]:
                if skin is None or x["StartTime"] > skin["StartTime"]:
                    skin = x
        out.append({"index": k + 1, "start_utc": s, "end_utc": e, "skin": skin})
        k += 1
    return out


def resolve(now_bj=None, query=None, forced_start=None):
    """Return a CFG dict compatible with the original monitor.json shape."""
    now_bj = now_bj or dt.datetime.now(dt.timezone(BJ)).replace(tzinfo=None)
    conf = read_config()
    plist = periods(conf, now_bj - BJ + dt.timedelta(days=60))
    started = [p for p in plist if p["start_utc"] <= now_bj - BJ]
    if forced_start:
        cur = next(p for p in plist if p["start_utc"].strftime("%Y%m%d") == forced_start or (p["start_utc"] + BJ).strftime("%Y%m%d") == forced_start)
    elif started:
        cur = started[-1]
    else:
        raise RuntimeError("no regatta period has started yet per TimeCycle " + conf["timecycle"]["ID"])
    nxt = next((p for p in plist if p["start_utc"] > cur["start_utc"]), None)
    s_bj, e_bj = cur["start_utc"] + BJ, cur["end_utc"] + BJ
    # Ship theme: number this period within its theme window (圣诞船第1/2期)
    theme = (cur["skin"] or {}).get("Name") or "默认船"
    same = [p for p in plist if ((p["skin"] or {}).get("ID")) == ((cur["skin"] or {}).get("ID"))]
    theme_idx = [p["index"] for p in same].index(cur["index"]) + 1
    theme_total = len([p for p in same if not cur["skin"] or p["start_utc"] < dt.datetime.strptime(cur["skin"]["EndTime"], "%Y-%m-%d %H:%M:%S")])
    key = s_bj.strftime("%Y%m%d")
    cfg = {
        "cfg_id": CFG_ID,
        "period_key": key,
        "period_index_since_timecycle": cur["index"],
        "theme": theme,
        "theme_period": f"{theme_idx}/{theme_total}",
        "label": f"{theme}船 第{theme_idx}期（{s_bj:%m-%d}~{e_bj:%m-%d}）",
        "rollout_start": s_bj.strftime("%Y-%m-%d %H:%M:%S"),
        "launch_marker": (s_bj + dt.timedelta(minutes=int(conf["regatta"].get("PreviewMinutes") or 0))).strftime("%Y-%m-%d %H:%M:%S"),
        "period_end": (e_bj + dt.timedelta(seconds=1)).replace(microsecond=0).strftime("%Y-%m-%d %H:%M:%S"),
        "next_period_start": (nxt["start_utc"] + BJ).strftime("%Y-%m-%d %H:%M:%S") if nxt else None,
        "baseline_start": (s_bj.date() - dt.timedelta(days=7)).isoformat(),
        "baseline_end": (s_bj.date() - dt.timedelta(days=1)).isoformat(),
        "excluded_uids": EXCLUDED_UIDS,
        "products": {"远航通行证": [conf["regatta"]["VoyagePackID"]], "船长通行证": [conf["regatta"]["CaptainPackID"]], "船长升级": [conf["regatta"]["UpgradePackID"]]},
        "config_ref": conf["ref"], "master_sha": conf["sha"],
        "timecycle": {k: conf["timecycle"][k] for k in ["ID", "StartTime", "Duration", "ReOpenTime"]},
        "open_need_server_time": conf["actv"].get("OpenNeedServerTime"),
        "ship_skin": cur["skin"],
        "score_depth": {"master_sha": conf["sha"], "personal_thresholds": conf["personal_thresholds"], "guild_thresholds": conf["guild_thresholds"]},
        "task_names": conf["tasks"],
    }
    if query:
        end = min(now_bj, e_bj + dt.timedelta(seconds=1))
        sql = ("SELECT o.server_id, o.activity_id, count(DISTINCT o.user_id) players FROM v1090.ods_user_activity o "
               f"WHERE o.partition_date BETWEEN '{s_bj:%Y-%m-%d}' AND '{end:%Y-%m-%d}' "
               f"AND o.created_at>=TIMESTAMP '{s_bj:%Y-%m-%d %H:%M:%S}' AND o.created_at<TIMESTAMP '{end:%Y-%m-%d %H:%M:%S}' "
               f"AND o.activity_type='20' AND json_extract_scalar(o.attribute1,'$.activityCfgID')='{CFG_ID}' GROUP BY 1,2")
        rows = query(sql)
        cfg["servers"] = sorted({str(r["server_id"]) for r in rows}, key=int)
        cfg["activity_ids"] = sorted({str(r["activity_id"]) for r in rows})
        cfg["server_source"] = "本期窗口内 cfg109401 任务完成记录出现过的服（TimeCycle 自动开，按服龄 OpenNeedServerTime 门槛，不走 iGame 单）"
        if not cfg["servers"]:
            prev = ROOT / "periods"
            older = sorted(p for p in prev.glob("*/period.json") if p.parent.name < key) if prev.exists() else []
            if not older:
                raise RuntimeError("本期还没有任务记录，也没有上一期服列表可沿用")
            cfg["servers"] = json.loads(older[-1].read_text(encoding="utf-8"))["servers"]
            cfg["server_source"] = "本期尚无任务记录，暂沿用上一期服列表：" + older[-1].parent.name
        cfg["scope"] = f"{len(cfg['servers'])}服整体（{cfg['server_source']}）"
    return cfg


if __name__ == "__main__":
    c = resolve()
    c.pop("task_names")
    print(json.dumps(c, ensure_ascii=False, indent=1, default=str))
