# 全量对账原料：AO 并集 + iGame 现状 + GroupSchedule 宿主。只读。
import subprocess, csv, io, json, re, ssl, urllib.request, pathlib, datetime, sys
sys.stdout.reconfigure(encoding='utf-8')
G = lambda *a: subprocess.check_output(['git', '-C', 'C:/x3-project', *a]).decode('utf-8', 'replace')
def rows(ref, t): return list(csv.reader(io.StringIO(G('show', f'{ref}:gdconfig/tsv/{t}.tsv')), delimiter='\t'))
U = {}
for ref in ('origin/master', 'origin/dev_festival'):
    ao = rows(ref, 'ActvOnline__ActvOnline'); h = ao[5]
    for r in ao[6:]:
        if not r or not r[0].isdigit(): continue
        d = dict(zip(h, r))
        if d.get('GroupId') in ('168', '173') or '26黑五' in d.get('列1', '') or '黑五' in d.get('列1', '')[:12]:
            U.setdefault(r[0], {'src': set()})
            U[r[0]].update({k: d.get(k, '') for k in ('列1', 'ActvName', 'ActvType', 'IsOn', 'TimeController', 'GroupId', 'ContentID', 'PreviewTime', 'BaseActvID')})
            U[r[0]]['src'].add('AO@' + ref.split('/')[1])
tot = open(r'C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/iGame提单总表_20261103.md', encoding='utf-8').read().split('\n')
for l in tot:
    c = l.split('|')
    if len(c) > 9 and c[1].strip().isdigit():
        U.setdefault(c[1].strip(), {'src': set()}); U[c[1].strip()]['src'].add('总表'); U[c[1].strip()]['总表窗口'] = c[8]; U[c[1].strip()]['总表方式'] = c[10] if len(c) > 10 else ''
v3 = json.load(open(r'C:/ADHD_agent/KB/产出-工具与可视化/X3封包前新付费点连带机检_20261113/reports/current-tip-final-v3.json', encoding='utf-8'))
for k in re.findall(r'"(\d{6,8})"', json.dumps(v3)):
    if k in U: U[k]['src'].add('机检v3')
gs = rows('origin/master', 'ActvOnline__ActvGroupSchedule')
host = {}
for r in gs[6:]:
    if r and r[1] == '1': host.setdefault(r[4], []).append(r[2])
auth = json.loads((pathlib.Path.home() / '.igame-auth.json').read_text(encoding='utf-8'))
H = {"accept": "*/*", "authorization": "Bearer " + auth["token"], "clientid": auth.get("clientId") or auth.get("clientid"), "gameid": "1090", "regionid": "201", "origin": "https://igame.tap4fun.com", "referer": "https://igame.tap4fun.com/"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
ex = []
for pi in range(1, 6):
    j = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://webgw-cn.tap4fun.com/ark/activity/list?pageIndex={pi}&pageSize=300", headers=H), timeout=120, context=ctx).read().decode('utf-8', 'replace'))
    d = j.get('data') or []
    if not d: break
    ex += d
f = lambda t: datetime.datetime.fromtimestamp(t / 1000, datetime.UTC).strftime('%m-%d %H:%M') if t else '-'
tk = {}
for a in ex:
    c = str(a.get('activityConfigId'))
    if c in U and a.get('startTime', 0) >= 1794000000000 and a.get('status') not in (19,):
        rs = a.get('responses'); rs = json.loads(rs) if isinstance(rs, str) else (rs or [])
        ok = 0
        for x in rs:
            try: ok += sum(1 for y in json.loads(x['data']) if y.get('deploy') == 'success')
            except Exception: pass
        tk.setdefault(c, []).append({'id': a['id'], 'status': a['status'], 'win': f(a['startTime']) + '~' + f(a['endTime']), 'srv': sum(len(g) for g in a['servers']), 'ok': ok, 'by': a.get('updatedName')})
out = {k: {**{kk: (sorted(vv) if isinstance(vv, set) else vv) for kk, vv in v.items()}, 'host': host.get(k, []), 'tickets': tk.get(k, [])} for k, v in U.items()}
json.dump(out, open('universe.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('AO', len(out), 'with tickets', sum(1 for v in out.values() if v['tickets']), 'igame rows', len(ex))
