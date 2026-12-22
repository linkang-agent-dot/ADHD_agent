from pathlib import Path
import json,subprocess,os,hashlib,shutil
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*a,input=None):return subprocess.check_output(['git','-C',str(W),*a],env=env,input=input)
assert git('branch','--show-current').strip()==b'feature/bf-slot-v1-df-20261105'
agent=json.loads((O/'多倍券撤除_执行清单.json').read_text(encoding='utf-8'));ours=json.loads((O/'撤券_主线程schema协议改动.json').read_text(encoding='utf-8'))
for rel in ['client/Assets/GameMainLogicEditor/SlotMachine/GiftCouponGuiLayout.json','client/Assets/GameMainLogicEditor/SlotMachine/GiftCouponGuiLayout.json.meta']:
 p=W/rel;backup=O/'撤券原像'/rel
 if p.is_file():
  assert not backup.exists();backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,backup);p.unlink()
 else:assert backup.is_file() and backup.read_bytes()==git('show','HEAD:'+rel)
allowed={r['path'] for r in agent['files']}|{r['path'] for r in ours['files']}|{'client/Assets/GameMainLogicEditor/SlotMachine/GiftCouponGuiLayout.json','client/Assets/GameMainLogicEditor/SlotMachine/GiftCouponGuiLayout.json.meta','client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs','client/Assets/Scripts/CSSharedHotfix/Common/Protos/gift.cs','client/Assets/Scripts/Protos/gift.cs','client/Assets/TFWConfig/Protobuf/msgid.def','gdconfig/tsv/Reward__Reward.tsv'}
unstaged=set(git('diff','--name-only').decode().splitlines());assert unstaged<=allowed,unstaged-allowed
git('add','--sparse','--',*sorted(unstaged));assert not git('diff','--name-only','--diff-filter=U').strip()
tree=git('write-tree').decode().strip();parents=[git('rev-parse','HEAD').decode().strip(),git('rev-parse','MERGE_HEAD').decode().strip()]
candidate=git('commit-tree',tree,'-p',parents[0],'-p',parents[1],input=b'Audit preview only: merge latest target and remove independent coupon\n').decode().strip()
previous=json.loads((R/'数值配置_v1_1502/client_offline/final_3632/input_manifest.json').read_text(encoding='utf-8'));deps=[]
for d in previous['dependency_source_comparison'][1:]:
 changed=[p for p in git('diff','--name-only',previous['frozen_tree'],tree,'--',d['path']).decode().splitlines() if p.endswith(('.cs','.asmdef'))];deps.append({'path':d['path'],'changed_sources':changed})
receipt={'tree':tree,'audit_candidate_commit':candidate,'parents':parents,'pending_merge':True,'newly_staged':sorted(unstaged),'dependency_reuse_audit':deps,'owned_deletions':sorted(p for p in allowed if not (W/p).exists())};(O/'最终候选.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'tree':tree,'candidate':candidate,'lower_assembly_changes':deps},ensure_ascii=False),flush=True)
