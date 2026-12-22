from resources import *
for t,r in zip(targets,refs):
 w=wt(t)
 old=git('show',r+':'+club)
 cur=(w/club).read_bytes().replace(b'\r\n',b'\n')
 assert old==cur.replace(b'            [101711] = new Vector4(0.075f, 0.0156f, 0.075f, 0.0225f),\n',b'')
 (w/club).write_bytes(old)
 run(w,'diff','--check')
 run(w,'diff','--shortstat')
