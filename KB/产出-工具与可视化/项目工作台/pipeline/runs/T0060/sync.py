from work import *
def g(*args):return wg('-c','filter.lfs.process=','-c','filter.lfs.clean=','-c','filter.lfs.smudge=','-c','filter.lfs.required=false',*args)
print(g('status','--short'))
assert g('rev-parse','HEAD').startswith(b'1aefb40b')
for f in paths:
 data=g('show','6374ca81:'+f)
 old=g('show','HEAD:'+f) if f in (D,P) else b''
 if old: assert old==g('show','6374ca81^:'+f)
 dest=wt/f
 if dest.exists():assert dest.read_bytes().replace(b'\r\n',b'\n') in [old,data,b'']
 dest.write_bytes(data)
 g('update-index','--add','--cacheinfo','100644',g('rev-parse','6374ca81:'+f).decode().strip(),f)
assert set(g('diff','--cached','--name-only').decode().splitlines())==set(paths)
print(g('diff','--cached','--stat').decode())
g('commit','-m','X3NEW-补齐家具套装预览40的Display、Path与原图资源')
print(g('log','-1','--oneline').decode())
