"""Resolve only generated conflicts using this WT's completed official export."""
from pathlib import Path
import csv, io, json, os, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
root=Path(__file__).parent
contexts=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts']
name=sys.argv[1]; c=contexts[name]; w=Path(c['worktree'])
def git(*a): return subprocess.check_output(['git','-C',str(w),*a])
assert git('branch','--show-current').decode().strip()==c['branch']
assert git('rev-parse','HEAD').decode().strip()==c['ours']
assert git('rev-parse','MERGE_HEAD').decode().strip()==c['target']
log=(root/name/'export.log').read_text(encoding='utf-8')
assert 'Official phase-B export + C# generation completed.' in log and 'Traceback' not in log
prefix='client/Assets/Res/Config/ProtoGen/'
cfg=w/prefix; official=root/('exports-'+name)/'official-handbook-merge/ProtoGen'
keys=['CardGallaryBook.bytes','CardGallaryGroup.bytes','Reward.bytes']+['i18n/'+p.name for p in (official/'i18n').glob('*.bytes')]
assert len(keys)==19
for k in keys:
    assert (cfg/k).read_bytes()==(official/k).read_bytes(), k
    assert not (cfg/k).read_bytes().startswith(b'version https://git-lfs'), k
def key(line): return line.split(b':',1)[0].strip().decode().replace('\\','/')
manifest=cfg/'AllTableDataMd5.txt'; before=git('show',c['target']+':'+prefix+'AllTableDataMd5.txt')
replacement={key(line):line for line in manifest.read_bytes().splitlines() if key(line) in keys}
assert len(replacement)==19
ending=b'\r\n' if b'\r\n' in before else b'\n'
manifest.write_bytes(ending.join(replacement.get(key(line),line) for line in before.splitlines())+ending)
paths=[prefix+k for k in keys]+[prefix+'AllTableDataMd5.txt']
subprocess.run(['git','-C',str(w),'add','--sparse','--',*paths],check=True)
assert not git('diff','--name-only','--diff-filter=U')
feature=set(git('diff','--name-only',c['base'],c['ours']).decode().splitlines())
restored=[]
for rel in git('diff','--name-only').decode().splitlines():
    if rel not in feature and rel.startswith((prefix,'client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/')):
        # INDEX preserves the three-way target changes; restore only export side effects.
        subprocess.run(['git','-C',str(w),'restore','--worktree','--ignore-skip-worktree-bits','--',rel],check=True,env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1'))
        restored.append(rel)
assert not git('diff','--name-only'),git('diff','--name-only').decode()
net=set(git('diff','--name-only',c['target']).decode().splitlines())
assert net<=feature,sorted(net-feature)
ui='client/Assets/Scripts/UI/CardBook/'
for rel in [ui+'UICardBookEntrance.cs',ui+'CardGroupItem.cs','client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab']:
    # Compare normalized LF because checkout may use CRLF.
    assert (w/rel).read_bytes().replace(b'\r\n',b'\n')==git('show',c['target']+':'+rel).replace(b'\r\n',b'\n'),rel
book=(w/(ui+'UICardBook.cs')).read_text(encoding='utf-8')
targetbook=git('show',c['target']+':'+ui+'UICardBook.cs').decode().replace('\r\n','\n')
assert book==targetbook.replace('var rewardsGid = m_GroupCfg.RewardsFirst;','var rewardsGid = CardMgr.Instance.GetGroupRoundReward(m_GroupCfgID);')
handbook=(w/(ui+'UICardBookHandbook.cs')).read_text(encoding='utf-8')
targethandbook=git('show',c['target']+':'+ui+'UICardBookHandbook.cs').decode().replace('\r\n','\n')
expectedhandbook=targethandbook.replace('            if (cfg == null || cfg.RewardsFirst <= 0)','            var rewardId = CardMgr.Instance.GetGroupRoundReward(CurGroup);\n            if (cfg == null || rewardId <= 0)').replace('rewardID = cfg.RewardsFirst,','rewardID = rewardId,')
assert handbook==expectedhandbook,'Handbook must retain target plus only round reward preview'
def table(p):
    rows=list(csv.reader(io.StringIO(p.read_text(encoding='utf-8')),delimiter='\t'))
    return [dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]]
books=table(w/'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv')
assert all(r.get('PrestigeOpen','') in ('','0') for r in books)
b=next(r for r in books if r['Id']=='1081002')
assert b['PrestigeMaxRounds']=='3' and b['PrestigeBookRewards']=='[826188,826188]'
mapping=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_节日集卡册搬运\续册开发_20261120\定案_1345\资源配置映射.json')
expected=json.loads(mapping.read_text(encoding='utf-8'))['new_reward_rows']
actual={r['ID']:r for r in table(w/'gdconfig/tsv/Reward__Reward.tsv')}
for row in expected: assert actual[row['ID']]==row,row['ID']
receipt={'branch':c['branch'],'base':c['base'],'ours':c['ours'],'target':c['target'],'export_exit':0,'unmerged':0,'target_handbook_prefab_exact':True,'target_entrance_group_handbook_exact':True,'book_only_round_reward_delta':True,'numeric_rows_exact':True,'all_switches':0,'restored_generated_noise':restored,'net_feature_files':sorted(net)}
(root/name/'stage-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(name,'staged; target fixes exact; numeric exact; generated noise restored',len(restored),'net files',len(net))
