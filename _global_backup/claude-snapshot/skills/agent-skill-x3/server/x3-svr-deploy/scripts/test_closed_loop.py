# coding=utf-8
# pyright: reportOptionalSubscript=false, reportOptionalMemberAccess=false, reportOptionalIterable=false, reportOptionalCall=false, reportOperatorIssue=false, reportArgumentType=false, reportCallIssue=false, reportAttributeAccessIssue=false
# 同 test_gate.py:测试里大量直接取 state_get / re.match / problems() 的返回值,这些 helper 可以返回 None,
# 断言式单测里正是要它炸出来,不为满足类型收窄改写断言。
"""部署闭环单测:部署前改动分析 / 部署前后通知 / 部署后监控。网络全 mock,git 用临时仓库。

Feature: 部署前分析
  Scenario: 只有配置改值与 Hotfix 改动
    Given 线上版本 C_prev 到新构建 C_new 之间只合入了改配置值和 Hotfix 代码的 MR
    When  analyze
    Then  结论为「可热更」,并建议改走 x3-svr-hotfix
  Scenario: 表结构变更 / 主工程改动
    Given 某 MR 改了 Config/Proto/ShipSkin.proto,另一提交改了 server/GameServer
    Then  两者都判「需停服」,原因分别点名表名与主工程,整体结论「需停服」
  Scenario: 导表机器人只 bump VersionControl.cs → 判「导表伴随」,不触发停服
  Scenario: 协议 proto → 「需人工判定」;server/Tests → 「不进服务端」
  Scenario: --live 指向已热更上线的提交 → 之前的可热更单元标「已热更上线」,不进新增内容
  Scenario: base 不在本地历史(浅克隆) → exit 1 并提示 deepen
  Scenario: gold master 发单前没分析 / 分析的不是冻结的构建 → --apply exit 4,--force 可越过并留痕

Feature: 更新内容(给群里的 QA / 运营 / 策划看;2026-11-05 gold 复盘)
  Scenario: MR 里最新的提交是「重新导表」收尾
    Given 合并提交 body 里有 GitLab MR 标题「dev_festival 合入 dev:黑五特惠/…(11-05)」
    Then  条目取 MR 标题,并去掉分支名、「合入 dev」、行尾日期
  Scenario: 同一改动分别合进 master / dev → 按清洗后的标题只列一次
  Scenario: 「重新导表」「merge … into」收尾提交、只剩分支名的单元 → 不进更新内容(判定照算)
  Scenario: 条目按关键词聚类(海螺通讯 / 退款回收 / 服务端稳定性 / …),兜不住的进「其他」
  Scenario: 通知每类列 4 条,长条目在标点处断开加「…」,完整清单给 Sheets 登记行链接,不引用本机 analyze 输出
  Scenario: 停服原因写结论:不出现「确认…」待办,协议写强不强更,表结构给代表功能而不是英文表名清单
  Scenario: Sheets「更新内容」列存全量聚类清单;「证据」列不写本机状态文件

Feature: 通知
  Scenario: gold 默认通知,beta/dev 默认不通知,--notify 可覆盖
  Scenario: 部署前通知含维护单号、范围、停放服时刻、版本、停服原因与群关键词,无 markdown
  Scenario: 发送先预览后 --send;errcode≠0 记待补并给补发命令,不抛异常

Feature: 部署后监控
  Scenario: 基线没有的 error 签名新增 ≥5 条 → CHECK;只新增 warn → PASS
  Scenario: 基线已有的 error 激增 ≥3 倍 → CHECK;未激增 → PASS
  Scenario: 停服前有人登录、放服后没人登录 → CHECK「放服后无人登录」
  Scenario: Loki 查不了 → UNKNOWN,不报 PASS
  Scenario: 收尾在恢复构建之前取确认 commit 记为线上版本,下次 analyze 默认以它为 base

运行:python test_closed_loop.py    退出码 0 = 全过
"""
import argparse
import contextlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

import deploy_cli as d
import analyze as A
import notice as N
import observe as O
import build_gate as bg

def _no_dingtalk(argv):
    raise AssertionError("未 mock 的钉钉通知:单测绝不发真实群")


N._node = _no_dingtalk  # 用例需要时各自替换成假的 node


def _no_cprev(env):
    raise AssertionError("未 mock 的 c-prev:单测不查真实 kadmin / Loki")


A.cprev_main_base = _no_cprev


def _no_loki(*a, **k):
    raise AssertionError("未 mock 的 Loki 查询")


O.V.loki_query = _no_loki

import record as REC  # noqa: E402

ROWS = []  # 登记写入一律落到这里;put() 会吞异常,抛错桩拦不住真实写入,所以用收集型假实现
REC._write = lambda row: (ROWS.append(row), {"url": "https://sheet/row"})[1]

TMP = Path(tempfile.gettempdir()) / "_x3_deploy_closed_loop_state.json"
d.STATE_FILE = TMP
bg.FREEZE_FILE = Path(tempfile.gettempdir()) / "_x3_deploy_closed_loop_freeze.json"
allok = True


def check(title, cond):
    global allok
    allok &= bool(cond)
    print(("  [PASS] " if cond else "  [FAIL] ") + title)


def run_(fn, *a):
    buf = io.StringIO()
    code = None
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            fn(*a)
        except SystemExit as e:
            code = e.code
    return code, buf.getvalue()


def ns(**kw):
    base = dict(env="gold", apply=False, force=False, force_reason="")
    base.update(kw)
    return argparse.Namespace(**base)


def reset_state(obj=None):
    TMP.write_text(json.dumps(obj or {}, ensure_ascii=False), encoding="utf-8")
    bg.FREEZE_FILE.unlink(missing_ok=True)


# ---------------- 临时 git 仓库 ----------------
REPO = Path(tempfile.mkdtemp(prefix="x3deploy_analyze_"))


def git(*a):
    r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(REPO), *a],
                       check=False, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def touch(path, text):
    p = REPO / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def commit(msg, **files):
    for path, text in files.items():
        touch(path.replace("__", "/"), text)
    git("add", "-A")
    git("commit", "-q", "-m", msg)
    return git("rev-parse", "HEAD")


def merge_branch(name, msg, **files):
    git("checkout", "-q", "-b", name)
    commit(msg, **files)
    git("checkout", "-q", "master")
    git("merge", "-q", "--no-ff", name, "-m", "Merge branch '%s' into 'master'" % name)
    return git("rev-parse", "HEAD")


git("init", "-q", "-b", "master")
BASE = commit("init", **{
    "server__GameServer__A.cs": "a0",
    "server__GameServer.Hotfix__H.cs": "h0",
    "client__Assets__Res__Config__Proto__ShipSkin.proto": "p0",
    "client__Assets__Res__Config__ProtoGen__ShipSkin.bytes": "b0",
    "client__Assets__Res__Config__ProtoGen__Hero.bytes": "b0",
    "client__Assets__Scripts__CSShared__Common__Version__VersionControl.cs": "v0",
})
HOT_MR = merge_branch("X3NEW-100-hot-master", "X3NEW-100 英雄配置调值", **{
    "client__Assets__Res__Config__ProtoGen__Hero.bytes": "b1",
    "server__GameServer.Hotfix__H.cs": "h1",
})
ROBOT = commit("Merge branch 'X3NEW-100-hot-master' into 'master'-robot-1", **{
    "client__Assets__Scripts__CSShared__Common__Version__VersionControl.cs": "v1"})
SCHEMA_MR = merge_branch("X3NEW-200-shipskin-master", "X3NEW-200 船皮肤加开放时间列", **{
    "client__Assets__Res__Config__Proto__ShipSkin.proto": "p1",
    "client__Assets__Res__Config__ProtoGen__ShipSkin.bytes": "b1",
})
MAIN = commit("X3NEW-300 主工程修复登录", **{"server__GameServer__A.cs": "a1"})
PROTO = commit("X3NEW-400 协议加字段", **{"client__Assets__TFWConfig__Protobuf__skin.proto": "x"})
TESTS = commit("X3NEW-500 补用例", **{"server__Tests__T.cs": "t"})
HEAD = TESTS


def unit_of(units, sha):
    return next(u for u in units if u["sha"] == sha)


print("\n== 部署前分析:路径分类 ==")
check("配置 bytes = 可热更", A.classify("client/Assets/Res/Config/ProtoGen/Hero.bytes")[0] == A.HOT)
check("Hotfix 目录 = 可热更", A.classify("client/Assets/Scripts/CSSharedHotfix/Game/X.cs")[0] == A.HOT)
check("Config/Proto/*.proto = 需停服(表结构)",
      A.classify("client/Assets/Res/Config/Proto/ShipSkin.proto") == (A.STOP, "表结构变更 ShipSkin"))
check("CfgProtos 生成代码 = 需停服(表结构)",
      A.classify("client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ShipSkin.cs")[0] == A.STOP)
check(".meta 跟随本体分类", A.classify("client/Assets/Res/Config/Proto/ShipSkin.proto.meta")[0] == A.STOP)
check("VersionControl.cs = 导表伴随(不算主工程)",
      A.classify("client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs")[0] == A.COMPANION)
check("server/GameServer = 需停服", A.classify("server/GameServer/A.cs")[0] == A.STOP)
check("server/docker = 需停服(镜像构建)", A.classify("server/docker/Dockerfile")[0] == A.STOP)
check("协议 proto = 需人工判定", A.classify("client/Assets/TFWConfig/Protobuf/skin.proto")[0] == A.REVIEW)
check("server/Resource = 需停服(只在启动时加载,热更 CopyFiles 只拷 Assets/Hotfix)",
      A.classify("server/Resource/config/env/env.gold.json")[0] == A.STOP
      and A.classify("server/Resource/Assets/Res/Navmesh/Scene/KvKMap/Navmesh.bytes")[0] == A.STOP)
check("其余未知 server 路径仍需人工判定", A.classify("server/scripts/x.sh")[0] == A.REVIEW)
check("server/Tests = 不进服务端", A.classify("server/Tests/T.cs")[0] == A.NONE)
check("客户端 UI = 不进服务端", A.classify("client/Assets/Scripts/UI/X.cs")[0] == A.NONE)
check("server 根目录构建配置(common.targets 被 csproj Import / MakeLink.py 决定镜像复制目录)= 需停服",
      A.classify("server/common.targets")[0] == A.STOP and A.classify("server/MakeLink.py")[0] == A.STOP)
check("server 根目录其余脚本(Makefile / build.py)= 需人工判定,不当成不进服务端",
      A.classify("server/Makefile")[0] == A.REVIEW and A.classify("server/build.py")[0] == A.REVIEW)
check("文档 = 不进服务端(真实 master 冒烟:server/CLAUDE.md 曾被判人工)",
      A.classify("server/CLAUDE.md")[0] == A.NONE and A.classify("server/GameServer/README.md")[0] == A.NONE)
check("remote-tracking 合并也能取到分支名", A.MERGE_RE.match("Merge remote-tracking branch 'origin/qa' into dev").group(1)
      == "origin/qa")

print("\n== 部署前分析:按 first-parent 单元判定 ==")
units = A.units(str(REPO), BASE, HEAD)
check("每个 first-parent 节点一个单元(MR 合并 / 直接提交 / 机器人)", len(units) == 6)
check("配置+Hotfix 的 MR = 可热更,标题取 MR 里的提交", unit_of(units, HOT_MR)["verdict"] == A.HOT
      and "X3NEW-100" in unit_of(units, HOT_MR)["title"])
check("机器人只改 VersionControl = 导表伴随", unit_of(units, ROBOT)["verdict"] == A.COMPANION)
u = unit_of(units, SCHEMA_MR)
check("改 proto 的 MR = 需停服,原因点名表", u["verdict"] == A.STOP and "表结构变更 ShipSkin" in u["reasons"])
check("主工程提交 = 需停服", unit_of(units, MAIN)["verdict"] == A.STOP)
check("协议提交 = 需人工判定", unit_of(units, PROTO)["verdict"] == A.REVIEW)
check("测试提交 = 不进服务端", unit_of(units, TESTS)["verdict"] == A.NONE)
s = A.summarize(units)
check("整体结论 = 需停服,表名进 schema_tables", s["verdict"] == A.STOP and s["schema_tables"] == ["ShipSkin"])
check("更新条目按需停服 → 需人工判定 → 可热更排序", [x["verdict"] for x in s["items"]] == [A.STOP, A.STOP, A.REVIEW, A.HOT])
check("更新条目不带单号", not any("X3NEW" in x["text"] for x in s["items"]))
many = [{"sha": str(i), "author": "c6robot" if i % 2 else "dev", "title": "配置调值第%02d项" % i + "长" * 80, "verdict": A.HOT,
         "reasons": ["配置改值"], "files": 1, "live": False} for i in range(30)]
many += [{"sha": "s", "author": "c6robot", "title": "导表改了列", "verdict": A.STOP,
          "reasons": ["表结构变更 T%d" % i for i in range(12)], "files": 12, "live": False}]
sm = A.summarize(many)
check("条目全量保留(通知只列摘要、完整清单进 Sheets),跳过导表机器人的可热更产物",
      len(sm["items"]) == 16 and not any("第01项" in x["text"] for x in sm["items"]))
check("机器人单元若需停服照列", any("导表改了列" in x["text"] for x in sm["items"]))
check("条目文字不截断(截断只在通知渲染时按标点做)", all(x["text"].endswith("长" * 80) for x in sm["items"] if x["verdict"] == A.HOT))
check("表名超过 8 张折叠", "等 12 张" in sm["stop_reasons"][0])

print("\n== 更新内容:MR 标题、清洗、去重、聚类(2026-11-05 gold 复盘)==")
# Scenario: MR 里最新的提交是「重新导表」收尾 → 取 GitLab 合并提交 body 里的 MR 标题
git("checkout", "-q", "-b", "side", HEAD)
git("checkout", "-q", "-b", "dev_festival")
commit("X3NEW-黑五特惠礼包配置", **{"server__GameServer.Hotfix__F1.cs": "f1"})
commit("X3NEW-合并 dev 与 dev_festival_11 后重新导表", **{"server__GameServer.Hotfix__F2.cs": "f2"})
git("checkout", "-q", "side")
git("merge", "-q", "--no-ff", "dev_festival", "-m", "Merge branch 'dev_festival' into 'dev'", "-m",
    "dev_festival 合入 dev：黑五特惠/海妖挖孔、公会远航赛组榜、深海鲸歌船套装等（11-05）", "-m", "See merge request x3/x3-project!5124")
FEST = git("rev-parse", "HEAD")
git("checkout", "-q", "-b", "X3NEW-3711-intel-master")
commit("X3NEW-3711 迁城后情报任务点重新找位改为分帧执行", **{"server__GameServer.Hotfix__I1.cs": "i1"})
git("checkout", "-q", "side")
git("merge", "-q", "--no-ff", "X3NEW-3711-intel-master", "-m", "Merge branch 'X3NEW-3711-intel-master' into 'master'")
git("checkout", "-q", "-b", "X3NEW-3711-intel-dev")
commit("X3NEW-3711 迁城后情报任务点重新找位改为分帧执行（dev）", **{"server__GameServer.Hotfix__I2.cs": "i2"})
git("checkout", "-q", "side")
git("merge", "-q", "--no-ff", "X3NEW-3711-intel-dev", "-m", "Merge branch 'X3NEW-3711-intel-dev' into 'dev'")
commit("X3NEW-合并 master 到 qa 后重新导表:刷新全表 md5", **{"client__Assets__Res__Config__ProtoGen__Hero.bytes": "b9"})
SIDE = git("rev-parse", "HEAD")
git("checkout", "-q", "master")
su_ = A.units(str(REPO), HEAD, SIDE)
fu = unit_of(su_, FEST)
check("合并提交取 MR 标题,不取 MR 里最新的「重新导表」提交", fu["title"].startswith("dev_festival 合入 dev：黑五特惠")
      and fu["branch"] == "dev_festival")
sd = A.summarize(su_)
texts = [x["text"] for x in sd["items"]]
check("清洗掉分支名 / 「合入 dev」/ 行尾日期括注", "黑五特惠/海妖挖孔、公会远航赛组榜、深海鲸歌船套装等" in texts)
check("同一改动分别合进 master / dev 只列一次", texts.count("迁城后情报任务点重新找位改为分帧执行") == 1)
check("「重新导表」这类收尾提交不进更新内容", not any("重新导表" in t for t in texts) and len(texts) == 2)
check("按功能聚类", {x["text"][:4]: x["cat"] for x in sd["items"]} == {"黑五特惠": "新功能 / 活动", "迁城后情": "战斗 / 地图 / 公会"})

for raw, want in (
        ("X3NEW-hero-ai-chat: 海螺外语回复不再被截断", "海螺外语回复不再被截断"),
        ("X3-3715 退款回收补漏:经典BP接通回收", "退款回收补漏:经典BP接通回收"),
        ("X3NEW-fix(herochat): chat_stream 本地关流不再误报 Error", "chat_stream 本地关流不再误报 Error"),
        ("X3NEW-guide-pin-fix 新手主线尾段不再钉住续跑点", "新手主线尾段不再钉住续跑点"),
        ("X3NEW-1112后续新入组100%A", "1112后续新入组100%A"),
        ("X3NEW-修复酒馆领取仓容提示 AI-41178", "修复酒馆领取仓容提示"),
        ("X3NEW-3930 【线上问题】集结满员仍不出发 - 服务器 #comment fix(munion): 修复", "集结满员仍不出发"),
        ("海螺「她有事」八卦内容上线（16 语种词条，master）", "海螺「她有事」八卦内容上线（16 语种词条）"),
        ("BP基金：修复跨期退款", "BP基金：修复跨期退款"),
        ("feat/gameserver-gitcommit-label:feat(docker): 服务器镜像增加 GitCommit label", "服务器镜像增加 GitCommit label")):
    check("清洗标题:%s" % raw[:40], A.clean_title(raw) == want)
check("只剩分支名 / MR 标题就是分支名 → 不当描述", A._is_slug("X3NEW-ghost-troop-reconcile-dev")
      and A._is_slug("Dev festival", "dev_festival") and not A._is_slug("海螺外语回复不再被截断"))
check("聚类:海螺 / 退款 / 稳定性 / 其他", [A.category(t) for t in ("hero-ai-chat: BI 调用", "婚纱退款收回", "旧 Hotfix ALC 卸载超时",
                                                             "修复酒馆领取待确认时误报仓库已满")]
      == ["海螺通讯", "退款回收", "服务端稳定性", "其他"])
check("ALC / AB / BI 按英文字母边界匹配:Calculate 不算稳定性,「AB实验」算实验",
      A.category("Calculate 结算") != "服务端稳定性" and A.category("AB实验分组") == "实验与数据")
long_ = "退款残留效果修复第1、2批：婚纱/建筑赐福重算属性，皮肤/框/称号/月卡/加成/士兵等退款收回（观察期只记日志）"
check("长标题在标点处断开加「…」,不硬截半句", A.brief(long_) == "退款残留效果修复第1、2批：婚纱/建筑赐福重算属性…")
check("短标题原样", A.brief("海螺外语回复不再被截断") == "海螺外语回复不再被截断")
lu = [{"sha": "a", "verdict": A.HOT, "title": "X3NEW-海螺外语回复不再被截断", "live": True, "author": "x"},
      {"sha": "b", "verdict": A.STOP, "title": "X3NEW-主程序修复", "live": True, "author": "x"}]
check("已热更上线的非停服项不列,需停服的照列", [x["text"] for x in A.digest(lu)] == ["主程序修复"])

# review 2026-11-11:MR 标题就是分支名时,借同分支标题那条路在真实数据上不触发,停服改动从通知和 Sheets 里静默消失
check("分支名带尾部编号(dev_festival_11)也认出「标题就是分支名」",
      A._is_slug("Dev festival", "dev_festival_11") and A._is_slug("Dev festival", "feature/dev-festival")
      and not A._is_slug("Dev festival 黑五特惠", "dev_festival_11"))


def fu_(sha, title, branch, verdict, reasons=(), live=False):
    return {"sha": sha, "title": title, "branch": branch, "verdict": verdict, "reasons": list(reasons),
            "live": live, "author": "x", "files": 1}


fest = [fu_("s1", "Dev festival", "dev_festival_11", A.STOP, ["表结构变更 ActvA", "表结构变更 ActvB"]),
        fu_("s2", "X3NEW-黑五特惠/海妖挖孔", "dev_festival", A.HOT, ["配置改值"], live=True)]
sf = A.summarize(fest)
check("同一功能分支(去掉尾部编号)借另一个 MR 的标题:停服条目以 STOP 列出,代表功能也有",
      [(x["text"], x["verdict"]) for x in sf["items"]] == [("黑五特惠/海妖挖孔", A.STOP)]
      and sf["schema_features"] == ["黑五特惠/海妖挖孔"] and sf["untitled"] == [])
lone = A.summarize([fu_("s3", "Dev festival", "dev_festival", A.STOP, ["表结构变更 ActvA"]),
                    fu_("s4", "dev_hero_ai", "dev_hero_ai", A.HOT, ["Hotfix 代码"])])
check("借不到标题 → 不列,但记进 untitled(带分支名与判定),不再无声消失",
      lone["items"] == [] and [(x["branch"], x["verdict"]) for x in lone["untitled"]]
      == [("dev_festival", A.STOP), ("dev_hero_ai", A.HOT)])

hot = A.summarize(A.units(str(REPO), BASE, ROBOT))
check("只有可热更 + 导表伴随 → 结论可热更", hot["verdict"] == A.HOT)
code, out = run_(A.report, hot)
check("可热更结论提示改走 x3-svr-hotfix", "x3-svr-hotfix" in out)

live_units = A.units(str(REPO), BASE, HEAD, live=ROBOT)
check("--live 之前的可热更单元标已上线", unit_of(live_units, HOT_MR)["live"] is True)
check("--live 之后的单元不标", unit_of(live_units, SCHEMA_MR)["live"] is False)
s_live = A.summarize(live_units)
check("已上线单元不进新增内容", not any("英雄配置调值" in x["text"] for x in s_live["items"]))

print("\n== analyze 命令 ==")
reset_state()
A.B.frozen_for = lambda env: {"tag": "master", "build": {"hid": 9, "commit": HEAD}}
code, out = run_(A.cmd_analyze, ns(repo=str(REPO), base=BASE, head=None, live=None, no_fetch=True))
an = d.state_get("gold", "analysis")
check("head 默认取冻结确认的构建 commit,结果落 state", code is None and an and an["head"] == HEAD
      and an["base"] == BASE and an["verdict"] == A.STOP)
check("输出点名需停服原因", "需停服" in out and "ShipSkin" in out)

reset_state({"gold": {"deployed": {"commit": ROBOT, "ts": 1, "full": True}}})
code, out = run_(A.cmd_analyze, ns(repo=str(REPO), base=None, head=HEAD, live=None, no_fetch=True))
check("base 默认取上次全服部署记录的线上版本", code is None and d.state_get("gold", "analysis")["base"] == ROBOT)
reset_state({"gold": {"deployed": {"commit": ROBOT, "ts": 1, "full": False, "mids": [7]}}})
A.cprev_main_base = lambda env: (None, None, "kadmin token 过期")
code, out = run_(A.cmd_analyze, ns(repo=str(REPO), base=None, head=HEAD, live=None, no_fetch=True))
check("单张部署记录不当 base(多数服还是旧版本),c-prev 也取不到 → exit 1 并说明", code == 1 and "单张部署" in out)
A.cprev_main_base = _no_cprev

reset_state()
A.cprev_main_base = lambda env: (None, None, "kadmin token 过期")
code, out = run_(A.cmd_analyze, ns(repo=str(REPO), base=None, head=HEAD, live=None, no_fetch=True))
check("没有部署记录、自动取 MAIN_BASE 也失败 → exit 1,带失败原因并提示手工 c-prev", code == 1 and "MAIN_BASE" in out
      and "kadmin token 过期" in out)
# 2026-11-05 gold 首次 auto:没有全服部署记录,analyze FATAL 要人手工跑 c-prev
A.cprev_main_base = lambda env: (ROBOT, HOT_MR, None)
code, out = run_(A.cmd_analyze, ns(repo=str(REPO), base=None, head=HEAD, live=None, no_fetch=True))
check("没有部署记录 → 自动取 c-prev 的 MAIN_BASE 作 base", code is None and d.state_get("gold", "analysis")["base"] == ROBOT)
check("有服跑着更老的主程序集 → 提示 MAIN_BASE_OLDEST", "MAIN_BASE_OLDEST" in out and HOT_MR in out)
A.cprev_main_base = _no_cprev

code, out = run_(A.cmd_analyze, ns(repo=str(REPO), base="1" * 40, head=HEAD, live=None, no_fetch=True))
check("base 不在本地历史 → exit 1,提示 deepen", code == 1 and "deepen" in out)

print("\n== run 门禁:gold master 发单前必须分析过冻结的那次构建 ==")
reset_state()
check("非 master tag 不受管", A.problems("gold", "dev") is None)
check("beta 不受管", A.problems("beta", "master") is None)
check("没分析 → 拦", A.problems("gold", "master"))
d.state_put("gold", "analysis", {"head": "x" * 40, "base": BASE, "verdict": A.STOP, "ts": 1})
check("分析的 head 不是冻结的构建 → 拦", any("不是" in x for x in A.problems("gold", "master")))
d.state_put("gold", "analysis", {"head": HEAD, "base": BASE, "verdict": A.STOP, "ts": 1})
check("分析的就是冻结的构建 → 放行", A.problems("gold", "master") == [])
reset_state()
code, out = run_(A.enforce, ns(tag="master", apply=True), "run")
check("--apply 时没分析 → exit 4", code == d.GATE_EXIT)
code, out = run_(A.enforce, ns(tag="master", apply=False), "run")
check("dry-run 只告警", code is None and "analyze" in out)
code, out = run_(A.enforce, ns(tag="master", apply=True, force=True, force_reason="紧急修复,用户同意不分析"), "run")
check("--force 越过并留痕", code is None and d.load_state()["_force_log"][-1]["reason"] == "紧急修复,用户同意不分析")

print("\n== 通知 ==")
check("gold 默认通知", N.enabled("gold", "auto") is True)
check("beta 默认不通知", N.enabled("beta", "auto") is False)
check("--notify on / off 覆盖", N.enabled("dev", "on") is True and N.enabled("gold", "off") is False)

PS, MS = "PlayService", "MapService"
batches = [{"stopTime": 1793160000000, "servingTime": 1793160120000,
            "batchServers": [{"serverId": "2300", "serverTypeName": PS}, {"serverId": "2301", "serverTypeName": MS}]},
           {"stopTime": 1793160120000, "servingTime": 1793160240000,
            "batchServers": [{"serverId": "2310", "serverTypeName": PS}, {"serverId": "2311", "serverTypeName": MS}]}]
analysis = {"base": "a" * 40, "head": "b" * 40, "verdict": A.STOP, "stop_reasons": ["表结构变更 ShipSkin", "主工程代码"],
            "schema_tables": ["ShipSkin"], "schema_features": ["船皮肤加开放时间列"],
            "items": [{"cat": "新功能 / 活动", "text": "船皮肤加开放时间列", "verdict": A.STOP}]}
title, versions, content = N.pre_message("gold", 1930, batches, "master", False, analysis,
                                         {"hid": 399390, "commit": "b" * 40}, "full", "操作人甲")
check("标题点明 gold 与停服部署", "Gold" in title and "停服部署" in title)
check("版本块含维护单、服数、批数、停服原因、操作人、构建号",
      all(k in versions for k in ("1930", "2 服", "2 批", "配置表结构 1 张", "操作人甲", "aaaaaaa", "bbbbbbb", "#399390")))
check("含群关键词句(机器人关键词 entrance),放在全文末尾", content.endswith(N.KEYWORD_LINE))
check("不含 markdown", not any(m in title + versions + content for m in ("**", "###", "---")))
check("更新内容带改动清单", "船皮肤加开放时间列" in content)
# 2026-10-29 用户反馈「内容全挤到一起」:段间空行、停服原因单独成段
check("版本块分段:部署概要 / 为什么要停服之间空行,停服原因逐条列", versions.startswith("\n━━ 部署概要 ━━\n")
      and "\n\n━━ 为什么要停服 ━━\n· 新增 / 调整配置表结构 1 张(船皮肤加开放时间列 等)\n· 服务端主程序改动" in versions)

# 2026-11-05 gold 复盘:停服原因写结论,不漏给操作人的待办;更新内容按功能聚类、每类列几条、完整清单给 Sheets 链接
raw = dict(analysis, stop_reasons=["表结构变更 ActvFishingGameCfg、ActvFishingGameDrop", "主工程代码",
                                   "协议变更(确认新旧客户端兼容 / 是否强更)", "镜像构建 / 运行时"],
           schema_tables=["ActvFishingGameCfg", "ActvFishingGameDrop"], schema_features=[])
_, v_, _ = N.pre_message("gold", 1, batches, "master", False, raw, None, None, "x")
check("停服原因不出现「确认…」待办,协议写结论(不强更)", "确认" not in v_ and "协议有调整,本次不强更" in v_)
check("没有代表功能时退回表名前缀,不罗列全部英文表名", "配置表结构 2 张(ActvFishingGame 等)" in v_
      and "ActvFishingGameDrop" not in v_)
check("镜像构建写人话", "服务器镜像构建配置改动" in v_ and "运行时" not in v_)
_, v_, _ = N.pre_message("gold", 1, batches, "master", True, raw, None, None, "x")
check("强更时写明强更", "本次强更" in v_)

items = [{"cat": "海螺通讯", "text": "海螺通讯：第%d 条" % i, "verdict": A.HOT} for i in range(6)]
items += [{"cat": "退款回收", "text": long_, "verdict": A.REVIEW}]
sheet = {"batch_id": "gold-1", "url": "https://docs.google.com/x#gid=1&range=A5:L5"}
_, _, grouped = N.pre_message("gold", 1, batches, "master", False, dict(analysis, items=items), None, None, "x", sheet)
check("更新内容按功能分组、每类列 %d 条并给出其余条数" % N.PER_CATEGORY,
      "【海螺通讯 6 项】\n1. 第0 条\n2. 第1 条\n3. 第2 条\n4. 第3 条\n  …另 2 项" in grouped)
check("分类名已说明的前缀(海螺通讯:)不重复", "海螺通讯：" not in grouped)
check("长条目在标点处断开", "【退款回收 1 项】\n1. 退款残留效果修复第1、2批：婚纱/建筑赐福重算属性…" in grouped)
check("完整清单给 Sheets 登记行链接,不引用本机 analyze 输出", "完整清单:https://docs.google.com/x#gid=1&range=A5:L5" in grouped
      and "analyze" not in grouped)
_, _, g2 = N.pre_message("gold", 1, batches, "master", False, dict(analysis, items=items), None, None, "x",
                         {"batch_id": "gold-1", "url": None})
check("登记没写成时给页签 + 批次号(补写后同一行)", "「X3_服务器部署」页签,批次号 gold-1" in g2)
legacy = dict(analysis, units=[{"sha": "u1", "title": "X3NEW-hero-ai-chat-msg-maxlen-master:X3NEW-hero-ai-chat: 海螺外语回复不再被截断",
                                "verdict": A.HOT, "reasons": ["Hotfix 代码"], "live": False}])
legacy.pop("items")
_, _, g3 = N.pre_message("gold", 1, batches, "master", False, legacy, None, None, "x")
check("升级前落的 analysis(没有 items)从存的单元现算", "【海螺通讯 1 项】\n1. 海螺外语回复不再被截断" in g3)
check("Sheets「更新内容」列是全量清单,条目不截断", REC.content_text(dict(analysis, items=items)).count("\n· ") == 7
      and long_ in REC.content_text(dict(analysis, items=items)))

# review 2026-11-11 #2:每类都不超 4 条时开始通知也要有登记行链接(closed-loop.md「开始 / 完成 / 监控结论放 Sheets 链接」)
_, _, g4 = N.pre_message("gold", 1, batches, "master", False, analysis, None, None, "x", sheet)
check("没有截断时也给完整清单链接", "完整清单:https://docs.google.com/x#gid=1&range=A5:L5" in g4)
# review 2026-11-11 #1:没有功能标题的条目在通知尾部和 Sheets 都留下数量 / 分支名
un = dict(analysis, untitled=[{"sha": "s3", "branch": "dev_festival", "verdict": A.STOP},
                              {"sha": "s4", "branch": "dev_hero_ai", "verdict": A.HOT}])
_, _, g5 = N.pre_message("gold", 1, batches, "master", False, un, None, None, "x", sheet)
check("通知尾部写明另有几项没有功能标题未列入、其中几项需停服",
      "另有 2 项改动没有功能标题,未列入(其中 1 项需停服)" in g5 and g5.endswith(N.KEYWORD_LINE))
ct = REC.content_text(un)
check("Sheets 列出这几项的分支名与判定", "【未列入:没有功能标题 2 项】" in ct and "分支 dev_festival(需停服)" in ct
      and "分支 dev_hero_ai" in ct)
legacy_un = dict(analysis, units=[fu_("s3", "Dev festival", "dev_festival", A.STOP, ["表结构变更 ActvA"])])
check("升级前落的 analysis(没有 untitled)从存的单元现算",
      "另有 1 项改动没有功能标题" in N.pre_message("gold", 1, batches, "master", False, legacy_un, None, None, "x")[2])
check("全都有标题时不出这行", "没有功能标题" not in g4)
# review2 2026-11-11 #3:同一改动分别合进 master / dev 是两个单元,分支名标题也相同 → 只算一项
twice = A.summarize([fu_("m1", "Dev festival", "dev_festival", A.HOT, ["配置改值"]),
                     fu_("m2", "Dev festival", "dev_festival_11", A.STOP, ["表结构变更 ActvA"]),
                     fu_("m3", "fix", "", A.HOT, ["Hotfix 代码"]), fu_("m4", "fix", "", A.HOT, ["Hotfix 代码"])])
check("untitled 按归一后的分支去重,保留最高判定;没有分支的按提交各算一项",
      [(x["sha"], x["verdict"]) for x in twice["untitled"]] == [("m2", A.STOP), ("m3", A.HOT), ("m4", A.HOT)])
check("只差尾部数字时没有停服项:不打「其中 0 项」",
      "未列入(其中" not in N.untitled_line({"untitled": [{"sha": "a", "branch": "b", "verdict": A.HOT}]}))

# review2 #5:dry-run 草稿与实发同形,含内容段标签那一行(SKILL.md 让人照草稿核对)
reset_state({"gold": {"analysis": analysis}})
REAL_FROZEN, N.B.frozen_for = N.B.frozen_for, lambda env: {}
code, out = run_(N.pre, ns(env="gold", apply=False, notify="on", quiet_pre=False, operator="甲"), None,
                 {"batches": batches, "serverVersion": "master", "releaseAfterAllDone": 0}, "full")
N.B.frozen_for = REAL_FROZEN
draft = out.split("部署前通知草稿", 1)[-1]
check("dry-run 草稿在版本块和更新内容之间有「━━ 更新内容 ━━」(与 notify-dlc.js 拼法一致)",
      code is None and "\n\n" + N.CONTENT_LABEL + "\n" in draft and draft.index(N.CONTENT_LABEL) > draft.index("为什么要停服"))

# review 2026-11-11 #4:过程通知只有一句指回开始通知,不再顶着「━━ 更新内容 ━━」
reset_state()
msg = N.message("gold", "已切导量", [("发生了什么", ["x"])])
check("过程通知的内容段标签是备注,不是更新内容", len(msg) == 4 and msg[3] == N.NOTE_LABEL != N.CONTENT_LABEL
      and msg[2].startswith("更新清单见部署开始通知"))
check("完成通知没有登记行链接(只剩指回开始通知)→ 备注标签", N.done_message("gold", [1], [], "c" * 40, [5])[3] == N.NOTE_LABEL)
REAL_SHEET_URL = N.sheet_url
N.sheet_url = lambda env, mid=None: "https://sheet/row"
done_ = N.done_message("gold", [1], [], "c" * 40, [5])
check("完成通知有登记行链接 → 更新内容标签", done_[3] == N.CONTENT_LABEL and done_[2].startswith("完整清单:https://sheet/row"))
N.sheet_url = REAL_SHEET_URL
REAL_MR = REC.make_row
REC.make_row = lambda *a, **k: 1 / 0
reset_state({"gold": {"record_pref": "on"}})
code, out = run_(REC.on_event, "gold", 7, "执行中", "未执行")
check("Sheets 组行出错 → 告警并返回 None(先登记后通知时不能把停服前通知带崩)", code is None and "登记行没生成" in out)
REC.make_row = REAL_MR
check("Sheets 证据列不写本机状态文件", ".x3_deploy_state" not in REC.evidence_text("gold", "成功", [1963, 1964])
      and "iGame 维护单 1963,1964" in REC.evidence_text("gold", "成功", [1963, 1964]))

CALLS = []


def fake_node(argv, errcode=0):
    CALLS.append(argv)
    if "--send" in argv:
        return 0 if errcode == 0 else 1, json.dumps({"errcode": errcode, "errmsg": "ok" if not errcode else "keywords not in content"})
    return 0, "DRY_RUN"


reset_state()
N._node = fake_node
code, out = run_(lambda: N.send("gold", "pre", "t", "v", "c", mid=1930))
check("先预览(落戳记)再 --send", len(CALLS) == 2 and "--send" not in CALLS[0] and "--send" in CALLS[1])
check("通知带内容标签", "--content-label" in CALLS[0] and N.CONTENT_LABEL in CALLS[0])
check("预览与实发除 --send 外完全一致", CALLS[0] == CALLS[1][:-1])
CALLS.clear()
run_(lambda: N.send("gold", "switch", *N.message("gold", "已切导量", [("发生了什么", ["x"])]), mid=1931))
check("message 带出的标签经 --content-label 传给 notify-dlc.js,并记进通知记录(补发沿用)",
      CALLS[0][CALLS[0].index("--content-label") + 1] == N.NOTE_LABEL
      and d.state_get("gold", "notices")[-1]["content_label"] == N.NOTE_LABEL)
check("errcode=0 记已通知", d.state_get("gold", "notices")[-1]["ok"] is True)
# review2 #1:mid 关键字化后,老写法 send(env, k, t, v, c, mid) 会把单号当标签发出去 → 当场报错,不发
CALLS.clear()
n0 = len(d.state_get("gold", "notices"))
try:
    N.send("gold", "pre", "t", "v", "c", 1930)
    bad = None
except TypeError as e:
    bad = str(e)
check("第 6 个位置参数给了单号 → TypeError 点明要写 mid=,没调 notify-dlc.js、不记通知",
      bad and "mid=" in bad and CALLS == [] and len(d.state_get("gold", "notices")) == n0)
CALLS.clear()
N._node = lambda argv: fake_node(argv, errcode=310000)
code, out = run_(lambda: N.send("gold", "post", "t", "v", "c", mid=1930))
check("发送失败不抛异常、记待补、打印补发命令",
      code is None and d.state_get("gold", "notices")[-1]["ok"] is False and "notice --env gold --resend" in out)
N._node = fake_node
CALLS.clear()
code, out = run_(N.cmd_notice, ns(resend=True, apply=False))
check("resend 不加 --apply 只预览,不发", not any("--send" in c for c in CALLS))
code, out = run_(N.cmd_notice, ns(resend=True, apply=True))
check("resend --apply 补发最近一条失败的", any("--send" in c for c in CALLS) and d.state_get("gold", "notices")[-1]["ok"])

print("\n== 部署后监控:判读 ==")
check("签名归一化玩家标识与数字",
      O.signature("ID[123]-Name[abc]-UID[99] fail 42") == O.signature("ID[7]-Name[x y]-UID[1] fail 9"))


def cl(**sigs):
    """{sig: (cnt, err, nsvc)} → collect 的返回形状。"""
    return {k: {"cnt": c, "err": e, "svcs": {str(i) for i in range(n)}, "sample": k} for k, (c, e, n) in sigs.items()}


p = O.diagnose(cl(), cl(new=(6, True, 1)), 1800, 600)
check("基线没有的 error 新增 ≥5 条 → 问题", p and p[0]["kind"] == "new")
check("新增 error 只 2 条但 ≥2 个 service → 问题", O.diagnose(cl(), cl(new=(2, True, 2)), 1800, 600))
check("新增 error 只 1 条 1 个 service → 不报", not O.diagnose(cl(), cl(new=(1, True, 1)), 1800, 600))
check("只新增 warn → 不报", not O.diagnose(cl(), cl(w=(50, False, 9)), 1800, 600))
check("基线已有 error 未激增 → 不报", not O.diagnose(cl(e=(30, True, 3)), cl(e=(11, True, 3)), 1800, 600))
p = O.diagnose(cl(e=(3, True, 1)), cl(e=(30, True, 3)), 1800, 600)
check("基线已有 error 激增 ≥3 倍 → 问题", p and p[0]["kind"] == "surge")
check("停服前 1h 登录 60、放服后 15 分钟 0 登录 → 无人登录",
      O.silent_servers({"2300": 60, "2310": 2}, {"2310": 0}, 15) == ["2300"])
check("低活服预期不足 5 次不判", O.silent_servers({"2310": 8}, {}, 15) == [])

print("\n== 部署后监控:检查点流程 ==")
recs = [{"id": "2300", "typeName": "PlayService"}, {"id": "2301", "typeName": "MapService"}]
O.collect = lambda env, recs, s, e: (cl(), 0, False) if s < 1000 else (cl(boom=(9, True, 1)), 9, False)
REAL_LOGIN_COUNTS = O.login_counts  # 2010 回归用例要跑真实现(只换掉底下的 curl)
O.login_counts = lambda env, recs, end, window: {"2300": 60}
reset_state()
EARLY = []
res = O.watch("gold", recs, stop_ts=900, serve_ts=1000, checkpoints=[5, 15, 30], sleep=lambda s: None, now=lambda: 10 ** 10,
              on_first_check=EARLY.append)
# 2026-11-05 gold:第 5 分钟报 CHECK 就退出,15 / 30 分钟没跑
check("观察窗新增 error → CHECK,并继续跑完剩下的检查点", res["result"] == "CHECK" and res["checkpoint"] == 5
      and res["hits"] == [5, 15, 30])
check("首次命中即回调一次(收尾先发钉钉),标为未结束", len(EARLY) == 1 and EARLY[0]["partial"] and EARLY[0]["hits"] == [5])
t_, body_, *_ = N.observe_message("gold", [1963], EARLY[0])
check("先报的通知写明继续观察到第几分钟", "第 5 分钟检查发现(继续观察到第 30 分钟" in body_)
check("最终通知列出各命中检查点", "第 5/15/30 分钟检查发现" in N.observe_message("gold", [1963], res)[1])
# review 2026-11-05:去掉 break 后,第 5 分钟 CHECK、第 15 分钟 Loki 502 → 结论被覆盖成 UNKNOWN
CALLS_ = []


def flaky(env, recs, s, e):
    CALLS_.append(e)
    if s < 1000:
        return cl(), 0, False
    if len(CALLS_) > 2:
        raise RuntimeError("loki 502")
    return cl(boom=(9, True, 1)), 9, False


O.collect = flaky
res = O.watch("gold", recs, 900, 1000, [5, 15, 30], sleep=lambda s: None, now=lambda: 10 ** 10)
check("已判 CHECK 后查询失败 → 结论仍是 CHECK,记下第几分钟起查不了",
      res["result"] == "CHECK" and res["hits"] == [5] and res["failed_at"] == 15 and "502" in res["error"])
check("结论通知注明后续检查点没跑完", "第 15 分钟起监控查询失败" in N.observe_message("gold", [1963], res)[1])
CALLS_.clear()
O.collect = lambda env, recs, s, e: (_ for _ in ()).throw(RuntimeError("loki 502")) if s >= 1000 else (cl(), 0, False)
check("一个检查点都没判出来就查不了 → UNKNOWN", O.watch("gold", recs, 900, 1000, [5, 15], sleep=lambda s: None,
                                                 now=lambda: 10 ** 10)["result"] == "UNKNOWN")
check("结论落 state", d.state_get("gold", "observe")["result"] == "UNKNOWN")
O.collect = lambda env, recs, s, e: (cl(), 0, False)
res = O.watch("gold", recs, 900, 1000, [5, 15], sleep=lambda s: None, now=lambda: 10 ** 10)
check("全程无异常、放服后有登录 → PASS", res["result"] == "PASS")
O.login_counts = lambda env, recs, end, window: {"2300": 60} if end == 900 else {}
res = O.watch("gold", recs, 900, 1000, [5, 15], sleep=lambda s: None, now=lambda: 10 ** 10)
check("放服后 15 分钟没人登录 → CHECK", res["result"] == "CHECK" and "2300" in json.dumps(res["problems"]))
# 2026-10-29 用当天部署补跑:2030 随全量单 15:31 就放服了,却按最后一张单 17:23 放服算窗口,
# 低活服(每小时 4~21 次)在 30 分钟低谷里 0 登录被误报。登录要从各 service 自己所在批次的放服时刻算
WINDOWS = []


def fake_logins(env, recs_, end, window):
    WINDOWS.append(int(window))
    if end == 900:
        return {"2030": 15}
    return {"2030": 20} if window > 3600 else {}


O.login_counts = fake_logins
own = [{"id": "2030", "typeName": "PlayService", "serve_ts": 1000 - 5400}]
res = O.watch("gold", own, 900, 1000, [30], sleep=lambda s: None, now=lambda: 10 ** 10)
check("登录窗口从该 service 自己的放服时刻算:早放服的低活服不误报", res["result"] == "PASS" and max(WINDOWS) > 5400)
check("没有各自放服时刻时仍按整体放服时刻算(原口径)",
      O.watch("gold", [{"id": "2030", "typeName": "PlayService"}], 900, 1000, [30],
              sleep=lambda s: None, now=lambda: 10 ** 10)["result"] == "CHECK")
o2 = {"batches": [{"servingTime": 2000_000, "batchServers": [{"serverId": "2030", "serverTypeName": "PlayService"}]},
                  {"servingTime": 3000_000, "batchServers": [{"serverId": "2040", "serverTypeName": "PlayService"}]}]}
WIN = []
REAL_COLLECT = O.collect
O.collect = lambda env, recs_, s, e: (WIN.append((s, e)), ({}, 0, False))[1]
O.watch("gold", own + [{"id": "2041", "typeName": "MapService", "serve_ts": 1000 - 600}], 900, 1000, [30],
        sleep=lambda s: None, now=lambda: 10 ** 10)
check("报错观察窗从最早放服的 service 算起(全量单早于最后一张单放服,其间的报错也要看)",
      WIN and WIN[-1] == (1000 - 5400, 1000 + 1800))
O.collect = REAL_COLLECT
check("从维护单还原 service 时带上各自批次的放服时刻",
      [(r["id"], r["serve_ts"]) for r in O.recs_with_serve(o2)] == [("2030", 2000), ("2040", 3000)])

# 2026-11-12 gold 全量六步(1977~1982):第 15 分钟报「放服后无人登录:服 2010」,prod Loki 核实是误报。
# 2010 停服 14:28:23、自己那批 14:30:02 放服;整轮最早停服(KVK 那几张单)是 13:55,检查点从整轮收尾 15:33
# 算起第 15 分钟 = 15:48,所以 2010 的窗口是 14:30:02→15:48(约 78 分钟)。
#   ① 基线锚在整轮最早停服往前 1 小时,正好圈进 2010 在 13:07~13:43 的 6 次登录 → 期望 7.8 次却 0 登录
#   ② 6 次只来自 3 个玩家(1813026 在 11 分钟内重连 3 次),按次数算把到达率算高
#   ③ 2010 是低活服(#102[RU]),前 7 天有 12 次 ≥85 分钟零登录空档
R0 = 1794000000  # 13:55:00
BI = [(-6420, "2010", "1809953"), (-6300, "2010", "1813026"), (-5760, "2010", "1813026"),
      (-4860, "2010", "1812727"), (-2880, "2010", "1813026"), (-2820, "2010", "1809953"),
      (-2580, "2010", "1813026"), (-2280, "2010", "1804229"), (-2220, "2010", "1813026"),
      (-720, "2010", "1809953"),
      (7080, "2010", "1813026"), (7140, "2010", "1810545")]  # 15:53 / 15:54,在第 15 分钟检查点之后
BI += [(-3300 + 300 * i, "1320", f"18100{i:02d}") for i in range(6)]  # 13:00~13:25,都在 13:28 之前


class FakeLoki:
    """按查询语义回:带 count by (sid, role) 的给去重玩家数,否则给登录次数(旧口径)。"""

    def __init__(self):
        self.calls = []
        self.limit = False  # True 时下一次去重查询触 Loki 500 系列上限
        self.broken_role = False  # True 时去重查询恒空(模拟 role 段位和线上行对不上)

    def __call__(self, cmd, **kw):
        q = next(x for x in cmd if x.startswith("query="))
        assert '| pattern "' in q and q.count('"') % 2 == 0, q  # 查询串自身要合法:引号成对
        if self.limit and "sum by (sid, role)" in q:
            self.limit = False
            err = {"status": "error", "error": "maximum number of series (500) reached for a single query"}
            return subprocess.CompletedProcess(cmd, 0, json.dumps(err).encode(), b"")
        end = int(next(x for x in cmd if x.startswith("time="))[5:-9])
        win = int(re.search(r"\[(\d+)s\]", q).group(1))
        self.calls.append((end, win))
        res = {}
        for sid in ([] if self.broken_role and "sum by (sid, role)" in q else {s for _, s, _ in BI}):
            hits = [r for dt, s, r in BI if s == sid and end - win < R0 + dt <= end]
            if hits:
                res[sid] = len(set(hits)) if "sum by (sid, role)" in q else len(hits)
        body = {"status": "success", "data": {"result": [
            {"metric": {"sid": k}, "value": [0, str(v)]} for k, v in res.items()]}}
        return subprocess.CompletedProcess(cmd, 0, json.dumps(body).encode(), b"")


REAL_RUN = subprocess.run
FAKE = FakeLoki()
O.subprocess.run = FAKE
O.login_counts = REAL_LOGIN_COUNTS
# prod 原文两行(截到前 6 段,字段形状与全行一致):role 在第 5 段,与任务卡 15:53 1813026 /
# 15:54 1810545 对得上。段位错了会把不同玩家并成一个 → 去重数偏小,钉住它。
BI_SAMPLE = ["1090|2026-11-12 07:53:58.305000|2010|7707190127388786691|1813026|2b96",
             "1090|2026-11-12 07:54:39.593000|2010|7707190303482445826|1810545|1167"]
check("BI user_login 第 5 段是 role id(prod 原文钉住)",
      [x.split("|")[4] for x in BI_SAMPLE] == ["1813026", "1810545"]
      and O.LOGIN_PAT.split("|").index("<role>") == 4)
check("基线登录按去重玩家数算:12:43~13:43 有 6 次登录,只有 3 个玩家",
      O.login_counts("gold", [{"id": "2010", "typeName": "PlayService"}], R0 - 720, 3600) == {"2010": 3})
FAKE.calls.clear()
res = O.watch("gold", [{"id": "2010", "typeName": "PlayService", "stop_ts": R0 + 2003, "serve_ts": R0 + 2102},
                       {"id": "1320", "typeName": "PlayService", "stop_ts": R0 + 2003, "serve_ts": R0 + 2102}],
              stop_ts=R0, serve_ts=R0 + 5880, checkpoints=[15], sleep=lambda s: None, now=lambda: 10 ** 10)
check("2026-11-12 gold:2010 放服后 78 分钟 0 真人登录是低活服正常空档,不判「无人登录」",
      res["result"] == "PASS" and not res["problems"])
FAKE.limit = True
check("role 展开触 Loki 500 系列上限时退回数登录次数(不把检查判成查询失败)",
      O.login_counts("gold", [{"id": "2010", "typeName": "PlayService"}], R0 - 720, 3600) == {"2010": 6})
FAKE.broken_role = True
check("去重查询恒空但按次数有数据 → 判 role 段位失配,退回数次数(不静默关掉登录检查)",
      O.login_counts("gold", [{"id": "2010", "typeName": "PlayService"}], R0 - 720, 3600) == {"2010": 6})
FAKE.broken_role = False
check("登录基线按各服自己批次的停服时刻(14:28:23)算,不用整轮最早停服(13:55)",
      (R0 + 2003, 3600) in FAKE.calls and (R0, 3600) not in FAKE.calls)
check("从维护单还原 service 时带上各自批次的停服时刻(缺 stopTime 时退到单的 firstBatchStopTime)",
      [(r["id"], r.get("stop_ts")) for r in O.recs_with_serve({"firstBatchStopTime": 14_282_300_000, "batches": [
          {"stopTime": 14_282_300_000, "servingTime": 14_300_200_000,
           "batchServers": [{"serverId": "2010", "serverTypeName": "PlayService"}]},
          {"servingTime": 14_400_000_000,
           "batchServers": [{"serverId": "1320", "serverTypeName": "PlayService"}]}]})]
      == [("2010", 14_282_300.0), ("1320", 14_282_300.0)])
O.subprocess.run = REAL_RUN


def boom(*a):
    raise RuntimeError("loki down")


O.collect = boom
res = O.watch("gold", recs, 900, 1000, [5], sleep=lambda s: None, now=lambda: 10 ** 10)
check("Loki 查不了 → UNKNOWN,不报 PASS", res["result"] == "UNKNOWN")

print("\n== 收尾:记线上版本 → 观察 → 结果通知 ==")
reset_state()
ORDER = []
O.B.frozen_for = lambda env: (ORDER.append("frozen"), {"build": {"hid": 9, "commit": HEAD}})[1]
O.B.auto_release = lambda env: ORDER.append("release")
O.watch = lambda env, recs, stop_ts, serve_ts, checkpoints, **k: (ORDER.append("watch"), {"result": "PASS", "problems": []})[1]
SENT = []
O.N.send = lambda env, kind, title, versions, content, label=None, mid=None: (SENT.append((kind, title)), True)[1]
d.state_put("gold", "notice_pref", "auto")
ROWS.clear()
code, out = run_(O.finish, d, "gold", 1930, recs, 900,
                 argparse.Namespace(observe="5,15,30", after_verified=lambda: ORDER.append("hook")))
check("先取确认 commit 再恢复构建,auto 的恢复导量钩子在观察之前",
      ORDER[:4] == ["frozen", "release", "hook", "watch"])
check("线上版本记为冻结确认的 commit", d.state_get("gold", "deployed")["commit"] == HEAD)
check("先发完成通知、观察结束再发监控结论", [k for k, _ in SENT] == ["done", "observe"])
check("Sheets 写「成功」,验证结论含验活与监控", ROWS and ROWS[-1]["status"] == "成功"
      and "起服验活" in ROWS[-1]["verification"] and "监控" in ROWS[-1]["verification"] and "通过" in ROWS[-1]["verification"])
SENT.clear()
code, out = run_(O.finish, d, "gold", 1930, recs, 900, argparse.Namespace(observe="0"))
check("--observe 0 只发完成通知,不观察", [k for k, _ in SENT] == ["done"])
check("--observe 0 时 Sheets 写明监控未开启", "监控未开启" in ROWS[-1]["verification"])

print("\n== observe --mid:run 异常退出 / 旧轮次没写部署记录也能补跑 ==")
import rounds as R2  # noqa: E402

reset_state()
REAL_OD = R2._order_detail
ORDERS = {"1955": {"firstBatchStopTime": 1000_000, "batches": [{"servingTime": 1200_000, "batchServers": [
              {"serverId": "2660", "serverTypeName": "PlayService"}]}]},
          "1956": {"firstBatchStopTime": 1300_000, "batches": [{"servingTime": 5000_000, "batchServers": [
              {"serverId": "1170", "serverTypeName": "PlayService"}, {"serverId": "1171", "serverTypeName": "MapService"}]}]}}
R2._order_detail = lambda env, mid, ttl=30: ORDERS[str(mid)]
SEEN = {}
O.watch = lambda env, recs, stop_ts, serve_ts, checkpoints, **k: (SEEN.update(n=len(recs), stop=stop_ts, serve=serve_ts),
                                                                   {"result": "PASS", "problems": []})[1]
code, out = run_(O.cmd_observe, argparse.Namespace(env="gold", mid="1955,1956", observe="5", apply=False, serve_ts=None))
check("--mid 不依赖部署记录:范围并上各单,停服取最早、放服取最晚", code == 0 and SEEN == {"n": 3, "stop": 1000, "serve": 5000})
code, out = run_(O.cmd_observe, argparse.Namespace(env="gold", mid="1956", observe="5", apply=False, serve_ts=4200))
check("--serve-ts 显式给定时以它为准", SEEN["serve"] == 4200)
code, out = run_(O.cmd_observe, argparse.Namespace(env="gold", mid=None, observe="5", apply=False, serve_ts=None))
check("没部署记录也没给 --mid → exit 1,提示用 --mid", code == 1 and "--mid" in out)
code, out = run_(O.cmd_observe, argparse.Namespace(env="gold", mid="1956", observe="0", apply=False, serve_ts=None))
check("observe --observe 0 → exit 1(补跑至少一个检查点;0 只对 run 表示不监控)", code == 1 and "至少要一个检查点" in out)
R2._order_detail = REAL_OD

print("\n== 审查修复:改名进 Hotfix 目录 / 收尾登记用恢复前的构建 ==")
# M2:主工程文件改名进 Hotfix 目录,只看新路径会误判可热更
git("mv", "server/GameServer/A.cs", "server/GameServer.Hotfix/A.cs")
git("commit", "-q", "-m", "X3NEW-600 主工程类挪进 Hotfix")
MOVED = git("rev-parse", "HEAD")
u = A.units(str(REPO), HEAD, MOVED)
check("主工程文件改名进 Hotfix 目录 → 需停服(旧路径也算改动)", u and u[0]["verdict"] == A.STOP and "主工程代码" in u[0]["reasons"])

# 分支同步合并(qa → dev 等)本身说明不了改了什么:判定照算,「更新内容」列它带进来的 MR
print("\n== 分支同步合并:判定照算,列它带进来的 MR ==")
check("识别同步合并的各种写法", all(A.SYNC_RE.search(s) for s in (
    "Merge branch 'qa' into dev", "Merge remote-tracking branch 'origin/dev' into dev", "X3NEW-20: merge qa into dev",
    "Merge branch 'dev' of git.tap4fun.com:x3/x3-project into dev", "Merge branch 'master' into qa"))
      and not A.SYNC_RE.search("Merge branch 'X3NEW-100-hot-master' into 'master'"))
git("checkout", "-q", "-b", "qa")
git("checkout", "-q", "-b", "X3NEW-700-fix-qa")
commit("X3NEW-700 远航赛修复", **{"server__GameServer.Hotfix__H.cs": "h7"})
git("checkout", "-q", "qa")
git("merge", "-q", "--no-ff", "X3NEW-700-fix-qa", "-m", "Merge branch 'X3NEW-700-fix-qa' into 'qa'")
git("checkout", "-q", "master")
git("merge", "-q", "--no-ff", "qa", "-m", "Merge branch 'qa' into dev")
SYNCED = git("rev-parse", "HEAD")
su = A.units(str(REPO), MOVED, SYNCED)
ss = A.summarize(su)
check("同步合并本身仍参与判定(可热更)", su[0]["sync"] and su[0]["verdict"] == A.HOT and ss["verdict"] == A.HOT)
check("「更新内容」列带进来的 MR,不列合并本身", [x["text"] for x in ss["items"]] == ["远航赛修复"]
      and [u["branch"] for u in A.display_units(su)] == ["X3NEW-700-fix-qa"])
check("计数按展开后的单元", ss["counts"] == {A.HOT: 1})

# review 2026-10-29:嵌套展开先吃预算,外层更老的提交被静默丢掉(真实 gold 范围丢了一条需停服回退 MR)
git("checkout", "-q", "-b", "qa2")
for n, path in (("901", "server__GameServer.Hotfix__H9.cs"), ("902", "server__GameServer__A9.cs")):
    git("checkout", "-q", "-b", "X3NEW-%s-qa" % n)
    commit("X3NEW-%s 外层改动" % n, **{path: n})
    git("checkout", "-q", "qa2")
    git("merge", "-q", "--no-ff", "X3NEW-%s-qa" % n, "-m", "Merge branch 'X3NEW-%s-qa' into 'qa'" % n)
git("checkout", "-q", "-b", "mline", SYNCED)
for n in ("801", "802", "803"):
    git("checkout", "-q", "-b", "X3NEW-%s-master" % n)
    commit("X3NEW-%s 嵌套改动" % n, **{"client__Assets__Res__Config__ProtoGen__N%s.bytes" % n: n})
    git("checkout", "-q", "mline")
    git("merge", "-q", "--no-ff", "X3NEW-%s-master" % n, "-m", "Merge branch 'X3NEW-%s-master' into 'master'" % n)
git("checkout", "-q", "qa2")
git("merge", "-q", "--no-ff", "mline", "-m", "Merge branch 'master' into qa")  # 嵌套同步合并,比外层两条新
git("checkout", "-q", "master")
git("merge", "-q", "--no-ff", "qa2", "-m", "Merge branch 'qa' into dev")
NESTED = git("rev-parse", "HEAD")
REAL_CAP = A.SYNC_CHILD_CAP
A.SYNC_CHILD_CAP = 3
nu = A.units(str(REPO), SYNCED, NESTED)
ns_ = A.summarize(nu)
branches = [x["branch"] for x in A.display_units(nu)]
check("预算不够时先保外层:外层的需停服 MR 仍在清单里", "X3NEW-902-qa" in branches
      and any(x["text"] == "外层改动" and x["verdict"] == A.STOP for x in ns_["items"]))
check("没展开完要显式标出(不能静默丢)", nu[0]["dropped"] == 2 and ns_["expand_dropped"] == 2)
code, out = run_(A.report, ns_)
check("analyze 输出点明哪个同步合并没展开完", "未全部展开" in out and "2 条" in out)
A.SYNC_CHILD_CAP = REAL_CAP
nu = A.units(str(REPO), SYNCED, NESTED)
check("预算够时嵌套也全部展开(外层 2 + 嵌套 3)", len(A.display_units(nu)) == 5 and nu[0]["dropped"] == 0)
mk = lambda sha, **k: dict({"sha": sha, "verdict": A.HOT, "live": False, "author": "a", "title": sha, "reasons": [],
                              "sync": False}, **k)
du = A.display_units([mk("s1", sync=True, children=[mk("c1"), mk("c2")]), mk("s2", sync=True, children=[mk("c2")]),
                      mk("s3", sync=True, children=[])])
check("两条同步路径带入同一提交只列一次;展不出提交的同步合并列它本身", [x["sha"] for x in du] == ["c1", "c2", "s3"])
check("report 不再按展开后的条数误报「单元数到上限」", "单元数到上限" not in run_(A.report, A.summarize(nu))[1])

# round2:嵌套链与外层链重叠(嵌套分支切自已含 MR A 的 qa),重复的 A 不占预算、不计入没展开数
git("checkout", "-q", "-b", "qa3", NESTED)
for n, path in (("911", "server__GameServer.Hotfix__HA.cs"),):
    git("checkout", "-q", "-b", "X3NEW-%s-qa" % n)
    commit("X3NEW-%s 外层 A" % n, **{path: n})
    git("checkout", "-q", "qa3")
    git("merge", "-q", "--no-ff", "X3NEW-%s-qa" % n, "-m", "Merge branch 'X3NEW-%s-qa' into 'qa'" % n)
git("checkout", "-q", "-b", "mline3")
git("checkout", "-q", "-b", "X3NEW-912-master")
commit("X3NEW-912 嵌套 B", **{"server__GameServer.Hotfix__HB.cs": "b"})
git("checkout", "-q", "mline3")
git("merge", "-q", "--no-ff", "X3NEW-912-master", "-m", "Merge branch 'X3NEW-912-master' into 'master'")
git("checkout", "-q", "qa3")
git("merge", "-q", "--no-ff", "mline3", "-m", "Merge branch 'master' into qa")
git("checkout", "-q", "master")
git("merge", "-q", "--no-ff", "qa3", "-m", "Merge branch 'qa' into dev")
OVERLAP = git("rev-parse", "HEAD")
A.SYNC_CHILD_CAP = 2
ou = A.units(str(REPO), NESTED, OVERLAP)
A.SYNC_CHILD_CAP = REAL_CAP
check("嵌套链与外层链重叠:重复提交不占预算,上限 2 正好放下 A、B,不报没展开",
      len(ou[0]["children"]) == 2 and ou[0]["dropped"] == 0
      and {x["branch"] for x in ou[0]["children"]} == {"X3NEW-911-qa", "X3NEW-912-master"})

# M8:恢复构建会清掉冻结记录;收尾写「成功」要用恢复前取到的构建,否则第 7 列和开头那行对不上被拒
reset_state()
GONE = []
REAL_FZ, REAL_REL = O.B.frozen_for, O.B.auto_release
O.B.frozen_for = lambda env: {} if GONE else {"build": {"hid": 9, "commit": HEAD}}
O.B.auto_release = lambda env: GONE.append(1)
ROWS.clear()
code, out = run_(O.finish, d, "gold", 1931, recs, 900, argparse.Namespace(observe="0"))
check("收尾登记的目标版本是恢复构建前确认的 commit(不是 UNKNOWN)", ROWS and ROWS[-1]["head"] == HEAD)
O.B.frozen_for, O.B.auto_release = REAL_FZ, REAL_REL

print("\n== 升级前开的轮次:沿用原行为,不在一轮中途改变 ==")
import rounds as R  # noqa: E402

LEGACY = {"id": "old", "status": R.ROUND_ACTIVE, "tag": "master", "phases": {"full": {"maintain_id": 1956}}}
reset_state({"gold": {"rounds": [LEGACY]}})
check("旧轮次(无 closed_loop 标记)不受改动分析门禁管", A.problems("gold", "master") is None)
CALLS.clear()
N._node = fake_node
code, out = run_(N.pre, ns(apply=True, notify="auto"), 1957, {"batches": batches, "serverVersion": "master"}, "flow")
check("旧轮次不发部署前通知", "升级前" in out and not CALLS and not d.state_get("gold", "notice_pref"))
ORDER.clear()
SENT.clear()
code, out = run_(O.finish, d, "gold", 1956, recs, 900, argparse.Namespace(observe="5"))
check("旧轮次收尾只恢复构建:不观察、不通知、不记线上版本",
      ORDER == ["release"] and not SENT and not d.state_get("gold", "deployed"))
reset_state()
code, out = run_(R.cmd_round, argparse.Namespace(env="gold", action="start", tag="master", note=""))
check("新开的轮次带 closed_loop 标记", R._active("gold").get("closed_loop") is True)

TMP.unlink(missing_ok=True)
shutil.rmtree(REPO, onexc=lambda fn, path, exc: (os.chmod(path, stat.S_IWRITE), fn(path)))  # .git/objects 只读
print("\n" + ("ALL PASS" if allok else "HAS FAIL"))
sys.exit(0 if allok else 1)
