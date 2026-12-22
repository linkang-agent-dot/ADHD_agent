from objects import *
import uuid
w=Path('C:/x3p-wt-video-final1217')
r=w/'client/Assets'
src='Res/UI/Spirits/ActvGuildRegatta/img_regatta_ti_exp.png'
dest='Res/UI/Spirits/XmasCannon/XmasCannon_GunnerExperience.png'
orig=b'b0a0e57e7524477f9af72059c0e4430a'
guid=uuid.uuid4().hex.encode()
def change(p,a,b):
 s=p.read_bytes()
 assert s.count(a)==1
 p.write_bytes(s.replace(a,b))
assert not (r/dest).exists()
for suffix in ('','.meta'):
 (r/(dest+suffix)).write_bytes((r/(src+suffix)).read_bytes())
change(r/(dest+'.meta'),orig,guid)
change(r/'Res/UI/Prefab/XmasCannon/UIXmasCannon.prefab',orig,guid)
change(r/'GameMainLogicEditor/XmasCannon/XmasCannonLayout.json',src.encode(),dest.encode())
sp.run(['git','-C',str(w),'add','--sparse','--','client/Assets/'+dest,'client/Assets/'+dest+'.meta','client/Assets/Res/UI/Prefab/XmasCannon/UIXmasCannon.prefab','client/Assets/GameMainLogicEditor/XmasCannon/XmasCannonLayout.json'],check=True)
ref=sp.check_output(['git','-C',str(w),'write-tree']).decode().strip()
t=tree(ref)
assert t['Assets/'+src]==t['Assets/'+dest]
print(ref,flush=True)

