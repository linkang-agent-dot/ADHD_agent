import sys,io,hashlib,re
sys.path.insert(0, sys.argv[1]); import i18n_bytes as ib
src_dir, dst_dir, md5f = sys.argv[2], sys.argv[3], sys.argv[4]
keys=sys.argv[5].split(',')
def vint(n):
    o=bytearray()
    while True:
        b=n&0x7f; n>>=7
        if n: o.append(b|0x80)
        else: o.append(b); return bytes(o)
def entry(k,v):
    kb=k.encode('utf-8'); inner=b'\x0a'+vint(len(kb))+kb+b'\x12'+vint(len(v))+v
    return b'\x0a'+vint(len(inner))+inner
md5=io.open(md5f,encoding='utf-8',newline='').read()
for lang in ['cn','zh']:
    src=dict(ib.parse(open(f'{src_dir}/{lang}.bytes','rb').read()))
    dp=f'{dst_dir}/{lang}.bytes'; d=open(dp,'rb').read(); dk=dict(ib.parse(d))
    assert not any(k in dk for k in keys)
    add=b''.join(entry(k,src[k]) for k in keys)
    nd=d+add; ents=ib.parse(nd); assert len(ents)==len(dk)+len(keys)
    open(dp,'wb').write(nd)
    h=hashlib.md5(nd).hexdigest()
    md5,n=re.subn(rf'(i18n/{lang}\.bytes : )[0-9a-f]{{32}}', r'\g<1>'+h, md5); assert n==1
    print(lang,'appended',len(keys),'entries; new md5',h)
io.open(md5f,'w',encoding='utf-8',newline='').write(md5)
