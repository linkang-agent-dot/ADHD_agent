from cl import *
sets=['6422d829966','a0f02dd8e0a','51d0725da41','840347e6f51','59d4e438267','15d51f293b2','8b1073e9fde','9c74363023f','7501aa47252','e589901f53c','803d3061e67','936b9d8f8df','af1c52f613c','b2b0adf8697','2d71bceda2a','9bafb99eab9','117f74af405','40298521831','7b0e87e75a3','a70674a0745','37b80ddd537','01847caa108']
for a in sets:
 ps=git('diff','--name-only',a+'^',a).decode().splitlines()
 print(a,','.join(p.split('/')[-1] for p in ps if p.endswith(('.cs','.tsv')) and not p.startswith('server/')),sum(p.endswith('.mp4') for p in ps))
