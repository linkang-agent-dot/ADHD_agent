import sys,json,csv,io,subprocess
from pathlib import Path
from query import git,ROOT
sys.stdout.reconfigure(encoding='utf-8')
out={}
for label,when in [('start','2026-11-13T00:00:00Z'),('end','2026-11-23T00:00:00Z')]:
    ref=subprocess.run(['git','-C',r'C:\x3-project','rev-list','-1','--before='+when,'origin/master'],capture_output=True,text=True,encoding='utf-8',errors='replace',check=True).stdout.strip()
    out[label]={'ref':ref}
    for name,col,ids in [('ActvOnline__ActvOnline',0,{'101047'}),('ActvCrafting__ActvCrafting',0,{'1521'}),('Rank__RankCfg',0,{'2034','2035'})]:
        rows=list(csv.reader(io.StringIO(git('gdconfig/tsv/'+name+'.tsv',ref)),delimiter='\t'))
        out[label][name]=[r for r in rows if len(r)>col and r[col] in ids]
(ROOT/'source_versions.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
rewards=list(csv.reader(io.StringIO((ROOT/'Reward__Reward.tsv').read_text(encoding='utf-8')),delimiter='\t'))
rg={r[1] for r in rewards if len(r)>4 and r[2]=='1' and r[3]=='1242'}
packs=list(csv.reader(io.StringIO((ROOT/'Pack__Pack.tsv').read_text(encoding='utf-8')),delimiter='\t'))
matched=[dict(id=r[0],name=r[1],reward=r[13]) for r in packs if len(r)>13 and r[13] in rg]
(ROOT/'key_pack_candidates.json').write_text(json.dumps(matched,ensure_ascii=False,indent=2),encoding='utf-8')
print('KEY PACKS',json.dumps(matched,ensure_ascii=False))
