from objects import *
from df_scan import scan
w=Path('C:/x3p-wt-video-final1217')
p=w/'client/Assets/Res/UI/Spirits/XmasCannon/XmasCannon_GunnerExperience.png.meta'
p.write_bytes(re.sub(rb' +(?=\r?$)',b'',p.read_bytes(),flags=re.M))
sp.run(['git','-C',str(w),'add','--sparse',str(p)],check=True)
sp.run(['git','-C',str(w),'diff','--cached','--check'],check=True)
ref=sp.check_output(['git','-C',str(w),'write-tree']).decode().strip()
print(ref,flush=True)
exec(Path('check_video.py').read_text(encoding='utf-8-sig').replace('x3p-wt-df-video-1217','x3p-wt-video-final1217').replace('d989dc06b6278ddddb6dd284df319c7bdf278ed7','c30633912af27a0c437cc1799062a21e28f0f254'))
v=scan(ref,Path('fix-result/final'))
print(v['videoRefs'],[x for x in v['videos'] if 'XmasCannon' in x[0] or 'MonsterMonopoly' in x[0]])
assert v['videoRefs']==0
assert not any('XmasCannon' in l or 'MonsterMonopoly' in l for l in Path('fix-result/final/静态引用候选.csv').read_text(encoding='utf8').splitlines())
print('PASS')

