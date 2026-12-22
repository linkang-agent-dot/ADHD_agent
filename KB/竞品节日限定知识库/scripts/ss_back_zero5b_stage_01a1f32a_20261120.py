"""Last five retained zero-script roots, same source/R10 pipeline as first five."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_zero5a_stage_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
changes={"out=E/'原生输入/ss_back_zero5a_r10'":"out=E/'原生输入/ss_back_zero5b_r10'","ids=['29200964','29201135','29201279','29201283','29201335']":"ids=['29201338','29201363','29201368','29201378','29201517']",'First five':'Last five','first five':'last five'}
for old,new in changes.items():
 assert old in s,old;s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
