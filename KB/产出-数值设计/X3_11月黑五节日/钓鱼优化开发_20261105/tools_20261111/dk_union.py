import sys,io,re
for p in sys.argv[1:]:
    raw=io.open(p,'rb').read(); nl=b'\r\n' if b'\r\n' in raw else b'\n'
    L=raw.split(nl); out=[]; i=0; n=0
    while i<len(L):
        if L[i].startswith(b'<<<<<<<'):
            s=i; m=next(j for j in range(i,len(L)) if L[j].startswith(b'=======')); e=next(j for j in range(m,len(L)) if L[j].startswith(b'>>>>>>>'))
            ours=L[s+1:m]; theirs=L[m+1:e]; nxt=L[e+1]
            # each side's last entry may be missing its trailing line(s) shared after the marker
            def complete(b): return b[-1].strip().startswith(b'exportCode')
            assert nxt.strip().startswith(b'exportCode'), (p,nxt)
            assert not complete(ours) and not complete(theirs), p
            out+=theirs+[nxt]+ours; n+=1; i=e+1; continue
        out.append(L[i]); i+=1
    io.open(p,'wb').write(nl.join(out))
    txt=nl.join(out)
    keys=re.findall(rb'^  - key: (\S+)',txt,re.M)
    dup=[k for k in set(keys) if keys.count(k)>1]
    print(p.split('/')[-1],'hunks',n,'keys',len(keys),'dup',dup,'markers',txt.count(b'<<<<<<<')+txt.count(b'>>>>>>>'))
