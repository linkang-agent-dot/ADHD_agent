from gr import *
todo=['bg','pack','flooricon','papericon','invite']
while todo:
 for n in todo.copy():
    cut='cut_'+n
    if state(cut).exists():
        if fetch(cut):todo.remove(n)
    elif fetch(n):
        if n=='bg':todo.remove(n)
        else:submit(cut,'',[raw(n)],cut=True)
 if todo:time.sleep(18)
