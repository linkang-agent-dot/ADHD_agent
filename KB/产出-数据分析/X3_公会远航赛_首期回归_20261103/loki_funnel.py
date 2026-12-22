"""触达漏斗前三步 + 期末结算日志（Loki，只读）。窗口超量自动二分，确保不截断。
输出 raw/loki_<step>.json = {uid: 首次时间}；raw/loki_settle.json = 结算日志行。"""
import json, re, subprocess, datetime as dt, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
CFG = json.loads(Path(r"C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\上线行为持续监控\config\monitor.json").read_text(encoding="utf-8"))
LOGCLI = r"C:\Users\linkang\bin\logcli\logcli"
SEL = '{env="prod",module="PlayService",serverid=~"%s"}' % "|".join(CFG["servers"])
LIMIT = 30000
B, E = dt.datetime(2026,10,28,23,0), dt.datetime(2026,11,3,0,0)   # UTC = 北京 10-29 07:00 ~ 11-03 08:00
def fetch(flt, t0, t1, depth=0):
    out = subprocess.run([LOGCLI,"query","--addr","http://47.254.84.111:3100","--org-id","1090-x3-9a0d24f0",
        "--from",t0.strftime("%Y-%m-%dT%H:%M:%SZ"),"--to",t1.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "--limit",str(LIMIT),"--quiet",SEL+flt],capture_output=True,text=True,encoding="utf-8",errors="replace").stdout
    lines=[l for l in out.splitlines() if l.strip()]
    if len(lines)>=LIMIT:
        if t1-t0 <= dt.timedelta(minutes=5): raise RuntimeError(f"still truncated at {t0}")
        m=t0+(t1-t0)/2
        return fetch(flt,t0,m,depth+1)+fetch(flt,m,t1,depth+1)
    return lines
def step(name, flt, seg=6):
    users={}; t=B; n=0
    while t<E:
        t1=min(t+dt.timedelta(hours=seg),E)
        for l in fetch(flt,t,t1):
            n+=1
            for u in re.findall(r"ServerPlayer\[(\d+)\]",l):
                users.setdefault(u,l[:25])
        print(name,t,len(users),flush=True); t=t1
    (ROOT/"raw"/f"loki_{name}.json").write_text(json.dumps({"filter":flt,"from":str(B),"to":str(E),"lines":n,"users":users},ensure_ascii=False),encoding="utf-8")
if __name__=="__main__":
    which=sys.argv[1:] or ["settle","join","accept","enter"]
    for w in which:
        if w=="settle":
            sel='{env="prod",serverid=~"%s"} |= "GuildRegatta settle union"' % "|".join(CFG["servers"])
            out=subprocess.run([LOGCLI,"query","--addr","http://47.254.84.111:3100","--org-id","1090-x3-9a0d24f0","--from","2026-11-02T23:00:00Z","--to","2026-11-03T08:00:00Z","--limit","20000","--quiet",sel],capture_output=True,text=True,encoding="utf-8",errors="replace").stdout
            lines=[l for l in out.splitlines() if l.strip()]
            (ROOT/"raw"/"loki_settle.json").write_text(json.dumps(lines,ensure_ascii=False),encoding="utf-8"); print("settle",len(lines),flush=True)
        elif w=="enter": step("enter",' |= "ActivityMeta->GuildRegattaGroupInfoReq"',2)
        elif w=="join": step("join",' |= "ActivityMeta->GuildRegattaJoinReq"')
        elif w=="accept": step("accept",' |= "ActivityMeta->GuildRegattaTaskOpReq" |= "\\"op\\":0"')
