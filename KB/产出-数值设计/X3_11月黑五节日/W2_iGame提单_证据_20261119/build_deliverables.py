"""Generate the review packet from saved read-only evidence. Never writes game configuration."""
import datetime as dt
import hashlib
import html
import json
from pathlib import Path
import subprocess
import sys
import markdown

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
STEM = "W2_iGame提单清单_20261119"
SNAP = json.loads((ROOT / "source_snapshot.json").read_text(encoding="utf-8"))
PLANS = json.loads((ROOT / "plan_validations.json").read_text(encoding="utf-8"))
TABLES = json.loads((ROOT / "tables.json").read_text(encoding="utf-8"))
ORDERS = json.loads((ROOT / "orders_all.json").read_text(encoding="utf-8"))
AUDIT = json.loads((ROOT / "audit_release_evidence.json").read_text(encoding="utf-8"))
EXTENSION = json.loads((ROOT / "coupon_extension_checks.json").read_text(encoding="utf-8"))
AUTHORIZATION = json.loads((ROOT / "submission_authorization.json").read_text(encoding="utf-8"))
SUBMISSION_PATH = ROOT / "真提交_20261119/submission_state.json"
SUBMISSION = json.loads(SUBMISSION_PATH.read_text(encoding="utf-8")) if SUBMISSION_PATH.exists() else {"orders":[]}
SUBMITTED = {r["cfg"]:r for r in SUBMISSION["orders"] if r.get("verified")}
PRE_MERGE = json.loads((ROOT / "提交前合服核查_20261119/preflight_result.json").read_text(encoding="utf-8"))
WHITELIST = json.loads((ROOT / "团购白名单核查_20261119/validation.json").read_text(encoding="utf-8"))
assert WHITELIST["passed"]
REPO = r"C:\x3-project"

def git(*args):
    return subprocess.check_output(["git", "-C", REPO, *args]).decode("utf-8-sig")

def cell(value):
    return str(value).replace("|", "／").replace("\n", " ")

def table(headers, rows):
    return "\n".join(["|" + "|".join(headers) + "|", "|" + "|".join("---" for _ in headers) + "|"] +
                     ["|" + "|".join(cell(x) for x in row) + "|" for row in rows])

def fmt(value, offset=0):
    return (dt.datetime.fromtimestamp(value / 1000, dt.UTC) + dt.timedelta(hours=offset)).strftime("%m-%d %H:%M:%S")

def window(payload, offset=0):
    return f'{fmt(payload["startTime"], offset)} → {fmt(payload["endTime"], offset)}'

def submission_result(payload):
    row=SUBMITTED.get(payload["activityConfigId"])
    return f'单号{row["id"]}；status={row["status"]}' + (" 待审核" if row["status"]==2 else "") if row else "未提交"

def current_prerequisite(plan):
    text=plan["prerequisite"]
    if plan["ao"][0] in (106031,150501):
        text=text.replace("82服一组仅为预演方案，影响竞争格局，必须用户确认A6后才能提交", "用户已批准82服一组")
        text=text.replace("82服一组仅为预演方案，影响首达/服务器榜竞争，必须用户确认A6", "用户已批准82服一组")
    text=text.replace("是否补齐待审核改配置", "14包已由!5801补齐、!5808带入dev，audit已包含；待确认正式服热更")
    text=text.replace("计分白名单少14包及双倍券专区计分待A3", "14包已在df/dev/audit/master，仍须确认正式服热更；双倍券专区是否计分仍待定")
    text=text.replace("合服出生服归属风险未核", "合服出生服计分/收件人链路已核，原码账本9/9回归通过")
    return text

remote = dict(line.split()[::-1] for line in (ROOT / "remote_refs.txt").read_text(encoding="utf-8-sig").splitlines() if line.strip())
assert all(remote.get("refs/heads/" + ref.split("/")[-1]) == sha for ref, sha in SNAP["refs"].items())
release = {}
for ref in SNAP["refs"]:
    trigger = git("show", f'{SNAP["refs"][ref]}:server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs')
    bargain = git("show", f'{SNAP["refs"][ref]}:server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.ServerRechargeBargain.cs')
    release[ref] = {"skip_all_activity_recycle": "IsActivityCloseRecycleReason" in trigger,
                    "bargain_paid_recovery": "paidRecovery" in bargain}
bindings = git("show", "origin/dev_festival:server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Bindings.cs")
(ROOT / "fishing_bindings_source.cs.txt").write_text(bindings, encoding="utf-8")
assert "AddNewActivityIds(missing, activity.startTime, activity.endTime" in bindings
(ROOT / "release_content_checks.json").write_text(json.dumps(release, ensure_ascii=False, indent=2), encoding="utf-8")

blackgold = next(a for a in ORDERS if a["id"] == 15480)
responses = blackgold.get("responses") or []
responses = json.loads(responses) if isinstance(responses, str) else responses
deploy = []
for response in responses:
    data = response.get("data") or []
    deploy.extend(json.loads(data) if isinstance(data, str) else data)
receipt = {"id": 15480, "status": blackgold["status"], "responses": len(deploy), "deploy_success": sum(x.get("deploy") == "success" for x in deploy)}
(ROOT / "15480_receipt_summary.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
assert receipt["deploy_success"] == receipt["responses"] == 93

ao = {row["ID"]: row for row in TABLES["origin/dev_festival"]["ActvOnline__ActvOnline"]}
candidates = [p for p in PLANS if p["category"] == "candidate"]
expanded = []
for plan in candidates:
    payloads = json.loads((ROOT / (plan["key"] + "_payload.json")).read_text(encoding="utf-8"))
    for p in payloads:
        cfg = p["activityConfigId"]
        assert ao[cfg]["IsOn"] == "1" and ao[cfg]["TimeController"] == "0"
        expanded.append((plan, p))
assert len(expanded) == 14
assert {p["activityConfigId"] for _, p in expanded}.isdisjoint({"101048", "103913", "101845", "106153", "10072106"})

parts = [
f"# X3 黑五 W2 · iGame 提单清单（2026-11-19）",
"这份清单记录用户批准的14张iGame生产提单及逐单回读结果，供leader跟进审核与发布前提。",
f"**14张新单已获用户批准；已真提交并逐单回读 {len(SUBMITTED)}/14 张。** status=2为待审核，不代表已上线。黑金至尊106153原单15480不重提，钓鱼不提；3735两张W3后续单仍仅列附录。",
"**用户11-19已选“14张都提”**，并批准106031 / 150501采用82服一组、团购白名单补14包。14张单已提；第3件复查发现14包昨天已由!5801补齐、!5808带入dev，本轮逐包核对df/dev/audit/master均通过，无须重复写表或新建零差异MR。分支齐备仍不代表配置已上线。",
f'采集时点：{SNAP["collected_utc"]}（UTC）。iGame 全量 **986 条 / 4 页**；提单下拉框 **104 服**；沿 W1 93 服重筛为 **82 服**。远端 refs 新鲜核对见 `W2_iGame提单_证据_20261119/remote_refs.txt`。',
f'**11-19 10:56 leader审查修订**：正式发布依据为 **audit-2026-11-18 @{AUDIT["remote_sha"][:12]}**（本轮远端核对一致）；排期由leader确认采用11-18用户已定的现役HTML。audit内容齐备不等于线上已部署，部署/热更与DLC仍须确认。',
"**11-19 11:17 用户改口（leader转达）**：双倍券103740 / 103741延长至UTC **12-01 23:59:59**，开始仍为11-21 00:00:00，共11天。14:43用户已批准按该窗口真提交；其余窗口沿已确认清单。",
"## 1. 优先交审：双倍券（最晚 11-20 提）",
"103740领券 + 103741礼包专区，必须同窗、同82服；UTC **11-21 00:00:00 → 12-01 23:59:59**，共11天。北京时间 **11-21 08:00:00 → 12-02 07:59:59**（分钟口径约12-02 08:00）。两张独立单，无GroupSchedule自动绑定。",
table(["AO", "UTC（2026 年）", "北京时间（2026 年）", "ac / rk / 分组", "结果"],
      [(p["activityConfigId"], window(p), window(p,8), "0 / 0 / 1 池82服", submission_result(p)) for plan,p in expanded if plan["key"].startswith("01_")]),
"基础代码、配置和界面在线上DLC4781/4793的证据沿用11-18核查，本轮未重新核验线上DLC。**audit-2026-11-18中103740/103741已具备 `3740000,2100` 回收修复**，本次按audit发布；剩余前提是audit版本配置实际部署与配套DLC。master旧值不再作为本次发布阻塞。",
"**延长后与两期折扣券的核对**（audit配置与服务端代码静态核查，不替代实机）：",
table(["折扣券", "UTC窗口", "与双倍券重叠", "核对结论"], [
    ("103745 第1期", "11-26 00:00:00 → 11-28 23:59:59", "11-26～28，共3天", "双倍专区19个SKU及其原价包均无Allowance；与所有23个挂Allowance礼包零交集，一单不叠加使用两类券"),
    ("103746 第2期", "12-02 00:00:00 → 12-04 23:59:59", "无；双倍券结束后1秒开", "首尾相接、不重叠，双倍券已在12-01结束；第2期仍按原窗口"),
]),
"**回收结束时点同步顺延**：103740和103741都保留 `ItemRecycle=3740000,2100`；以新实例结束时间 **UTC 12-01 23:59:59 / 北京时间12-02 07:59:59** 触发结束流程，每张剩余双倍券折为1钻；**本期原11-28不再结束、不在该日回收**。折扣券一期11-28结束只回收1278/1279，不回收3740000。完成未领取奖励仍按实例结束补发并套用回收，不能继续按旧11-28口径描述。服务端发布目标11-23前不变，回收配置最终必须在新结束时点前实际生效。",
f'延长核验：`coupon_extension_checks.json`，检查时点{EXTENSION["checked_utc"]}；双倍券11天、一期重叠259200秒、二期重叠0秒。服务端购买扩展参数仍只接受空或价格字段，阻止同单夹带另一券的折扣请求。',
"证据：`W2_iGame提单_证据_20261119/01_双倍券_payload.json`、`01_双倍券_dryrun.log`、`01_双倍券_validation.json`。本组已优先逐步回报 leader。",
"## 2. W2 新单（按最晚提单日排列）",
"每行是一张iGame单，均覆盖当前82服；106031跨服榜 / 150501团购按用户批准用82服一组。提交前986条单查重无命中，逐单提交前再查最近单；每张POST后GET详情回读cfg、窗口、82服、ac/rk及状态。待审核单须审批人放行，发布前提另见第3节。",
table(["序", "活动 / AO", "原最晚提单日", "UTC（2026）", "北京时间（2026）", "ac / rk", "单号 / 回读状态"],
      [(i, f'{ao[p["activityConfigId"]]["ActvName"]} / {p["activityConfigId"]}', plan["deadline"], window(p), window(p,8), f'{p["acrossServer"]}/{p["acrossServerRank"]}', submission_result(p)) for i,(plan,p) in enumerate(expanded,1)]),
"精确边界沿本案 W1 成功提单：UTC 00:00:00 开、最后一天 23:59:59 关（毫秒）；相邻期之间 1 秒，无重叠。技能通用检查表有“次日 00:00”写法，本案优先沿已验证先例，不混用两种边界。previewTime / endShowTime 均为 0（所有候选 AO 的 PreviewTime 空）。",
"## 3. 每组单的前提与依赖",
table(["单组", "前提 / 依据"], [(p["activity"] + "（" + "+".join(map(str,p["ao"])) + "）", current_prerequisite(p)) for p in candidates]),
"### 自动带开：不额外提交",
table(["宿主", "自动带开的子 AO", "依据"], [
    ("108502 深渊探宝", "101845 深渊拼图；103913 每日豪礼；101048 深渊探宝累充", "GroupSchedule 10806 / 10807 / 10808，StartTime=0、DurationType=2；三支均有"),
    ("102816 航海P2", "101359 巡游集市；101842 巡游拼图；100654 罗盘累充；103911 每日豪礼", "GroupSchedule 10794～10797，同窗"),
    ("102817 航海P3", "101360 巡游集市；101843 巡游拼图；100655 罗盘累充；103911 每日豪礼", "GroupSchedule 10798～10801，同窗"),
    ("10072106 钓鱼（待定）", "10072107 战令；10072108 鱼币兑换；10072109 每日补给；10072111 拼图", "前三项由 FishingGame/Bindings.cs 创建同窗子实例；拼图为GroupSchedule 12263。10072120/21 IsOn=0，不提交"),
]),
"航海 BP **102269 / 102277**、挖孔 BP **102278**、榜 **106031** 均没有上述自动绑定，已在新单清单单列。每日礼包 **103016** 与每日充值 **103913** 是两个不同活动，前者独立提，后者随宿主。",
"### 发布前提的新鲜核查",
table(["项目", "master（对照）", "dev（对照）", "df（对照）", "audit-2026-11-18（正式依据）", "剩余执行前提"], [
    ("回收不计440分（!5848 / !5849）", "标志方法不存在", "方法存在", "方法存在", "方法及调用存在；!5848内容逐文件一致", "audit版服务端部署/热更须11-23开榜前完成，配套DLC；分支已有不等于线上已生效"),
    ("团购重复现金恢复（!5446）", "paidRecovery存在", "paidRecovery存在", "paidRecovery存在", "paidRecovery存在；官方工具确认!5446为audit祖先", "确认audit版服务端实际已部署；统一要求11-23开团购前完成，不再追master是否合入"),
    ("双倍券3740000回收", "两个AO均空", "两个AO均已配", "两个AO均已配", "两个AO均为3740000,2100", "发布audit配置并配套DLC；目标11-23前，回收随实例顺延至UTC12-01 23:59:59，须此前实际生效"),
    ("折扣券103745 / CouponRebate", "AO与列均不存在", "已存在；1,10", "已存在；1,10", "103745存在且开启；列存在；值1,10", "audit版服务端部署重启+DLC（仅热更不够）；统一目标11-23前，折扣券11-26开窗前必须完成"),
]),
"audit证据为 `audit_release_evidence.json`（远端SHA、14个候选AO及内容字段），官方工具结果为 `audit_MR5446_5848_content.log`：!5446已是audit祖先，!5848虽提交号不同但内容逐文件一致。master/dev/df仅保留作差异对照，**发布结论以audit为准，不要求dev→master**。线上部署版本与DLC仍由发布负责人确认。",
"## 4. 已提单审计：黑金至尊不重提",
f'**106153：单号15480，status={blackgold["status"]}，UTC {window(blackgold)}；北京时间 {window(blackgold,8)}，原93服。部署回执 **93/93 success**。当前82服全部被覆盖。已提单核验的dry-run命中该单（82服重叠），按预期判“已有单，禁止重提”。**',
"现存黑五单的服范围仍是合服前 93 服，包含本次剔除的 11 个源服。这是已存在单的历史范围；本轮只审计，不自动撤单、不改时间、不为补服再开同 AO。",
]

scope = {r["ID"] for r in TABLES["origin/master"]["ActvOnline__ActvOnline"] if r.get("GroupId") in ("168","173")}
existing = [a for a in ORDERS if a.get("status") in (2,4,5,7,9) and a.get("endTime",0) >= int(dt.datetime(2026,11,21,tzinfo=dt.UTC).timestamp()*1000)
            and ("黑五" in (a.get("name") or "") or str(a.get("activityConfigId")) in scope)]
parts += [table(["单号", "AO / 单名", "UTC", "状态", "原服数 / 现役覆盖"], [
    (a["id"], f'{a["activityConfigId"]} / {a.get("name","")}', window(a), a["status"],
     f'{sum(map(len,a.get("servers") or []))} / {len(set(SNAP["servers"]) & {str(s) for g in a.get("servers") or [] for s in g})}') for a in sorted(existing,key=lambda a:a["id"])]),
"本批提交前与986条现有单按同cfg×同服×窗口查重为0，并检查卡单；提交后的14张按本轮单号识别，不能再当缺单重提。原料见 `真提交_20261119/orders_before_submit.json`，POST/GET原文与核对结果见 `真提交_20261119/submission_state.json`。",
"## 5. 排期与提前提单（leader已确认）",
"1. **W2段统一为11-23～11-29 UTC（7天）**，每日礼包103016同窗。依据为11-18用户已定的现役排期HTML；leader linkang-3f于11-19 10:56明确确认。AO备注中的11-20～26与11-13～19均为旧备注，不据此提交，也未修改这些备注。",
"2. **排期来源已收口**：以 `黑五排期总览/黑五后两周排期_20261118.html` 为真源（leader确认）；双倍券止日由11-19 11:17用户最新改口覆盖为12-01，其余不变，不再挂GSheet待定。",
"3. **航海P2与双倍券一起在11-20前提未来窗口**：P1为102815、P2为102816，不同AO；共享子活动103911的两期窗口首尾不重叠，无需等P1结束后才提。P2仍按11-21 00:00:00 UTC开始、11-24 23:59:59结束，BP102269同窗。dry-run查重未命中，不存在已知的未来窗口查重限制；但dry-run没有调用提交接口，不能据此声称服务端已受理未来窗口。真提交如被平台拒绝，原样报leader，禁止自动延后开始时间或强制绕过。",
"4. **3735新窗覆盖旧窗**：海妖106150按11-26～29；英雄106151按11-30～12-02；船只106152按12-03～06。前两周页面的旧“海妖11-25～26/11-24提”不再控制开窗；提单准备仍提前放在11-24节点。三个窗口不重叠。已按11-18券团购文档推荐切分执行，可调。",
"5. 折扣券文档11-18早版写“103745复用两期”，**当前dev/df已分103745一期、103746二期**。W2只提103745；二期103746（12-02～04）留W3，不能把旧复用草案带上线。",
"## 6. 钓鱼与W3附录（不进入W2新单集合）",
table(["类别", "AO", "UTC", "北京时间", "dry-run / 约束"], [
    (p["category"], "+".join(map(str,p["ao"])), window(json.loads((ROOT/(p["key"]+"_payload.json")).read_text(encoding="utf-8"))[0]),
     window(json.loads((ROOT/(p["key"]+"_payload.json")).read_text(encoding="utf-8"))[0],8),
     "exit0；" + ("待用户定；禁止提交" if p["category"]=="pending" else "仅后续参数预演，未提交")) for p in PLANS if p["category"] in ("pending","appendix")]),
"钓鱼以82服一组、ac1/rk1暂演；窗口11-25～29尚未定稿。W3签到101412、折扣券二期103746、老虎机103791、航海P4 102818等不在本次W2新单范围，后续另审。",
"## 7. 服务器范围与合服映射",
"保持同一节日覆盖：W1 93服 ∩ 当前iGame下拉框 ∩ Server.MergeTo为空 = **82服**。本轮已复核audit中82服的MergeTo均为空，与原master筛选结果一致。不自动增补新满35天的服或9998审核服；下拉框中不在W1范围的22服未加入。覆盖范围已通过leader审查，跨服如何分组另见A6。",
table(["剔除源服", "合并至", "iGame下拉框"], [(r["id"],r["mergeTo"],"已不在") for r in SNAP["removed"]]),
f'**真提交前合服核查通过**：检查时点{PRE_MERGE["checked_utc"]}；最新master/audit的Server.MergeTo及iGame下拉框共同确认82服无合并源服，11个源服的目标全部覆盖。团购校验hostServerId而以OriginServerID分别累计/解锁；结算按出生服贡献者的玩家ID发奖，原出生服退出下拉框不会直接过滤收件人。未修改audit账本及模型定向回归9/9通过；对应audit线上部署仍是生效前提。证据：`提交前合服核查_20261119/合服核查结论.md`。',
"完整82服（所有单同范围；跨服82服一组已获用户批准）：",
"```text\n" + ",".join(SNAP["servers"]) + "\n```",
"## 8. 用户决定与剩余前提",
f'- **A1 已批准并执行**：用户选“14张都提”；本轮已提交并回读{len(SUBMITTED)}/14，审批状态见逐单表。黑金至尊不重提、钓鱼不提。',
"- **A2 发布前提跟踪**：以上内容均已在audit-2026-11-18；剩余是audit版服务端部署/热更在11-23前完成及配套DLC，折扣券涉及配置列变更需部署重启。发布负责人确认实际版本；本文未执行发布。",
"- **A3 已补齐，剩正式服生效确认**：新鲜拉取远端后，14包在df、dev、audit、master中均唯一命中ScoreGroupId=1；积分=ceil(美元)×250，AllowCash/WebGift/GoldBrick均为1。源提交7a349a69525已通过[df !5801](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5801)及[dev !5808](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5808)合入，原补丁实际补17包（包含这14包及950401～403）。本轮无配置修改、无新MR，未重跑ExportTable；11-18原落地记录已有导表exit0，不冒充本轮验证。必须在11-23 00:00 UTC团购开前确认正式服热更。双倍券专区是否计团购分仍待定，不混入这14包。",
table(["白名单核验分支", "新鲜远端SHA", "14包结果"], [(b,v["sha"][:12],"14/14；分组、积分、支付渠道通过") for b,v in WHITELIST["branches"].items()]),
"- **A4 已收口（不再待拍板）**：leader确认11-18现役HTML，双倍券结束改按11-19用户最新口径12-01；航海P2与双倍券一起11-20前提未来窗口，无需等P1结束。",
"- **A5 钓鱼**：11-25～29是否正式开，以及正式代码/资源/服务端版本前提。当前仅暂定参数预演。",
"- **A6 跨服竞争分组已获用户批准**：106031深渊加冕 / 150501团购均用82服一组，与W1口径一致。团购按出生服分别计分与解锁，82为物理承载服范围。",
"3735切分已按推荐执行，可调。任何删除/撤单请求均另停，不在本轮执行。",
"## 9. 证据与接手方式",
"- 唯一交审入口：本文及同名HTML。来源任务书：`交接_W2_iGame提单清单_20261119.md`；排期：`黑五排期总览/黑五后两周排期_20261118.html`；历史发布核查：`黑五券与团购_排期核查与提单准备_20261118.md`。",
"- iGame GET原料：`W2_iGame提单_证据_20261119/orders_page1~4.json`、`orders_all.json`、`dropdown_raw.json`；Server/AO/GroupSchedule三分支只读快照与refs：`source_snapshot.json`、`tables.json`、`remote_refs.txt`。",
"- 每组payload、dry-run日志与validation一一配套；`plan_validations.json`为汇总。`W2_候选14单_未批准提交.json`仅含14张候选，排除了自动子活动、已有黑金单、钓鱼和W3附录；官方脚本聚合后14→14，日志`W2_聚合dryrun.log`。",
"- 真提交入口：`submit_authorized_w2.py --submit-approved`，显式校验授权、先合服/全量查重、每POST持久化回执并GET回读；不自动重发不确定POST，也不审批/取消活动。已有14张回执后禁止再跑新一轮提交；如需查状态用GET详情。本轮没有配置commit/MR。",
"- 白名单接管：`团购白名单核查_20261119/核查结论.md`和`validation.json`保存14包价格链、四分支SHA、实际Score行和已合并MR；`verify_bargain_whitelist.py`可重复只读核对。旧11-18文档A-3的缺14包结论早于其末尾!5801落地节，不能继续据此补重复行。",
"- 回执与下一件：`submission_authorization.json`记录授权和已提单；`真提交_20261119/submission_state.json`记录每单原始响应。第1～3件已收口；下一件圣诞v1.0排期（按最新目录说明含异族替P2/P4及W4贬值转盘）。逐步回报见`C:/ADHD_agent/CodexDispatch/reports/01a1f1a8-9113-7120-acd3-c9bf2246cb81.md`。",
]

md = "\n\n".join(parts) + "\n"
md_path = PARENT / (STEM + ".md")
md_path.write_text(md, encoding="utf-8", newline="")
body = markdown.markdown(md, extensions=["tables","fenced_code"])
css = """
:root{color-scheme:light;--ink:#1b2734;--muted:#546478;--line:#d8e0e9;--navy:#15314c;--bg:#f2f5f8}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 'Microsoft YaHei',system-ui,sans-serif}
header{background:var(--navy);color:white;padding:28px max(24px,calc((100vw - 1440px)/2));border-top:6px solid #d4a856}
header span{font-size:14px;letter-spacing:1px;color:#d8e2ee}header strong{display:block;font-size:28px;margin:8px 0;color:#fff}
main{max-width:1496px;margin:24px auto;padding:32px;background:white;border:1px solid var(--line);border-radius:10px}
h1{font-size:26px;line-height:1.35;margin:0 0 20px}h2{font-size:22px;margin:42px 0 16px;padding-top:12px;border-top:2px solid var(--line)}h3{font-size:18px;margin:26px 0 12px}
p{margin:14px 0}strong{color:#15314c}code{font:14px/1.6 Consolas,monospace;background:#edf2f7;padding:2px 4px;border-radius:3px;overflow-wrap:anywhere}
pre{overflow:auto;padding:16px;background:#edf2f7;white-space:pre-wrap;overflow-wrap:anywhere}pre code{padding:0}
.table-scroll{overflow:auto;margin:18px 0;border:1px solid var(--line);border-radius:6px}table{border-collapse:collapse;width:100%;min-width:920px;font-size:14px;line-height:1.6}
th,td{padding:12px 14px;border-right:1px solid var(--line);border-bottom:1px solid var(--line);vertical-align:top;text-align:left}th{background:#eaf0f6;color:#213c56;font-weight:700}tr:last-child td{border-bottom:0}tbody tr:nth-child(even){background:#f8fafc}td{min-width:100px;overflow-wrap:anywhere}
li{margin:10px 0}a{color:#145da0}footer{color:var(--muted);font-size:14px;margin:24px 0;text-align:center}
@media(max-width:800px){main{margin:12px;padding:20px}header{padding:20px}h1{font-size:23px}}
@media print{body{background:white}main{margin:0;border:0;padding:0}header{padding:12px}h2{break-after:avoid}.table-scroll{overflow:visible}table{min-width:0;font-size:10px}th,td{padding:4px}}
"""
body = body.replace("<table>", '<div class="table-scroll"><table>').replace("</table>", "</table></div>")
page = '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>黑五W2 iGame提交回执</title><style>' + css + '</style></head><body><header><span>PROD · 已获授权并真提交 / 状态以逐单回读为准</span><strong>黑五 W2 · iGame 提交回执</strong>' + f'{len(SUBMITTED)}/14张已提交并回读 · 82服 · status2须审批人放行' + '</header><main>' + body + '</main><footer>2026-11-19 · POST / GET详情逐单留证 · 提单状态与配置/代码发布状态分开跟踪</footer></body></html>'
html_path = PARENT / (STEM + ".html")
html_path.write_text(page, encoding="utf-8", newline="")
checks = {"candidate_payloads":len(expanded), "candidate_bundles":len(candidates), "all_dryrun_bundles":len(PLANS), "existing_review_rows":len(existing),
          "all_dryrun_exit0":all(p["returncode"]==0 for p in PLANS), "master_content_fix":release["origin/master"],
          "md_sha256":hashlib.sha256(md_path.read_bytes()).hexdigest(), "html_sha256":hashlib.sha256(html_path.read_bytes()).hexdigest(),
          "not_submitted":not bool(SUBMITTED), "submitted_count":len(SUBMITTED),
          "submitted_orders":[{"cfg":r["cfg"],"id":r["id"],"status":r["status"]} for r in SUBMITTED.values()],
          "schedule_source":"11-18 current HTML; leader confirmed 11-19 10:56",
          "release_branch":AUDIT["branch"], "release_sha":AUDIT["remote_sha"], "audit_content_checks":AUDIT["checks"],
          "cross_grouping_user_approved":[106031,150501]}
checks["bargain_whitelist"] = {"passed":WHITELIST["passed"],"existing_merged_mrs":[5801,5808],"new_config_changes":False,"new_export_run":False}
checks["double_coupon_extension"] = {"end_utc":EXTENSION["double_end_utc"], "duration_days":EXTENSION["duration_days"],
                                      "discount_overlap_seconds":[w["overlap_seconds"] for w in EXTENSION["windows"]]}
(ROOT / "deliverable_checks.json").write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"markdown":str(md_path),"html":str(html_path),"checks":checks},ensure_ascii=False,indent=2))
