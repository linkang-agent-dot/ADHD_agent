import json,sys
from pathlib import Path
import runtime_session2 as rs
R=Path(__file__).parent;sys.path.insert(0,str(R.parent))
from mr_ops import request
r=json.loads((rs.ROOT/'最终还原回执.json').read_text(encoding='utf-8'));assert all(r['checks'].values())
owner=json.loads(rs.sr.OWNER.read_text(encoding='utf-8'));assert owner['current_owner']=='leader' and owner['live_written'] is False
note=request('POST','/projects/2859/merge_requests/5953/notes',{'body':'共享Unity已逐字节还原并交回leader：本次4个C#、HEAD/index/status全部与备份一致；原MVID93900a16-a8b0-4882-9c71-d849a79f0c8a已加载，测试helper不存在，Edit稳定、GameBoot/原偏好恢复、录屏回调移除。回执D:/SeaOriginalRuntime_20261120_1524/最终还原回执.json。新版pf-robot审查已实际返回“✅ 无问题”，见note903811；兼容检查与机器人报告已分开核对。MR仍交zhangli，未合并。'})
rs.save('restoration-mr-note.json',{'note_id':note['id'],'owner':'leader','receipt':str(rs.ROOT/'最终还原回执.json')});print('restored owner leader; MR note '+str(note['id']))
