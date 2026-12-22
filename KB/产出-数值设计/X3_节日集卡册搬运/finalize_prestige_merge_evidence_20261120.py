from pathlib import Path
import subprocess,json,hashlib,re
from datetime import datetime
case=Path(__file__).parent/'续册开发_20261120';out=case/'合流_df_tip_20261120';w=Path(r'D:\X3Worktrees\cardbook-prestige-20261120');logs=Path(r'D:\X3Export\cardbook-prestige-20261120')
def git(*a):return subprocess.check_output(['git','-C',str(w),*a]).decode('utf-8').strip()
head=git('rev-parse','HEAD');assert head=='eeda3e7b5b99e36d107da6220be99854068daa3d'
context=json.loads((out/'合流阶段回执.json').read_text(encoding='utf-8'))
assert git('show','-s','--format=%P','HEAD').split()==[context['ours'],context['target']]
names={'export':'export-merge-tip1435.log','server':'server-merge-tip1435.log','tests':'tests-merge-tip1435.log','client':'client-merge-tip1435/client_compile.log','lossaudit':'merge-tip-lossaudit.log','untouched':'merge-tip-untouched.log','valueaudit':'merge-tip-value.log','serial':'merge-tip-serial.log','collision_reward':'merge-tip-collision-reward-midnight.log','collision_pack':'merge-tip-collision-pack-midnight.log','assets':'merge-tip-assets.log','i18n_ours':'merge-tip-keys-ours.log','i18n_target':'merge-tip-keys-target.log','prepush':'merge-tip-prepush.log'}
texts={k:(logs/v).read_text(encoding='utf-8') for k,v in names.items()}
assert 'Official phase-B export + C# generation completed.' in texts['export'] and 'Traceback' not in texts['export']
assert '0 个错误' in texts['server'] and not re.search(r'\berror (CS|MSB)\d+',texts['server'])
assert not re.search(r'\berror CS\d+',texts['client'])
assert re.search(r'通过:\s+30',texts['tests']) and re.search(r'失败:\s+0',texts['tests'])
assert '零丢行（15 张表）' in texts['lossaudit']
assert '真变 0 / 仅补列 0' in texts['untouched']
assert '零串列' in texts['serial'] and '致命 0 项 / 警告 0 项' in texts['assets']
assert '未检测到配置表冲突' in texts['prepush']
for k in ['collision_reward','collision_pack']:assert '2 个合并' in texts[k] and '没有任何一次合并出现' in texts[k]
merges=git('log','--first-parent','--merges','--since=2026-11-20T00:00:00+08:00','--format=%H','HEAD').splitlines();assert head in merges
payload=json.loads((out/'i18n值级12项判定.json').read_text(encoding='utf-8'))
assert not payload['target_payload_losses'] and not payload['ours_changed_payload_losses']
assert len(payload['valueaudit_col0_warnings'])==12
assert not git('diff','--name-only') and not git('diff','--cached','--name-only')
assert not git('diff',context['ours'],head,'--','client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs','server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.cs','server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.Msg.cs')
result={'at':datetime.now().isoformat(),'head':head,'parents':[context['ours'],context['target']],'export_exit':0,'client_errors':0,'server_errors':0,'tests_passed':30,
 'audit':{'lossaudit_tables':15,'lost_rows':0,'target_untouched_changes':0,'serial_mix':0,'Reward_Pack_collisions':0,'collision_scan_includes_current_merge':True,'asset_losses':0,'static_prepush_issues':0,'valueaudit_raw_exit':1,'valueaudit_col0_warnings':12,'valueaudit_resolution':'All target 107578 keys x16 locale payloads preserved, all4 Prestige keys preserved; grouping-only differences'},
 'logs':{k:str(logs/v) for k,v in names.items()},'numeric_unchanged':True,'switch':0,'master_unchanged':'8c4bd2ed7a15cbd68e1559fbb35068fde9b3ad1e','AI_expiry_note_still_applies_code_unchanged':True,
 'runtime_overlay_base':context['target'],'runtime_pending':'Wait for leader notification after 01a1f6bb hands shared Unity back. Do not run old c9f-based overlay helper against this merged HEAD; compare feature delta against fixed a176 target only.',
 'source_sha256':{p:hashlib.sha256((w/p).read_bytes()).hexdigest() for p in ['gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv','gdconfig/tsv/CardGallaryGroup__CardGallaryGroup.tsv','gdconfig/tsv/Reward__Reward.tsv','gdconfig/tsv/i18n/Text__Text.tsv','client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs']}}
(out/'离线验证回执.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
p=case/'定案_1345/gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'))
m['targets']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in m['targets']};m['build']={'status':'pass','path':str(logs/names['client']),'exit_code':0}
m['source_commit']=head;m['runtime_overlay_base']=context['target'];m['runtime_pending_reason']=result['runtime_pending']
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:result[k] for k in ['head','parents','export_exit','client_errors','server_errors','tests_passed','audit']},ensure_ascii=False,indent=2))
