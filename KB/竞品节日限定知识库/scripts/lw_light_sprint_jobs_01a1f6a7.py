"""Use proven own jobs driver on next10 inputs; no old three-sample register edits."""
from pathlib import Path
import sys,os,shutil
p=Path(__file__).with_name('lw_light_jobs_01a1f6a7.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace("E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120')","E=Path("+repr(os.environ.get('LW_LIGHT_BATCH_ROOT','E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第一10'))+")")
s=s.replace("choices=['16166','16216','16054']","choices=read(E/'sample_stage.json')['ids']").replace('LW角色光照样本','LW角色V28已批批量').replace('仅原LW三款V28光照对照','已批准修法的LW原资源同机位同帧重渲').replace("'lw-light-01a1f6a7-'","'lw-light-sprint1-01a1f6a7-'+datetime.now().strftime('%Y%m%d%H%M%S%f')+'-'")
anchor="if a.mode=='submit':"
s=s.replace(anchor,anchor+"\n    assert read(R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356/状态.json')['LW_color_approval']['status']=='approved'")
s=s.replace(anchor,anchor+"\n    assert E.drive.lower()=='d:', 'Latest14:25: all new native jobs/output must be on D, no new E writes'\n    assert shutil.disk_usage(E).free>5*2**30, 'Keep D above5GiB before new lease/submission'")
exec(compile(s,str(p),'exec'))
