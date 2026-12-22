import subprocess, csv, io, sys
sys.stdout.reconfigure(encoding='utf-8')
G=['git','-C','C:/x3-project']
refs=subprocess.run(G+['for-each-ref','--sort=-committerdate','--format=%(committerdate:short) %(refname:short)','refs/remotes/origin'],capture_output=True,text=True).stdout.split('\n')
refs=[l.split()[1] for l in refs if l and l.split()[0]>='2026-11-24' and l.split()[1]!='origin']
for r in ('origin/dev','origin/dev_festival','origin/master'):
    if r not in refs: refs.append(r)
MINE='origin/feature/monster-monopoly-df-20261125','origin/feature/monster-monopoly-config-20261125'
CHK={ # table: (col, set of ids)
 'Item__Item':(0,{'1280','1281'}),
 'Reward__Reward':(0,{str(i) for i in range(51000001,51000066)}),
 'Reward__Reward#g':(1,{str(i) for i in range(5100001,5100080)}),
 'Pack__Pack':(0,{'285101','285102','285103'}),
 'ActvOnline__ActvOnline':(0,{'151001','151002','151003','151004'}),
 'ActvOnline__ActvOnline#type':(5,{'510'}),
 'ActvOnline__ActvGroupSchedule':(0,{'15101','15102'}),
 'ActvExchange__ActvExchange':(1,{'151003','151004'}),
 'ActvExchange__ActvExchange#id':(0,{str(c*100+n) for c in (151003,151004) for n in range(14)}),
 'ActvMonsterMonopolyCfg__ActvMonsterMonopolyCfg':(0,{'51001','51002'}),
 'ActvMonsterMonopolyOtherReward__ActvMonsterMonopolyOtherReward':(0,{str(i) for i in range(5101,5111)}),
}
blobs={}
hits=[]
for ref in refs:
    for key,(col,ids) in CHK.items():
        t=key.split('#')[0]
        b=subprocess.run(G+['rev-parse',f'{ref}:gdconfig/tsv/{t}.tsv'],capture_output=True,text=True).stdout.strip()
        if not b: continue
        k=(b,key)
        if k not in blobs:
            raw=subprocess.run(G+['cat-file','-p',b],capture_output=True).stdout.decode('utf-8','replace')
            found=set()
            for row in csv.reader(io.StringIO(raw),delimiter='\t'):
                if len(row)>col and row[col] in ids: found.add(row[col])
            if key=='ActvOnline__ActvOnline#type': pass
            blobs[k]=found
        if blobs[k]:
            hits.append((ref,key,sorted(blobs[k])[:6]))
print(len(refs),'refs checked')
for h in hits: print(h)
