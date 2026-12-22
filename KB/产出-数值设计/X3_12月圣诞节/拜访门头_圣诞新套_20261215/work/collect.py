from gr import *
from finish import fit
todo=['house','slab','roll']
while todo:
    for n in todo.copy():
        cut='cut'+n
        if not state(cut).exists():
            if fetch(n):submit(cut,'',[raw(n)],cut=True)
        elif fetch(cut):
            fit(n)
            todo.remove(n)
    if todo:time.sleep(16)
