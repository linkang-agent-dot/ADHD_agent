from base import *
import time
for i in range(180):
 if all((d/(x+'.exit')).exists() for x in ['client','export','green']):break
 time.sleep(4)
for name in ['publish','mr']:
 with (d/(name+'.txt')).open('wb') as out:
  sp.check_call([sys.executable,'-X','utf8','-u',d/(name+'.py')],stdout=out,stderr=sp.STDOUT)
