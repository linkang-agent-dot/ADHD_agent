import csv,hashlib,io,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent;HERE=ROOT/'补丁合并5501_5490'/'dev';WT=Path(r'D:\x3p-wt-bf-df-sync-dev-20261112')
ENV={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
def git(*a):return subprocess.check_output(['git','-C',str(WT),*a],env=ENV)
def save(name,obj):(HERE/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
assert git('branch','--show-current').decode().strip()=='feature/bf-df-sync-dev-20261112'
assert not git('diff','--name-only','--diff-filter=U').strip()
log=(HERE/'threeway_audit.log').read_text(encoding='utf-8');assert log.rstrip().endswith('BAD 0')
save('merge_audit.json',{'exit':0,'p1':git('rev-parse','HEAD').decode().strip(),'p2':git('rev-parse','MERGE_HEAD').decode().strip(),'log':str(HERE/'threeway_audit.log'),'scope':'all changed TSVs before intentional two-cell icon fixes','losses':0,'unilateral_value_losses':0})
before_hash={};audit=[]
for name,rid,field in [('ActvOnline__ActvOnline.tsv','100657','ActvIcon'),('ItemObtain__ItemObtain.tsv','101920','ObtainIcon')]:
    path=WT/'gdconfig/tsv'/name;assert path.exists();raw=path.read_bytes();(HERE/(name+'.before')).write_bytes(raw)
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));headers=rows[5];col=headers.index(field)
    matches=[r for r in rows[6:] if r and r[0]==rid];assert len(matches)==1;row=matches[0]
    old='DK_img_Activity_bf_icon_3';new='DK_img_Activity_bf_icon_1';assert row[col]==old
    source=git('show','origin/feature/bf-privskin-icon-dk-master-20261112:gdconfig/tsv/'+name)
    source_rows=list(csv.reader(io.StringIO(source.decode('utf-8-sig')),delimiter='\t'));source_row=next(r for r in source_rows[6:] if r and r[0]==rid);assert source_row[source_rows[5].index(field)]==new
    # Trace AO -> current DK, and Obtain row jump linkage before changing either cell.
    refs={h:v for h,v in zip(headers,row) if v and any(x.lower() in h.lower() for x in ['icon','item','jump','actv','content','obtain'])}
    tool=r'C:\Users\linkang\.agents\skills\x3-config-export\scripts\tsv_edit.py'
    args=[sys.executable,tool,'--repo',str(WT),'set','--file','gdconfig/tsv/'+name,'--id',rid,'--col',str(col),'--old',old,'--new',new]
    for dry in [True,False]:
        p=subprocess.run(args+(['--dry-run'] if dry else []),env=ENV,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);assert p.returncode==0,p.stdout.decode('utf-8','replace')
        (HERE/(name+('.dry.log' if dry else '.apply.log'))).write_bytes(p.stdout)
    after=path.read_bytes();a=after.splitlines(keepends=True);b=raw.splitlines(keepends=True);assert len(a)==len(b)
    differences=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y];assert len(differences)==1
    idx=differences[0];oldrow=b[idx].decode().rstrip('\r\n').split('\t');newrow=a[idx].decode().rstrip('\r\n').split('\t');assert len(oldrow)==len(newrow)
    assert [i for i,(x,y) in enumerate(zip(oldrow,newrow)) if x!=y]==[col]
    assert b[idx].replace(old.encode(),new.encode(),1)==a[idx]
    audit.append({'file':'gdconfig/tsv/'+name,'id':rid,'field':field,'column':col,'old':old,'new':new,'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(after).hexdigest(),'other_rows_bytes_unchanged':True,'other_cells_bytes_unchanged':True,'references':refs})
save('icon_cell_audit.json',audit)
print(json.dumps(audit,ensure_ascii=False),flush=True)
