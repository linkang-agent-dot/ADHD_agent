"""Read saved GET/config evidence and prepare proposals; no iGame write capability."""
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
SESSION = "01a1f1a8-9113-7120-acd3-c9bf2246cb81"
SKILL = Path.home() / ".claude/skills/igame-x3-activity-deploy/submit-cross-server.js"
SOURCE = json.loads((ROOT / "source_snapshot.json").read_text(encoding="utf-8"))
ORDERS = json.loads((ROOT / "orders_all.json").read_text(encoding="utf-8"))
SERVERS = SOURCE["servers"]
assert len(SERVERS) == len(set(SERVERS)) == 82

def ms(day, end=False):
    return int(dt.datetime.fromisoformat(f"2026-{day}T{'23:59:59' if end else '00:00:00'}+00:00").timestamp() * 1000)

def prepare(key, cfgs, name, start, end, ac=0, rank=0, prerequisite="", deadline="", category="candidate"):
    payloads = [{"activityConfigId": str(cfg), "previewTime": 0, "endShowTime": 0,
                 "startTime": ms(start), "endTime": ms(end, True), "acrossServer": ac,
                 "acrossServerRank": rank, "name": f"26黑五节-W2-{name}-{cfg}", "servers": [SERVERS]}
                for cfg in cfgs]
    path = ROOT / f"{key}_payload.json"
    path.write_text(json.dumps(payloads, ensure_ascii=False, indent=2), encoding="utf-8")
    matches = []
    for p in payloads:
        for a in ORDERS:
            if str(a.get("activityConfigId")) != p["activityConfigId"]:
                continue
            overlap = sorted(set(SERVERS) & {str(s) for group in (a.get("servers") or []) for s in group}, key=int)
            timed = p["startTime"] <= a.get("endTime", 0) and a.get("startTime", 0) <= p["endTime"]
            if overlap and (timed or a.get("status") in (8, 11, 14)):
                matches.append({"cfg": p["activityConfigId"], "id": a["id"], "status": a.get("status"), "servers": len(overlap), "time_overlap": timed})
    result = subprocess.run(["node", str(SKILL), "--env", "prod", "--file", str(path), "--dry-run"],
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
    (ROOT / f"{key}_dryrun.log").write_text(result.stdout + result.stderr, encoding="utf-8")
    validation = {"key": key, "activity": name, "ao": cfgs, "utc": f"2026-{start} 00:00:00 ~ 2026-{end} 23:59:59",
                  "server_count": len(SERVERS), "groups": 1, "payloads": len(payloads), "returncode": result.returncode,
                  "scan_rows": len(ORDERS), "matches": matches, "prerequisite": prerequisite, "not_submitted": True,
                  "deadline": deadline, "category": category, "start": start, "end": end, "acrossServer": ac, "acrossServerRank": rank,
                  "validated_utc": dt.datetime.now(dt.UTC).isoformat()}
    (ROOT / f"{key}_validation.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")
    assert result.returncode == 0 and "[DRY-RUN] 仅预览, 不发送" in result.stdout, result.stderr
    active = [m for m in matches if m["status"] in (2, 4, 5, 7, 9, 8, 11, 14)]
    state = "PASS" if not active else "已有单/阻塞，禁止重复提交"
    if category == "pending":
        state += "；待用户定，不在可提交集合"
    message = f'{name} / AO {"+".join(map(str,cfgs))} / {start}~{end} UTC / {len(SERVERS)}服 / dry-run exit={result.returncode} {state}，全量查重{len(ORDERS)}行，匹配={active} / 前提：{prerequisite} / 证据={ROOT / (key + "_dryrun.log")}；未提交。'
    subprocess.run(["python", "-X", "utf8", r"C:\ADHD_agent\CodexDispatch\dispatch.py", "report", "--session", SESSION,
                    "--status", "已改未验", "--msg", message], check=True, encoding="utf-8")
    print(f'{key}: {state}, {len(payloads)} payload(s), exit={result.returncode}', flush=True)
    return validation

if __name__ == "__main__":
    plans = [
        ("01_双倍券", [103740, 103741], "双倍券领券与专区", "11-21", "12-01", 0, 0, "用户11-19延长至12-01，两AO同窗同82服；3740000,2100回收随实例结束顺延到UTC12-01 23:59:59；audit已含回收配置，部署和DLC实际生效待确认；与折扣券一期重叠但券/礼包不共用，二期12-02首尾相接不重叠", "11-20", "candidate"),
        ("02_航海P2", [102816, 102269], "航海P2与巡航BP", "11-21", "11-24", 0, 0, "与双倍券一起11-20前提未来窗；P1/P2不同AO且共享103911首尾不重叠，无需等P1结束；主AO带开101359/101842/100654/103911，BP102269单提；audit配置的线上加载待发版人确认", "11-20（提前提未来窗口）", "candidate"),
        ("03_挖孔宿主", [108502], "深渊探宝", "11-23", "11-29", 0, 0, "宿主自动带开101048/103913/101845；禁止三子活动另提；与102278/106031同窗；!5848内容已在audit，audit版本服务端部署/热更须11-23开榜前完成并配套DLC", "11-22", "candidate"),
        ("04_挖孔BP", [102278], "深渊探宝通行证", "11-23", "11-29", 0, 0, "与108502同窗同服，GroupSchedule未绑定，必须单提；旧102270本期不提；配置与对应DLC/服务端加载待发布负责人核实", "11-22", "candidate"),
        ("05_深渊加冕", [106031], "深渊加冕", "11-23", "11-29", 1, 1, "82服一组仅为预演方案，影响竞争格局，必须用户确认A6后才能提交；!5848内容已在audit，11-23开榜前部署/热更并配套DLC；前20奖励为永久皮", "11-22", "candidate"),
        ("06_每日礼包P2", [103016], "每日礼包P2", "11-23", "11-29", 0, 0, "独立单，固定7天；不等于宿主自动带开的每日充值103913；旧备注11-13~19失效；leader 11-19 10:56确认以11-18用户已定现役HTML为排期真源", "11-22", "candidate"),
        ("07_团购", [150501], "黑五团购", "11-23", "12-06", 1, 1, "82服一组仅为预演方案，影响首达/服务器榜竞争，必须用户确认A6；!5446已在audit，需确认audit版服务端已部署；计分白名单少14包及双倍券专区计分待A3；合服出生服归属风险未核；最后24小时购买期", "11-22", "candidate"),
        ("08_航海P3", [102817, 102277], "航海P3与巡航BP", "11-25", "11-29", 0, 0, "P2结束后顺接；主AO带开101360/101843/100655/103911；BP102277单提；确认共享103911旧实例已结束，配置及客户端版本待发版人核实", "11-24", "candidate"),
        ("09_海妖驯养", [106150], "3735海妖驯养礼包", "11-26", "11-29", 0, 0, "按11-18新推荐切分海妖11-26~29、英雄11-30~12-02、船只12-03~06，覆盖旧11-25~26；PlayerLv14~99且has_mecha>=1；需要3735专页DLC，线上版本未新鲜核；已按推荐执行，可调", "11-24（按任务书提前准备）", "candidate"),
        ("10_秋林宁芙", [106112], "秋林宁芙典藏", "11-26", "12-06", 0, 0, "独立阶梯礼包；与106111黑天鹅11-25结束顺接；audit已有配置，秋林宁芙背景/互动资源对应DLC上线待发版人确认", "11-25", "candidate"),
        ("11_折扣券一期", [103745], "黑五折扣券第1期", "11-26", "11-28", 0, 0, "audit-2026-11-18已含AO103745及CouponRebate=1,10，无需dev→master；audit版本服务端部署重启（仅热更不够）+DLC仍需完成；统一发布目标11-23前，折扣券最晚11-25；第2期为103746", "11-25（发布目标11-23前）", "candidate"),
        ("12_黑金至尊_已有单核验", [106153], "黑金至尊已提单核验", "11-21", "12-06", 0, 0, "已有15480 status5，11-16~12-06，93服存量单覆盖当前82服，部署回执另核；本payload仅验证查重，禁止提交、禁止自行撤旧单", "已提：15480", "existing"),
        ("13_钓鱼_待用户定", [10072106], "钓鱼大师暂定", "11-25", "11-29", 1, 1, "待用户定；只做参数预演，不列入提交集合；配套10072107/08/09由专用Bindings自动创建，拼图10072111由GroupSchedule带开；需钓鱼正式代码/配置/完整视频DLC与服务端部署确认", "待用户定（建议11-24前）", "pending"),
        ("14_W3英雄期_附录", [106151], "3735英雄期后续", "11-30", "12-02", 0, 0, "W3附录：与海妖/船只不重叠；沿11-18推荐切分，未提交；已按推荐执行，可调", "11-29", "appendix"),
        ("15_W3船只期_附录", [106152], "3735船只期后续", "12-03", "12-06", 0, 0, "W3附录：与海妖/英雄不重叠；沿11-18推荐切分，未提交；已按推荐执行，可调", "12-02", "appendix"),
    ]
    selected = plans[:1] if "--coupons-only" in sys.argv else plans
    validations = [prepare(*plan) for plan in selected]
    if "--coupons-only" in sys.argv:
        old = json.loads((ROOT / "plan_validations.json").read_text(encoding="utf-8"))
        updated = {v["key"]: v for v in validations}
        validations = [updated.get(v["key"], v) for v in old]
    (ROOT / "plan_validations.json").write_text(json.dumps(validations, ensure_ascii=False, indent=2), encoding="utf-8")
    if len(validations) > 1:
        candidates = []
        for v in validations:
            if v["category"] == "candidate":
                assert not [m for m in v["matches"] if m["status"] in (2,4,5,7,9,8,11,14)]
                candidates.extend(json.loads((ROOT / (v["key"] + "_payload.json")).read_text(encoding="utf-8")))
        path = ROOT / "W2_候选14单_未批准提交.json"
        assert len(candidates) == 14
        path.write_text(json.dumps(candidates, ensure_ascii=False, indent=2), encoding="utf-8")
        run = subprocess.run(["node", str(SKILL), "--env", "prod", "--file", str(path), "--dry-run"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
        (ROOT / "W2_聚合dryrun.log").write_text(run.stdout + run.stderr, encoding="utf-8")
        assert run.returncode == 0 and "[DRY-RUN] 仅预览, 不发送" in run.stdout
        print("Candidate aggregation: 14 -> 14, exit=0. All unapproved; no submit was called.", flush=True)
