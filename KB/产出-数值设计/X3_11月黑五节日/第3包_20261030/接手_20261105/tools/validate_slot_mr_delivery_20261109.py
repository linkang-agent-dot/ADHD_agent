from pathlib import Path
import json,re,subprocess,os,datetime,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));git=lambda *a:subprocess.check_output(['git','-C',str(W),*a],env=env).decode().strip();actual=read(O/'最终实际提交.json');remote=read(O/'远端源分支与MR核验.json');mr=remote['MR_readbacks'][-1];assert actual['commit']==git('rev-parse','HEAD')==remote['remote_source_SHA']=='cb811c2ed504731a20aeaf2cafba4d1725c9805c'
assert not git('status','--porcelain=v1','-uall');assert git('rev-parse','HEAD^{tree}')==read(O/'最终候选.json')['tree'];assert mr['sha']==actual['commit'] and mr['merge_status']=='can_be_merged' and mr['has_conflicts'] is False and mr['draft'] is True and mr['state']=='opened'
backend=read(O/'最终后端与导表回执.json')['checks'];assert backend['export']['exit']==backend['static']['exit']==0 and all(r['exit']==0 for r in backend['build']);assert all(r['exit']==0 for r in read(O/'最终客户端编译回执.json')['phases']);log=Path(backend['export']['log']).read_text(encoding='utf-8',errors='replace');assert all(s in log for s in ['protoc 编译成功','generate localization bytes success.','MD5 values generated']);assert 'Traceback (most recent call last)' not in log
trx=ET.parse(O/'tests/slot_without_coupon.trx').getroot();counters=next(e for e in trx.iter() if e.tag.endswith('Counters'));assert counters.attrib['passed']=='28' and counters.attrib['failed']=='0'
assert not read(O/'独立守门_config.json')['blocking_failures'];assert read(O/'最终审计_授权撤表与Text软警告归因.json')['unexplained_table_or_row_losses']==0;assert read(O/'推送全量i18n软警告_目标归因.json')['new_unexplained_i18n_issues']==0
links=0
for doc in [O/'README.md',R/'Unity实机_20261109/验收交接_20261109.md']:
 for target in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8')):
  if target.startswith('https://'):continue
  assert (doc.parent/target).resolve().exists(),(doc,target);links+=1
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'commit':actual['commit'],'remote_source_exact_verified':True,'MR_merge_status':mr['merge_status'],'has_conflicts':False,'draft':True,'target_merged':False,'working_tree_clean':True,'official_export_exit':0,'server_and_client_compile_errors':0,'slot_tests':28,'unexplained_merge_loss':0,'independent_blockers':0,'local_handoff_links_checked':links,'runtime2669_full_game_not_claimed':True,'shared_Unity_not_probed_after_other_owner_claimed':True}
(O/'最终交付校验.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False),flush=True)
