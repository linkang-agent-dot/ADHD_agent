from cl import *
sets=['6422d829966','a0f02dd8e0a','51d0725da41','840347e6f51','59d4e438267','15d51f293b2','8b1073e9fde','9c74363023f','7501aa47252','e589901f53c','803d3061e67','936b9d8f8df','af1c52f613c','b2b0adf8697','2d71bceda2a','9bafb99eab9','117f74af405','40298521831','7b0e87e75a3','a70674a0745','37b80ddd537','01847caa108']

def changed(a):
 return set(git('diff','--name-only','--no-renames',a+'^',a,'--','client').decode().splitlines())
pure=set().union(*(changed(x) for x in sets[:16]))
fish=set().union(*(changed(x) for x in sets[16:]))
if __name__=='__main__':
 for pool in [pure,fish]:
  print(len(pool))
  print(collections.Counter('/'.join(p.split('/')[:5]) for p in pool if '/ProtoGen/' not in p and not p.endswith('.meta')))
  print([p.split('/')[-1] for p in pool if p.endswith('.asset')])
 for x in ['af1c52f613c','117f74af405','40298521831']:
  print(x,[p for p in changed(x) if p.endswith('.mp4')][:6])
