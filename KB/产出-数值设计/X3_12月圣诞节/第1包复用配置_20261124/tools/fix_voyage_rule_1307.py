"""Remove only the unsupported final compass-conversion sentence, isolated to Xmas."""
import csv, io, json, subprocess
from pathlib import Path
WT=Path('D:/X3Worktrees/xmas-pkg1-reuse-20261124-b')
OUT=Path(__file__).resolve().parent.parent
assert subprocess.check_output(['git','-C',str(WT),'branch','--show-current']).decode().strip()=='feature/xmas-pkg1-reuse-df-20261124-b'
assert subprocess.check_output(['git','-C',str(WT),'rev-parse','HEAD']).decode().strip()=='16da03cb11f9328afea3b0af350b4fa9c2a497b5'
needle=chr(92)+'n5.'
f=WT/'gdconfig/tsv/RuleTips__RuleTips.tsv'
raw=f.read_bytes(); lines=raw.splitlines(keepends=True)
headers=[next(iter(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t')))]
it=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t');h=[next(it) for _ in range(6)][5]
idx=h.index('Content');hit=[i for i,line in enumerate(lines) if line.startswith(b'379241\t')];assert len(hit)==1
i=hit[0];ending=b'\r\n' if lines[i].endswith(b'\r\n') else b'\n';cols=lines[i][:-len(ending)].decode('utf-8').split('\t')
assert cols[idx].count(needle)==1 and cols[idx].endswith('5.活动结束后，未使用的罗盘将转化为资源。')
oldcn=cols[idx];cols[idx]=cols[idx].rsplit(needle,1)[0];newcn=cols[idx]
lines[i]='\t'.join(cols).encode('utf-8')+ending
f.write_bytes(b''.join(lines))
f=WT/'gdconfig/tsv/i18n/Text__Text.tsv';raw=f.read_bytes();lines=raw.splitlines(keepends=True)
key='TXT_RuleTips_Content_379241';oldkey='TXT_RuleTips_Content_15015'
hit=[i for i,line in enumerate(lines) if key in line.split(b'\t',1)[0].decode('utf-8-sig').split('|')];assert len(hit)==1
i=hit[0];ending=b'\r\n' if lines[i].endswith(b'\r\n') else b'\n';cols=lines[i][:-len(ending)].decode('utf-8').split('\t')
assert cols[0]==oldkey+'|'+key and cols[3]==oldcn and len(cols)>=19
original=cols.copy();original[0]=oldkey
fresh=cols.copy();fresh[0]=key;fresh[2]=''
removed=[]
for j in range(3,19):
    assert fresh[j].count(needle)==1,(j,fresh[j][-100:])
    removed.append(fresh[j].rsplit(needle,1)[1]);fresh[j]=fresh[j].rsplit(needle,1)[0]
assert fresh[3]==newcn
lines[i]='\t'.join(original).encode('utf-8')+ending
out=b''.join(lines);assert out.endswith(b'\n');out+='\t'.join(fresh).encode('utf-8')+ending
f.write_bytes(out)
proof={'before':'16da03cb11f9328afea3b0af350b4fa9c2a497b5','rule':'379241.Content','new_text_key':key,'old_alias_retained':oldkey,'old_value_unchanged':True,'languages_trimmed':16,'only_final_clause_removed':True,'removed_clause_cn':removed[0],'no_economic_or_recycle_config_change':True}
(OUT/'voyage_rule_fix_1307.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
print('Removed unsupported compass conversion clause for Xmas only; old 15015 retained in all16 languages.')
