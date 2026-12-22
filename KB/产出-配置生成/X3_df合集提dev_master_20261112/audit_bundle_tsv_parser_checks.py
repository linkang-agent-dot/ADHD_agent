"""Adversarial parser checks. No project read/write."""
import csv,io,json
from pathlib import Path
from audit_bundle_tsv import snapshot,unpack
prefix='a\nb\nc\nd\n'
s=snapshot((prefix+'K1|K2\tAI\t\tfirst\nK1\tAI\t\tlast\t\n').encode(),True)
assert unpack(s['rows']['K1'])[2]=='last'
assert unpack(s['rows']['K2'])[2]=='first'
assert s['duplicates']=={'K1':1}
x=snapshot((prefix+'K\tAI\t\tv\t\t\n').encode(),True)
y=snapshot((prefix+'K\tAI\t\tv\n').encode(),True)
assert x['rows']==y['rows']
x=snapshot((prefix+'K\tAI\t\t'+'\t'.join(['v']*16)+'\tPROOF\n').encode(),True)
assert unpack(x['rows']['K'])[-1]=='PROOF'
buf=io.StringIO(newline='');buf.write(prefix);csv.writer(buf,delimiter='\t',lineterminator='\n').writerow(['K','AI','','line1\nline2'])
x=snapshot(buf.getvalue().encode(),True)
assert unpack(x['rows']['K'])[2]=='line1\nline2'
result={'status':'PASS','assertions':6,'cases':['pipe key expansion','last-row effective value','duplicate count','terminal empty padding','nonempty proof column','quoted multiline cell']}
Path(__file__).with_name('audit_bundle_tsv_parser_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
