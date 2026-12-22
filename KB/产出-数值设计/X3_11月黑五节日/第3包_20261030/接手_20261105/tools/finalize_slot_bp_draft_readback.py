"""Fresh final SHA/TSV/export checks; historical receipts remain untouched."""
from pathlib import Path
import json,hashlib,subprocess,csv,io
R=Path(__file__).resolve().parents[1];O=R/'外部供币_BP与累充_2039'
for key in ['A','B']:
 d=O/f'方案{key}';m=json.loads((d/'配置草案.json').read_text(encoding='utf-8'));w=Path(m['wt']);exp=json.loads((d/'导表回执.json').read_text(encoding='utf-8'));commit=json.loads((d/'本地提交.json').read_text(encoding='utf-8'))
 def git(*args):return subprocess.check_output(['git','-C',str(w),*args]).decode().strip()
 assert git('branch','--show-current')==m['branch'];assert git('rev-parse','HEAD')==commit['commit'];assert not git('status','--porcelain')
 assert exp['exit_code']==0 and 'attempt4' in exp['output'];assert exp['input_hashes']==m['paths']
 for rel,digest in m['paths'].items():
  assert hashlib.sha256((w/rel).read_bytes()).hexdigest()==digest,rel
  assert hashlib.sha256(subprocess.check_output(['git','-C',str(w),'show','HEAD:'+rel])).hexdigest()==digest
 def table(rel):
  rows=list(csv.reader(io.StringIO((w/rel).read_text(encoding='utf-8-sig')),delimiter='\t'));return rows[5],{r[0]:r for r in rows[6:] if r and r[0]}
 h,t=table('gdconfig/tsv/RuleTips__RuleTips.tsv');value=t['379210'][h.index('Content')];assert value.count(chr(92)+'n')==2 and chr(92)*2+'n' not in value
 rel=next(p for p in m['paths'] if Path(p).name.startswith('Text__'));h,t=table(rel);row=t['TXT_RuleTips_Content_379210'];assert all(v.count(chr(92)+'n')==2 and chr(92)*2+'n' not in v for v in row[3:19])
 changed=git('diff','--name-only',commit['base'],'HEAD').splitlines();assert set(changed)==set(m['paths']) and all(p.startswith('gdconfig/tsv/') for p in changed)
 delta=git('diff','--name-only',commit['original_numeric_commit'],'HEAD').splitlines();assert set(delta)=={'gdconfig/tsv/RuleTips__RuleTips.tsv',rel,'gdconfig/tsv/ActvOnline__ActvOnline.tsv'}
 h,t=table('gdconfig/tsv/ActvOnline__ActvOnline.tsv');maps={'103792':'3791002,82062012','103794':'3791001,2100','103795':'3791001,2100'}
 assert all(t[aid][h.index('ItemRecycle')]==value and t[aid][h.index('CloseType')]=='1' for aid,value in maps.items())
 assert t['103791'][h.index('ItemRecycle')]=='3791001,2100|3791002,82062012|3791003,2100'
 r={'plan':key,'commit':commit['commit'],'previous_numeric_commit':commit['original_numeric_commit'],'branch':m['branch'],'clean':True,'all_current_input_hashes_match_committed_and_exported':True,'changed_paths':changed,'repair_delta_since_original_numeric_review':delta,'new_rule_cn_and_16_language_escape_depth_passed':True,'mail_recycle_mappings':maps,'same_end_second_and_no_single_child_early_close_required':True,'export':exp,'no_new_cs_or_ui_changes':True,'pushed':False,'runtime_verified':False,'historical_numeric_readback':str(d/'配置读回与总投放.json'),'boundary':'Original numeric readback52/53 covers unchanged normal reward inputs. Its blank-sub-AO-recycle assertion is superseded by these explicit own-AO maps; current hashes, text and recycle delta verified here. No code compilation/runtime/resource acceptance claimed.'}
 (d/'最终源文件导表核对.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(key,commit['commit'],len(changed),'clean; all hashes/export match; rules16 passed')
