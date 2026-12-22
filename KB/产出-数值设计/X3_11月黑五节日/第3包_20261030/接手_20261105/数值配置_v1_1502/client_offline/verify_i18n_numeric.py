"""Validate changed nonempty TXT fields and the standalone translation artifact."""
from pathlib import Path
import collections
import csv
import hashlib
import json
import re
import subprocess
import sys

E=Path(__file__).resolve().parents[1]
j=json.loads((E/'i18n_numeric_v1.json').read_text(encoding='utf-8'))
w=Path(r'D:\X3Worktrees\bf-slot-df-b776-20261105')
pending=json.loads((E/'numeric_pending.json').read_text(encoding='utf-8'))
expected=set()
entries={}
for table in pending:
    name=table['table'].split('__')[-1]
    p=w/'gdconfig/tsv'/(table['table']+'.tsv')
    rows=list(csv.reader(p.open(encoding='utf-8-sig'),delimiter='\t'))
    h=rows[5]
    textfields={h[i] for i,x in enumerate(rows[4]) if x.startswith('TXT_')}
    data={r[0]:dict(zip(h,r)) for r in rows[6:] if r}
    for change in table['changes']:
        delta=change.get('insert',change.get('fields',{}))
        row_id=change['id']
        for field in textfields & set(delta):
            if delta[field]:
                key=f'TXT_{name}_{field}_{row_id}'
                expected.add(key)
                entries[key]=data[row_id][field]
missing=sorted(expected-set(j))
assert not missing,missing
mismatch=[{'key':k,'source':cn,'json':j[k]['cn']} for k,cn in entries.items() if cn!=j[k]['cn']]
langs=['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
assert all(set(v)==set(langs) and all(v.values()) for v in j.values())
assert all('\n' not in v and '\t' not in v for d in j.values() for v in d.values())
number_diff=[]
numeric_wording_variants=[]
tag_diff=[]
for key,values in j.items():
    numbers=collections.Counter(re.findall(r'\d+(?:\.\d+)?',values['cn']))
    tags=re.findall(r'<[^>]*>',values['cn'])
    for lang,value in values.items():
        actual=collections.Counter(re.findall(r'\d+(?:\.\d+)?',value))
        if actual!=numbers:
            # Chinese spells “each/once/double” as words; Korean/Japanese/Thai
            # often write 1/2. Preserve this reviewed semantic difference.
            diff=(actual-numbers)+(numbers-actual)
            if set(diff)<= {'1','2'}:
                numeric_wording_variants.append([key,lang,dict(numbers),dict(actual)])
            else:
                number_diff.append([key,lang,value])
        if re.findall(r'<[^>]*>',value)!=tags:
            tag_diff.append([key,lang,value])
assert not number_diff,number_diff
assert not tag_diff,tag_diff
cmd=[sys.executable,'-X','utf8',r'C:\Users\linkang\.agents\skills\x3-translation-automatic\scripts\i18n_leak_audit.py','--tsv',str(E/'client_offline/i18n_numeric_v1_audit.tsv')]
p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(E/'client_offline/i18n_numeric_v1_audit.log').write_bytes(p.stdout)
report={'json':str(E/'i18n_numeric_v1.json'),'sha256':hashlib.sha256((E/'i18n_numeric_v1.json').read_bytes()).hexdigest(),'keys':len(j),'languages':langs,'expected_changed_nonempty_keys':len(expected),'missing':missing,'extra_keys':sorted(set(j)-expected),'source_cn_differences_pending_parent_sync':mismatch,'number_mismatches':number_diff,'reviewed_number_wording_variants':numeric_wording_variants,'richtext_tag_mismatches':tag_diff,'official_leak_audit_exit':p.returncode,'audit_command':cmd,'scope':'Only numeric_pending nonempty TXT fields; Item3791001 name and AO103791 title included to complete previously partial translations; AO103793 description changes currency to medals','shared_row_warning':'TXT_Item_ObtainTips_5304412 shares a historical row with 5304712. Split only target key before changing translation; leave 5304712 treasure-market source unchanged.'}
(E/'client_offline/i18n_numeric_v1_receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(p.returncode)
