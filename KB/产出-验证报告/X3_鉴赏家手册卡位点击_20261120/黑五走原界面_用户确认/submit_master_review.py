import hashlib,json,subprocess,sys
from datetime import datetime
from pathlib import Path
import runtime_session2 as rs
R=Path(__file__).parent
sys.path.insert(0,str(R.parent))
from mr_ops import request
wt=Path('D:/X3Worktrees/cardbook-sea-entry-master-20261120')
def git(*args):return subprocess.check_output(['git','-C',str(wt),*args]).decode('utf-8-sig').strip()
sha=git('rev-parse','HEAD');assert sha=='c24fd61b3bbd3f6b9362662112458d5763386f68'
assert git('ls-remote','origin','refs/heads/'+git('branch','--show-current')).split()[0]==sha
assert not git('log','origin/'+git('branch','--show-current')+'..HEAD','--oneline')
equivalence=[]
for rel in rs.FILES:
    live=rs.sr.REPO/rel;candidate=wt/rel
    same=live.read_text(encoding='utf-8-sig')==candidate.read_text(encoding='utf-8-sig');assert same,rel
    equivalence.append({'path':rel,'text_equal':same,'live_sha256':hashlib.sha256(live.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest()})
rs.save('source-equivalence.json',equivalence)
owner=json.loads(rs.sr.OWNER.read_text(encoding='utf-8'));assert owner['current_owner']==rs.sr.SID;owner['live_written']=True;rs.sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
m=request('GET','/projects/2859/merge_requests/5953');assert m['sha']==sha and m['state']=='opened'
desc=m['description'];start=desc.index('- **本版未实机');end=desc.index('\n\n独立AO106113',start)
desc=desc[:start]+'''- 共享Unity临时叠入与当前master候选一致的4个C#，重新编译并加载MVID `50a52394-80fa-4865-bf6a-66746bb9c4ea`；QA32693/3080服实机已走通海域藏品→普通原书架/原详情→原页切黑五1081002→原详情首卡11232601。标题为单行“金秋黑金鉴藏册”。
- **用户亲自实测后回复“我测了”“OK”，并明确要求“直接提MR到master吧”。据此转正式审查并交zhangli，不合并。**
- 自动连续录像在第二张卡时因未找到详情窗中断；不能将此片称为完整回归通过。六章、卡包/回收和重进的自动尾段未录完，保留此限制，不以旧50秒录像代替本版证据。当前27秒片及原始结果：`D:/SeaOriginalRuntime_20261120_1524/海域藏品选黑五_原界面完整链_实机.mp4`、`flow-results.json`。
- 主仓临时叠加正在按备份逐字节还原，最终回执将补入MR备注；未安装到主仓，未合并、未发DLC。''' +desc[end:]
m=request('PUT','/projects/2859/merge_requests/5953',{'title':'X3NEW-海域藏品主动选黑五仍走原界面（master）','description':desc,'assignee_id':1518})
assert not m['draft'] and m['sha']==sha and m['assignee']['id']==1518
note=request('POST','/projects/2859/merge_requests/5953/notes',{'body':'用户亲自实机测后确认“OK”，最新要求直接提master。已将本MR转正式审查并交zhangli，当前commit c24fd61b3bbd3f6b9362662112458d5763386f68，4文件同版实机加载已核对；没有合并。自动录像仅覆盖到黑五首卡，第二卡处窗口缺失中断，不宣称完整自动尾段通过。共享Unity正在还原，稍后补回执。'})
(R/'mr-master.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');(R/'mr-master.md').write_text(desc,encoding='utf-8')
rs.save('master-review-submitted.json',{'url':m['web_url'],'sha':sha,'draft':m['draft'],'state':m['state'],'assignee':m['assignee']['username'],'note_id':note['id'],'user_manual_acceptance':'我测了 / OK / 直接提MR到master吧 gkd','automatic_recording':'partial, not complete pass','at':datetime.now().isoformat()})
print(json.dumps({'url':m['web_url'],'draft':m['draft'],'assignee':m['assignee']['username'],'sha':sha},ensure_ascii=False))
