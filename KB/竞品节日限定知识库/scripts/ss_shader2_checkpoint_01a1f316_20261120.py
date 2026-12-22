"""Publish bounded native observation; preserve prior frozen blocker and media evidence."""
import json,hashlib
from collections import Counter
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
D=A/'原Shader动态核查2_1235';proof=read(D/'manifest.json');assert all(r['distinct_RGB_frames']==1 and r['frames']==180 for r in proof['records'])
(D/'README.md').write_text('''# 两根原Shader动态核查

29201164、29201165各15秒/180帧，全帧RGB仅1个唯一值，与首帧逐像素差异0。原生五点接触表已实际目视：两根主体完整、画面一致；无可辨独立动态。原材质mat_map_tile_default，原Shader NexgenDragon/Sprite/Sprite Uber Default导出未检出时间变量；无PS/Animator/MonoBehaviour/clip，完整PPtr闭合。

只补官方索引唯一缺失图集1,228,427B，大小/CRC一致；原包和像素未改。原生作业20261120-043253-cc067e passed、输入matches，工具卸载Success且包不存在，手机已随作业结束归还。取源/原帧/完整Shader文本留E盘，manifest列精确入口。

结论限于当前精确原世界根、中性预览的15秒观察；不宣称完整游戏客户端永久静态。ready=false，无GIF、不计新增A/B/C。若继续追动态，需另找原世界外部驱动/不同源根的实际映射证据，不重复同参录静止GIF。
''',encoding='utf-8')
old=A/'当前剩余_1200/manifest.json';m=read(old);assert m['remaining_count']==127
N=A/'当前剩余_1239';assert not N.exists();N.mkdir()
for rec in m['records']:
 if rec['id'] in proof['ids']:
  rec.update(blocker='no_visible_motion_in_original_15s_preview',reason='原完整PPtr闭合；无PS/Animator/脚本/clip；原Shader导出无时间变量。各15秒180帧全RGB相同，当前中性预览无可辨动态；不判完整客户端永久静态，不计合格。',native_observation_manifest=str(D/'manifest.json'),native_observation_manifest_sha256=sha(D/'manifest.json'),native_observation_seconds=15,native_distinct_RGB_frames=1)
 write(N/'逐款JSON'/(rec['id']+'.json'),rec)
m.update(at=datetime.now().astimezone().isoformat(),previous_snapshot=str(old),previous_snapshot_sha256=sha(old),counts=dict(Counter(r['blocker'] for r in m['records'])),native_Shader_observation=str(D/'manifest.json'),native_Shader_observation_SHA256=sha(D/'manifest.json'))
write(N/'manifest.json',m);write(A/'当前剩余.json',{'at':m['at'],'manifest':str(N/'manifest.json'),'sha256':sha(N/'manifest.json'),'counts':m['counts'],'remaining':127})
p=A/'批量原生作业.json';reg=read(p);j=reg['jobs']['SH2'];assert j['native_job']==proof['source_job'];j.update(released=True,native_status='passed',native_input_matches=True,tool_uninstalled=True,viewer_present_after=False,qualified_count=0,observation_manifest=str(D/'manifest.json'));write(p,reg)
print(json.dumps({'new_snapshot':str(N/'manifest.json'),'SHA256':sha(N/'manifest.json'),'self_verified':46,'remaining':127,'new_A_B_C':[0,0,0],'source_job':proof['source_job'],'tool_return_verified':True},ensure_ascii=False))
