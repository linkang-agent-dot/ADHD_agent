"""Read-only frozen-tree/export regression against the previous reviewed expectations."""
import csv, hashlib, importlib, io, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = Path(r'D:\X3Worktrees\df11-devfestival-refresh-20261104')
TREE = '20a08c797ddf92139b2022c7be15ae87203b3eba'
PREV = ROOT.parent / 'final_f042_e428'
EXP = REPO / 'gdconfig' / 'temp_dev'
sys.path.insert(0, str(EXP / 'python_pb'))
def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args])
def table(path):
    rows = list(csv.reader(io.StringIO(git('show', TREE+':'+path).decode('utf-8-sig')), delimiter='\t'))
    h = next(i for i,r in enumerate(rows) if r and r[0] in ('ID','Id'))
    return {r[0]:dict(zip(rows[h],r)) for r in rows[h+1:] if r and r[0].isdigit()}
hashes={}
def pb(name):
    raw=(EXP/'ProtoGen'/(name+'.bytes')).read_bytes();hashes[name]=hashlib.sha256(raw).hexdigest()
    m=getattr(importlib.import_module(name+'_pb2'),'C'+name)();m.ParseFromString(raw);return m
ao,score,reward,task,price,hero,achieve=[pb(n) for n in ['ActvOnline','ActvScoreGroup','Reward','ActvKvkTask','PackPrice','HeroSkin','AchievePack']]
def contents(group):
    return [[x.ItemID,x.NumList[0]] for _,x in sorted(reward.Configs.items()) if x.RewardID==group]
from CustomMessage_pb2 import CDictStringStringInnerMessage
langs={}
for p in (EXP/'ProtoGen'/'i18n').glob('*.bytes'):
    raw=p.read_bytes();m=CDictStringStringInnerMessage();m.ParseFromString(raw);langs[p.stem]=m.Vals;hashes['i18n/'+p.stem]=hashlib.sha256(raw).hexdigest()
checks=[]
def check(label,actual,expected):
    checks.append(dict(check=label,actual=actual,expected=expected,passed=actual==expected))
for c in json.loads((PREV/'final_bytes_receipt.json').read_text(encoding='utf-8'))['checks']:
    label=c['check'];parts=label.split('/');expected=c['expected']
    if label=='6031 seven stages':actual=sorted(k for k,v in score.Configs.items() if v.ScoreGroup==6031)
    elif label=='stage cards':actual=sum(n for v in score.Configs.values() if v.ScoreGroup==6031 for i,n in contents(v.Reward) if i==180092)
    elif label=='old clearance cards':actual=sum(n for g in range(85015,85061,5) for i,n in contents(g) if i==180092)
    elif label=='PackPrice105':actual=price.Configs['105'].Dollar
    elif parts[-1] in ('score','reward','contents'):
        s=score.Configs[int(parts[0])];actual={'score':s.AimScore,'reward':s.Reward,'contents':contents(s.Reward)}[parts[-1]]
    elif parts[-1] in ('count','unique') and int(parts[0])>=100000:
        w=list(ao.Configs[int(parts[0])].RechargePointPackWhitelist);actual=len(w if parts[-1]=='count' else set(w));expected=226 if parts[0]=='100652' else 221
    elif parts[-1] in langs:
        actual=langs[parts[-1]]['TXT_ActvOnline_ActvDesc_'+parts[0]]
    else:
        t=task.Configs[int(parts[0])];actual={'901':t.TaskType,'tier':t.Parameter1,'count':t.Count}[parts[-1]]
    check(label,actual,expected)
check('HeroSkin104703.AdvanceCost',list(hero.Configs[104703].AdvanceCost),[5304711,5304712,82043])
check('Achieve121.TriggerParamVals',list(achieve.Configs[121].TriggerParamVals),[108502])
check('Achieve121.Target',achieve.Configs[121].Target,8501)
check('AO109401.MailID',ao.Configs[109401].MailID,101109)
check('all card total',sum(n for v in score.Configs.values() if v.ScoreGroup==6031 for i,n in contents(v.Reward) if i==180092)+sum(n for g in [85324,85325,85326,85328] for i,n in contents(g) if i==180092),62)
plan=json.loads((ROOT/'whitelist_decision_precheck.json').read_text(encoding='utf-8'))
for d in plan['decisions']:
    check(d['AO']+'/exact whitelist ordered union',list(ao.Configs[int(d['AO'])].RechargePointPackWhitelist),[int(x) for x in d['union']])
# Target-only code/table changes must survive byte for byte; combined AO/Text
# are instead covered by the field/key three-way semantic audit.
target='69a21d9b832adda74765192e5379c30684e0d0f0'
for path in git('diff','--name-only','e4280db426c9524b382491df79c084cdfee8c1a4',target).decode().splitlines():
    if path.endswith(('ActvOnline__ActvOnline.tsv','Text__Text.tsv')):continue
    check('target blob '+path,git('rev-parse',TREE+':'+path).decode().strip(),git('rev-parse',target+':'+path).decode().strip())
# Static width warnings: count only non-empty overflow fields.
path='gdconfig/tsv/i18n/Text__Text.tsv'
rows=list(csv.reader(io.StringIO(git('show',TREE+':'+path).decode('utf-8-sig')),delimiter='\t'))
h=2
assert rows[h][0]=='键值' and rows[3][2]=='Key'
width=len(rows[h])
bad=[i+1 for i,r in enumerate(rows[h+1:],h+1) if any(r[width:])]
check('Text nonempty overflow',bad,[])
report=dict(tree=TREE,hashes=hashes,checks=checks,passed=all(x['passed'] for x in checks))
(ROOT/'final_bytes_receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(tree=TREE,checks=len(checks),passed=report['passed'],failed=[x for x in checks if not x['passed']]),ensure_ascii=False))
sys.exit(0 if report['passed'] else 1)
