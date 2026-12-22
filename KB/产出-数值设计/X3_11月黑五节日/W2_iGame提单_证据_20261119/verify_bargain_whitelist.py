"""Read-only validation of approved W2 bargain packs against fresh remote refs."""
import csv
import datetime as dt
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "团购白名单核查_20261119"
OUT.mkdir(exist_ok=True)
REPO = r"C:\x3-project"
PACKS = [2081007,3791101,3791102,3791103,3791104,3791105,3791111,
         3791121,3791122,3791123,3791124,3791125,3791201,3791202]

def git(*args):
    return subprocess.check_output(["git","-C",REPO,*args]).decode("utf-8-sig").strip()

def table(ref,name):
    raw = subprocess.check_output(["git","-C",REPO,"show",f"{ref}:gdconfig/tsv/{name}.tsv"])
    (OUT / f"{ref.replace('/','_')}_{name}.tsv").write_bytes(raw)
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig")),delimiter="\t"))
    return [dict(zip(rows[5],r)) for r in rows[6:] if r and r[0].isdigit()]

refs = ["dev_festival","dev","audit-2026-11-18","master"]
result = {"checked_utc":dt.datetime.now(dt.UTC).isoformat(),"packs":PACKS,"branches":{}}
for branch in refs:
    ref = "origin/" + branch
    sha = git("rev-parse",ref)
    assert git("ls-remote","origin","refs/heads/"+branch).split()[0] == sha
    packs = {r["ID"]:r for r in table(ref,"Pack__Pack")}
    prices = {r["Id"]:r for r in table(ref,"Pack__PackPrice")}
    scores = table(ref,"ActvServerRechargeBargain__ActvServerRechargeBargainScore")
    hosts = table(ref,"ActvServerRechargeBargain__ActvServerRechargeBargain")
    host = next(r for r in hosts if r["ActvOnlineId"] == "150501")
    checks = []
    for pack in PACKS:
        p = packs[str(pack)]
        price = prices[p["Price"]]
        cents = int(price["Dollar"])
        expected = ((cents+99)//100)*250
        found = [r for r in scores if r["PackId"] == str(pack) and r["GroupId"] == host["ScoreGroupId"]]
        passed = len(found)==1 and int(found[0]["ScorePerUnit"])==expected and all(found[0][k]=="1" for k in ("AllowCash","AllowWebGift","AllowGoldBrick"))
        checks.append({"pack":pack,"price_id":p["Price"],"usd_cents":cents,"expected_score":expected,"rows":found,"passed":passed})
    result["branches"][branch] = {"sha":sha,"host":host,"passed":all(c["passed"] for c in checks),"checks":checks}

commit = git("rev-parse","7a349a69525")
req = urllib.request.Request(f"https://git.tap4fun.com/api/v4/projects/2859/repository/commits/{commit}/merge_requests",headers={"PRIVATE-TOKEN":os.environ["GITLAB_TAP4FUN_TOKEN"]})
with urllib.request.urlopen(req,timeout=60) as response:
    mrs=json.load(response)
result["original_patch_commit"]=commit
result["original_merge_requests"]=[{k:r[k] for k in ("iid","title","state","source_branch","target_branch","web_url","merged_at")} for r in mrs]
result["passed"]=all(b["passed"] for b in result["branches"].values())
(OUT/"validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"passed":result["passed"],"branches":{b:{"sha":v["sha"],"passed":v["passed"]} for b,v in result["branches"].items()},"mrs":result["original_merge_requests"]},ensure_ascii=False,indent=2))
assert result["passed"],"Missing or invalid whitelist rows; inspect validation.json"
lines = ["# W2团购白名单14包 · 只读核查结论（2026-11-19）", "",
         "leader需要确认14包是否已补齐，以及11-23团购开前还剩什么发布前提。", "",
         "**已补齐，无新增配置差异。** df/dev/audit/master逐包核对均14/14通过。11-18的!5801已补17包，包含本次14包及950401～403；!5808已将其带入dev。本轮不重复加行或新建零差异MR。", "",
         f"核查时点：{result['checked_utc']}；源提交：{commit}。", "",
         "链路：AO150501 → ContentID=1 → ScoreGroupId=1 → Score表PackId → Pack.Price → PackPrice.Dollar（美分） → ceil(USD)×250。每包在该积分组唯一命中；AllowCash/AllowWebGift/AllowGoldBrick均为1。", "",
         "|礼包|美元|应得分|Score行ID|", "|---|---|---|---|"]
for c in result["branches"]["audit-2026-11-18"]["checks"]:
    lines.append(f"|{c['pack']}|{c['usd_cents']/100:.2f}|{c['expected_score']}|{c['rows'][0]['ID']}|")
lines += ["", "|分支|远端SHA|结果|", "|---|---|---|"]
for b,v in result["branches"].items():
    lines.append(f"|{b}|{v['sha']}|14/14通过|")
lines += ["", "已有MR（API回读均merged）："]
for mr in result["original_merge_requests"]:
    lines.append(f"- [!{mr['iid']}]({mr['web_url']}) → {mr['target_branch']}，合入时间{mr['merged_at']}。")
lines += ["", "本轮无配置修改、无新增commit/MR，未重跑ExportTable。11-18原落地文档末节记载导表exit0，该历史记录不冒充本轮验证。", "",
          "**剩余前提：11-23 00:00 UTC（北京08:00）团购开启前，发布负责人确认正式服已部署/热更包含这些行的audit配置及配套服务端/DLC。本轮未执行发布。** 双倍券专区3740001～019是否计团购分仍待用户定，不属于本14包。", "",
          "旧《黑五券与团购_排期核查与提单准备_20261118.md》A-3的缺14包表格早于文末!5801落地记录。接手时以本轮远端内容为准，勿重复补行。", "",
          "下一件：圣诞v1.0生成器更新，异族顶P2/P4（P3保留），W4转盘默认01-01起7天、日期待定。"]
(OUT/"核查结论.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
