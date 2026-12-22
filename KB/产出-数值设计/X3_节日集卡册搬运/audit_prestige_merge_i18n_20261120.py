"""Resolve packed-key col0 audit warnings by checking each key's actual 16-locale payload."""
from pathlib import Path
import subprocess,csv,io,json,re
w=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
out=Path(__file__).parent/'续册开发_20261120/合流_df_tip_20261120'
def read(ref):
    data=subprocess.check_output(['git','-C',str(w),'show',ref+':gdconfig/tsv/i18n/Text__Text.tsv']).decode('utf-8')
    rows=list(csv.reader(io.StringIO(data),delimiter='\t'));assert rows[0][3:19]==['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
    result={}
    for row in rows[1:]:
        if not row or not row[0]:continue
        for key in row[0].split('|'):result[key]=tuple((row+['']*19)[3:19])
    return result
base=read('c9f29fb577bb39ccaa5570e15187ce86cdddbcb5');ours=read('9453421d6875ab745b6e907c66df11cf15b10a39');target=read('a176f65a7e757c2acc59253c0553190a7f8fa181');merged=read('eeda3e7b5b99e36d107da6220be99854068daa3d')
target_lost=[k for k,v in target.items() if merged.get(k)!=v]
our_changes={k:v for k,v in ours.items() if base.get(k)!=v}
our_lost=[k for k,v in our_changes.items() if merged.get(k)!=v]
assert not target_lost,target_lost[:20]
assert not our_lost,our_lost[:20]
assert len(our_changes)==4 and all(k.startswith('TXT_CardBook_Prestige_') for k in our_changes)
log=Path(r'D:\X3Export\cardbook-prestige-20261120\merge-tip-value.log').read_text(encoding='utf-8')
warnings=re.findall(r'\[FES\] id=(\S+) col0:',log)
assert len(warnings)==12
assert all(k in merged and merged[k]==target[k] for k in warnings)
result={'merge':'eeda3e7b5b99e36d107da6220be99854068daa3d','target_keys_checked':len(target),'languages_per_key':16,'target_payload_losses':target_lost,
 'ours_changed_keys_preserved':list(our_changes),'ours_changed_payload_losses':our_lost,'valueaudit_col0_warnings':warnings,
 'conclusion':'12 warnings are packed-key grouping differences only; every target translation payload and all 4 Prestige keys preserved. No business text rollback.'}
(out/'i18n值级12项判定.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
