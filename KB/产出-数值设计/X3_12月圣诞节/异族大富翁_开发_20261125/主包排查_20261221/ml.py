from masterlib import *
t=json.load(open('mastertree.json'))
def more(ps):
 fs={p:t[p] for p in ps if p in t}
 get(fs.values())
 local('sparse-checkout','add','--stdin',inp=''.join('/'+p+'\n' for p in fs).encode())

