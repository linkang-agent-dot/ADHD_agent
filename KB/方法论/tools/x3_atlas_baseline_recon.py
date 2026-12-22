"""按基线 sha256 重建被 Unity 图集自动维护改写过的 .spriteatlas（原文没备份、只记了 SHA 时的补救）。
做法：packables / packedSpriteRenderDataKeys / m_PackedSprites / m_PackedSpriteNamesToIndex 四段，每段分别取 HEAD 版或当前版，共 16 种组合逐一算 sha256。
2026-12-01 圣诞第1包：P8/P9 命中「HEAD packables + 当前三段」。打包顺序被打乱的小页（<=9 项）要全排列，见会话脚本 recon.py 的思路。
用法：cd C:/x3-project && python x3_atlas_baseline_recon.py <baseline_sha.txt(sha256sum 格式)> P8 P9 ...；命中写 <baseline_sha.txt>.<页>.recon
☠ 正解是开工前把脏文件原文 cp 一份，别只记 SHA。"""
import hashlib, itertools, subprocess, sys
REPO="C:/x3-project"; SECS=['packables','packedSpriteRenderDataKeys','m_PackedSprites','m_PackedSpriteNamesToIndex']
base={}
for l in open(sys.argv[1],encoding='utf-8'):
    h,p=l.strip().split(' *',1); base[p]=h
def split(text):
    lines=text.split('\n'); out=[]; cur=None; buf=None
    for l in lines:
        s=l.strip()
        if buf is not None and s.startswith('- ') and l.startswith(ind):
            buf.append(l); continue
        if buf is not None: out.append((cur,buf)); buf=None
        name=s[:-1] if s.endswith(':') else None
        out.append(l)
        if name in SECS:
            cur=name; buf=[]; ind=l[:len(l)-len(l.lstrip())]
    if buf is not None: out.append((cur,buf))
    return out
for page in sys.argv[2:]:
    p=f"client/Assets/Res/UI/Spirits/ItemIcons/AtlasItmeIcons_{page}.spriteatlas"
    cur=open(f"{REPO}/{p}",encoding='utf-8',newline='').read()
    head=subprocess.run(["git","-C",REPO,"show",f"HEAD:{p}"],capture_output=True).stdout.decode('utf-8')
    nl='\r\n' if '\r\n' in cur else '\n'
    H=split(head.replace('\r\n','\n')); C=split(cur.replace('\r\n','\n'))
    hs={x[0]:x[1] for x in H if isinstance(x,tuple)}; cs={x[0]:x[1] for x in C if isinstance(x,tuple)}
    ok=False
    for combo in itertools.product([0,1],repeat=4):
        pick={s:(hs[s] if c==0 else cs[s]) for s,c in zip(SECS,combo)}
        for skel in (H,C):
            lines=[]
            for x in skel:
                if isinstance(x,tuple): lines+=pick[x[0]]
                else: lines.append(x)
            for eol in (nl,'\n','\r\n'):
                t=eol.join(lines).encode()
                if hashlib.sha256(t).hexdigest()==base[p]:
                    open(f"{sys.argv[1]}.{page}.recon","wb").write(t); print(page,"FOUND combo",combo); ok=True; break
            if ok: break
        if ok: break
    if not ok: print(page,"not found")
