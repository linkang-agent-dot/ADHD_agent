"""Production submission gate: current server coverage plus real audit ledger regression."""
import csv
import datetime as dt
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.parse
import urllib.request
from collect_readonly import get as igame_get

sys.stdout.reconfigure(encoding="utf-8")
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"提交前合服核查_20261119"
OUT.mkdir(exist_ok=True)
SNAP=json.loads((ROOT/"source_snapshot.json").read_text(encoding="utf-8"))
SERVERS=set(SNAP["servers"])
TOKEN=os.environ["GITLAB_TAP4FUN_TOKEN"]
API="https://git.tap4fun.com/api/v4/projects/2859/"

def gitlab(path,raw=False):
    req=urllib.request.Request(API+path,headers={"PRIVATE-TOKEN":TOKEN},method="GET")
    with urllib.request.urlopen(req,timeout=50) as response:
        value=response.read().decode("utf-8-sig")
    return value if raw else json.loads(value)

def raw(path,sha):
    return gitlab("repository/files/"+urllib.parse.quote(path,safe="")+"/raw?ref="+sha,True)

dropdown=igame_get("/ark/game_info/brief_maps")
(OUT/"igame_servers_latest.json").write_text(json.dumps(dropdown,ensure_ascii=False,indent=2),encoding="utf-8")
live={str(r["id"]) for r in dropdown["data"]}
refs={branch:gitlab("repository/branches/"+urllib.parse.quote(branch,safe=""))["commit"]["id"]
      for branch in ("master","audit-2026-11-18")}
maps={}
for branch,sha in refs.items():
    text=raw("gdconfig/tsv/Server__Server.tsv",sha)
    (OUT/(branch+"_Server.tsv")).write_text(text,encoding="utf-8",newline="")
    rows=list(csv.reader(io.StringIO(text),delimiter="\t"))
    maps[branch]={r[0]:dict(zip(rows[5],r)) for r in rows[6:] if r and r[0].isdigit()}

def target(table,server):
    visited=set()
    while table[server]["MergeTo"].strip():
        assert server not in visited,"Merge cycle"
        visited.add(server)
        server=table[server]["MergeTo"].strip()
    return server

checks=[]
for branch,table in maps.items():
    missing=sorted(SERVERS-live,key=int)
    dead=sorted([s for s in SERVERS if table[s]["MergeTo"].strip()],key=int)
    remaps=[{"source":s,"target":target(table,s)} for s in SNAP["baseline"] if target(table,s)!=s]
    uncovered=[r for r in remaps if r["target"] not in SERVERS or r["target"] not in live]
    mapped_baseline={target(table,s) for s in SNAP["baseline"]}
    checks.append({"branch":branch,"sha":refs[branch],"missing_from_igame":missing,"dead_selected":dead,
                   "remaps":remaps,"uncovered_targets":uncovered,"w1_mapped_equals_82":mapped_baseline==SERVERS})
    assert not missing and not dead and not uncovered and mapped_baseline==SERVERS
assert len(SERVERS)==82

audit=refs["audit-2026-11-18"]
paths={
 "player":"server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.ServerRechargeBargain.cs",
 "center":"server/CenterServer.Hotfix/CrossServerActivityMeta/CrossServerActivityServerRechargeBargainMeta.cs",
 "ledger":"server/CenterServer.Hotfix/CrossServerActivityMeta/ServerRechargeBargainLedger.cs",
 "rewards":"server/CenterServer.Hotfix/CrossServerActivityMeta/CrossServerActivityServerRechargeBargainMeta.RankRewards.cs",
 "model":"server/CenterServer/Entity/Activity/Model/CrossServerActivityServerRechargeBargainData.cs",
}
sources={key:raw(path,audit) for key,path in paths.items()}
for key,text in sources.items():
    (OUT/(key+".source.cs.txt")).write_text(text,encoding="utf-8",newline="")
guard=sources["center"].split("private int ValidateScore(",1)[1].split("var cfg =",1)[0]
static={
 "player_origin_fixed":"sourceServerId = GetMeta<BasicMeta>().OriginServerID" in sources["player"],
 "score_reports_host":"hostServerId = Config.ServerID" in sources["player"],
 "gate_checks_host":"Master.ServerIds.Contains(req.hostServerId)" in guard,
 "gate_does_not_require_origin_in_group":"Contains(req.sourceServerId)" not in guard,
 "ledger_accepts_origin":"req.playerId, req.sourceServerId, req.settlementKey" in sources["center"],
 "recipient_uses_origin_contributors":"GetServerContributors(Data, pair.Key)" in sources["rewards"],
 "recipient_is_player_id":"new MailAddrInfo { id = x, type = (int)MailAddrType.Player }" in sources["rewards"],
}
assert all(static.values()),static
harness=OUT/"ledger_regression"
harness.mkdir(exist_ok=True)
(harness/"Ledger.cs").write_text(sources["ledger"],encoding="utf-8",newline="")
(harness/"Model.cs").write_text(sources["model"],encoding="utf-8",newline="")
(harness/"LedgerRegression.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings><LangVersion>latest</LangVersion></PropertyGroup></Project>',encoding="utf-8")
(harness/"Program.cs").write_text('''using Center;
var data = new CrossServerActivityServerRechargeBargainData();
const long threshold = 430000;
var checks = 0;
void Check(bool ok, string label) { if (!ok) throw new Exception(label); checks++; Console.WriteLine("PASS " + label); }
ServerRechargeBargainLedger.Entry Entry(long player, int origin, string key, long score) => new(player, origin, key, key, score, 1000, threshold);
// Physical activity servers include 2060; origin 2010 was removed from the physical deployment list.
Check(ServerRechargeBargainLedger.Apply(data, Entry(1001,2010,"a",1250)) == ServerRechargeBargainLedger.ApplyResult.Applied, "merged source 2010 can score");
Check(data.playerScores[1001] == 1250 && data.serverScores[2010] == 1250, "personal and origin scores retained");
Check(ServerRechargeBargainLedger.Apply(data, Entry(1002,2010,"b",2500)) == ServerRechargeBargainLedger.ApplyResult.Applied, "second migrated player scores");
Check(ServerRechargeBargainLedger.Apply(data, Entry(1003,2060,"c",5000)) == ServerRechargeBargainLedger.ApplyResult.Applied, "target-born player scores");
Check(data.serverScores[2010] == 3750 && data.serverScores[2060] == 5000, "birth-server ledgers stay separate");
Check(ServerRechargeBargainLedger.Apply(data, Entry(1001,2010,"a",1250)) == ServerRechargeBargainLedger.ApplyResult.Replay && data.serverScores[2010] == 3750, "replayed order does not duplicate score");
Check(ServerRechargeBargainLedger.GetServerContributors(data,2010).SequenceEqual(new long[]{1001,1002}), "merged-origin reward recipients contain both players");
Check(ServerRechargeBargainLedger.GetServerContributors(data,2060).SequenceEqual(new long[]{1003}), "target-origin recipients remain correct");
Check(ServerRechargeBargainLedger.Apply(data, Entry(1001,2060,"d",250)) == ServerRechargeBargainLedger.ApplyResult.Applied && data.serverScores[2010] == 4000 && data.serverScores[2060] == 5000, "origin stays fixed after later host claim");
Console.WriteLine($"RESULT {checks}/9 PASS");
namespace Bson { [AttributeUsage(AttributeTargets.Class)] public sealed class BsonModelAttribute:Attribute {} }
''',encoding="utf-8")
run=subprocess.run(["dotnet","run","--project",str(harness/"LedgerRegression.csproj"),"--configuration","Release"],
                   capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=60,cwd=harness)
(OUT/"ledger_regression.log").write_text(run.stdout+run.stderr,encoding="utf-8")
assert run.returncode==0 and "RESULT 9/9 PASS" in run.stdout,(run.stdout+run.stderr)[-2000:]
result={"checked_utc":dt.datetime.now(dt.UTC).isoformat(),"selected_servers":sorted(SERVERS,key=int),
        "igame_dropdown_count":len(live),"branches":checks,"birth_server_static_checks":static,
        "ledger_regression_exit":run.returncode,"ledger_regression":"9/9 PASS; unmodified audit ledger and model, Bson attribute only stubbed",
        "audit_sha":audit,"source_sha256":{k:hashlib.sha256(v.encode()).hexdigest() for k,v in sources.items()},
        "production_runtime_tested":False,"safe_to_proceed_to_submit":True,
        "conclusion":"82个承载服无已合源服，11个已合源服的目标均在名单。合服玩家由目标服host路由，以原出生服分别计分/解锁；贡献者按玩家ID发奖，不因出生服不在82承载服中而漏掉。前提为线上部署对应audit版本。"}
(OUT/"preflight_result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
lines=["# W2 提交前合服核查（2026-11-19）", "", result["conclusion"], "", "- 用户已批准14张真提交及106031/150501按82服一组。本轮按指令先完成第1件；尚未提交任何新单。",
       "- 当天iGame下拉框104服；master/audit均新鲜读GitLab远端SHA，原W1 93服映射后恰为当前82服。",
       "- audit计分校验hostServerId；原出生服只要为正即可记账，PULL状态也不按出生服是否在参与服中拦截。",
       "- 服务器榜按出生服分别累计/解锁，82是物理承载服范围。结算按出生服贡献账本取玩家ID，不受源服退出下拉框影响。",
       "- 直接编译未改动的audit Ledger.cs和Model.cs，9/9合服/重放/收件人定向回归通过；全链路线上实充发奖未测试。",
       "- 发布前提保留：对应audit代码实际部署/热更、DLC、14包白名单配置热更在11-23团购开启前完成。", "", "| 已合源服 | 当前目标服 | 目标在82服 |", "|---|---|---|"]
lines.extend(f'|{r["source"]}|{r["target"]}|是|' for r in checks[0]["remaps"])
lines.extend(["", "证据：preflight_result.json、igame_servers_latest.json、master_Server.tsv、audit-2026-11-18_Server.tsv、5份audit源码与ledger_regression.log。",
              "下一步：第2件先提交双倍券103740/103741、航海P2 102816及BP102269，再提交其余10张；每单回读单号状态。钓鱼不提，黑金至尊不重提。"])
(OUT/"合服核查结论.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"safe_to_proceed_to_submit":True,"audit":audit,"server_count":82,"regression":"9/9 PASS","report":str(OUT/"合服核查结论.md")},ensure_ascii=False,indent=2))
