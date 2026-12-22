"""Export exact source controller trees to a new immutable folder, reusing original PPtr traversal."""
import argparse
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--pairs',required=True,help='group:id,group:id');ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();assert not a.out.exists();pairs=[tuple(s.split(':')) for s in a.pairs.split(',')];assert all(len(p)==2 and p[0].isdigit() and p[1].isdigit() for p in pairs)
p=Path(__file__).with_name('ss_original_controller_audit_01a1f316_20261120.py');code=p.read_text(encoding='utf-8-sig');old="out=E/'时钟分析/原控制器'";assert code.count(old)==1;code=code.replace(old,'out='+repr(a.out).replace('WindowsPath','Path'));old="[('002','29201638'),('004','29201472')]";assert code.count(old)==1;code=code.replace(old,repr(pairs));exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
