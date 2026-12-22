"""把旧 16 支按「旧号->新号」一次性复制到 payload/（新目录，不在原目录改名，防 104006->104007 互相覆盖）。旧遮罩(810x1080)只复制到 mask_old/ 作草稿参考。"""
import shutil,json,hashlib
from pathlib import Path
R=Path(__file__).parent;P=R/'payload';P.mkdir(exist_ok=True);MO=R/'mask_old';MO.mkdir(exist_ok=True)
F=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_FINAL_圣诞双至尊资源整理')
MAP={'101707':'101707','101708':'101708','101709':'101709','104006':'104007','104007':'104008','104008':'104009'}
log=[]
for d in [F/'01_赛米拉_圣夜狂猎女王/06_俱乐部基础动作_1620x1080',F/'02_爱莉希雅_永冬女神/06_俱乐部基础动作_1620x1080']:
    for f in sorted(d.iterdir()):
        hero,old=f.name.split('_')[0],f.name.split('_')[1];new=MAP[old];nn=f.name.replace(f'_{old}_',f'_{new}_',1)
        dst=(P if f.suffix=='.mp4' else MO)/nn
        assert not dst.exists() or hashlib.md5(dst.read_bytes()).digest()==hashlib.md5(f.read_bytes()).digest(), dst
        shutil.copy2(f,dst);log.append({'src':str(f),'dst':str(dst),'old_skin':old,'new_skin':new})
(R/'copy_log.json').write_text(json.dumps(log,ensure_ascii=False,indent=1),encoding='utf-8');print(len(log))
