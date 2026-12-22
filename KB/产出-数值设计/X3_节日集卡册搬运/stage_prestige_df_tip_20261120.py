"""Resolve generated-cache conflicts from an official export; preserve the fixed target's other metadata."""
from pathlib import Path
import subprocess,os,json,hashlib,csv,io
root=Path(__file__).parent;out=root/'续册开发_20261120/合流_df_tip_20261120';out.mkdir(exist_ok=True)
w=Path(r'D:\X3Worktrees\cardbook-prestige-20261120');exports=Path(r'D:\X3Export\cardbook-prestige-20261120')
def git(*args):return subprocess.check_output(['git','-C',str(w),*args])
ours=git('rev-parse','HEAD').decode().strip();target=git('rev-parse','MERGE_HEAD').decode().strip();base=git('merge-base',ours,target).decode().strip()
assert ours=='9453421d6875ab745b6e907c66df11cf15b10a39' and target=='a176f65a7e757c2acc59253c0553190a7f8fa181'
assert git('branch','--show-current').decode().strip()=='feature/cardbook-prestige-20261120'
log=(exports/'export-merge-tip1435.log').read_text(encoding='utf-8')
assert 'Official phase-B export + C# generation completed.' in log and 'Traceback' not in log
cfg=w/'client/Assets/Res/Config/ProtoGen';official=exports/'official-merge-tip1435/ProtoGen'
keys=['CardGallaryBook.bytes','CardGallaryGroup.bytes','Reward.bytes']+['i18n/'+p.name for p in (cfg/'i18n').glob('*.bytes')]
assert len(keys)==19
for k in keys:assert (cfg/k).read_bytes()==(official/k).read_bytes(),k
manifest=cfg/'AllTableDataMd5.txt';before=git('show',target+':client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt')
def key(line):return line.split(b':',1)[0].strip().decode().replace('\\','/')
replacement={key(line):line for line in manifest.read_bytes().splitlines() if key(line) in keys};assert len(replacement)==len(keys)
ending=b'\r\n' if b'\r\n' in before else b'\n'
manifest.write_bytes(ending.join(replacement.get(key(line),line) for line in before.splitlines())+ending)
paths=['client/Assets/Res/Config/ProtoGen/'+k for k in keys]+['client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt']
subprocess.run(['git','-C',str(w),'add','--sparse','--',*paths],check=True)
assert not git('diff','--name-only','--diff-filter=U')
# Keep every target-only change already staged by merge. Undo only this export's unstaged, unrelated generated noise.
feature=set(git('diff','--name-only',base,ours).decode().splitlines())
restored=[]
for rel in git('diff','--name-only').decode().splitlines():
    if rel not in feature and rel.startswith(('client/Assets/Res/Config/ProtoGen/','client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/')):
        subprocess.run(['git','-C',str(w),'restore','--source='+target,'--worktree','--',rel],check=True,env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1'))
        restored.append(rel)
assert not git('diff','--name-only'),git('diff','--name-only').decode()
# No target delta may be reverted outside this feature's exact original file set.
net=set(git('diff','--name-only',target).decode().splitlines())
assert net<=feature,sorted(net-feature)
def table(p):
    r=list(csv.reader(io.StringIO(p.read_text(encoding='utf-8')),delimiter='\t'))
    return r[5],[dict(zip(r[5],x)) for x in r[6:] if x and x[0]]
b=next(x for x in table(w/'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv')[1] if x['Id']=='1081002')
assert b['PrestigeOpen']=='0' and b['PrestigeMaxRounds']=='3' and b['PrestigeBookRewards']=='[826188,826188]'
mapped=json.loads((root/'续册开发_20261120/定案_1345/资源配置映射.json').read_text(encoding='utf-8'))
actual={r['ID']:r for r in table(w/'gdconfig/tsv/Reward__Reward.tsv')[1]}
for row in mapped['new_reward_rows']:assert actual[row['ID']]==row,row['ID']
context={'base':base,'ours':ours,'target':target,'export_exit':0,'unmerged_paths':0,'restored_only_own_generated_noise':restored,'net_feature_files':sorted(net),'no_target_change_reverted_outside_feature':True,'numeric_rows_exact':True,'switch':0}
(out/'合流阶段回执.json').write_text(json.dumps(context,ensure_ascii=False,indent=2),encoding='utf-8')
message='''Merge branch 'dev_festival' into feature/cardbook-prestige-20261120

X3NEW-黑五续册吸收最新df tip并重生成冲突缓存
- 固定目标a176f65；TSV按官方cell/key三方driver融合，未cherry-pick/未选边。
- Text75处、Reward11处自动融合，无TSV未决；两侧15表双向丢行=0、目标未改行真变=0。
- 17个i18n/MD5产物冲突全部由本人WT官方ExportTable重新生成，exit0。
- R2=R3同2R、余卡/券保留、无续轮外显、全开关0不变；首轮/BP不重发。
- 只更新当前功能源分支与Draft !5948；不合MR、不部署、不占共享Unity。
'''
(out/'merge-message.txt').write_text(message,encoding='utf-8')
print(json.dumps({k:v for k,v in context.items() if k not in ['net_feature_files','restored_only_own_generated_noise']},ensure_ascii=False));print('unrelated generated outputs restored:',len(restored))
