from helper import *
from PIL import Image
o=t.parent/'T0046'
for k in ['A1','A9','A11']:
 p=next((t.parent/'T0024/shots').glob(k+'_*.png'))
 im=Image.open(p);im.thumbnail((345,650));im.save(o/(k+'.png'))
 if k!='A1':(o/'返工'/('页签_原巡检'+p.name)).write_bytes(p.read_bytes())
