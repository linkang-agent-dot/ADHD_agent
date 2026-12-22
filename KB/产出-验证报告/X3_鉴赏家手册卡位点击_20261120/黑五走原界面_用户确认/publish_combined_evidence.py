import json,sys
from datetime import datetime
from pathlib import Path
import runtime_session3 as rs
R=Path(__file__).parent;D=rs.ROOT
sys.path.insert(0,str(R.parent))
from mr_ops import request
review=json.loads((D/'runtime-review.json').read_text(encoding='utf-8'));receipt=json.loads((D/'最终还原回执.json').read_text(encoding='utf-8'));assert review['passed'] and not review['visual_review_pending'] and all(receipt['checks'].values())
text=f'''按leader15:03最终组合授权，新连续实机已覆盖完整a/b/c/d：

- 海域→常驻1081001→原UICardBook→卡11231001。
- 海域内切黑五1081002→仍原主书架（六章、标题单行、章节牌可读）→原UICardBook首卡11232601/第二卡11232602→真实翻页全部六章11071017～11071022→末章首卡11233101。
- 黑五原卡包页实际列表含230012且不混入常驻230003；原回收页配置币230015，仅浏览不交易。
- 独立入口：准备黑五组168活动中心后，原生点击106113集卡册页签→Festival→实际点章→手册；普通/黑金页的首卡和第二卡均可打开正确详情。不宣称测试了HUD组入口。
- 切回常驻后，经历独立节日入口再从玩家信息海域按钮重进，仍原主书架1081001。

QA32693本次卡牌数量均为0；原详情显示未拥有态加号，详情卡名与ID正确。没有伪造已拥有立绘，本轮不覆盖已拥有卡的表现；未购买、领奖、回收或发许愿。

同一条连续GameView实录{review['duration']}秒，原生采集{review['source_frames']}帧、实测{review['source_fps']:.2f}fps；输出视频30fps不等于采集帧率。{review['screens']}张1080×1920步骤原图、接触表已逐页看过，视频全段解码exit0，新Editor编译无CS错误。

MP4：{review['video']}
接触表：{D.as_posix()}/接触表_完整实机.png
步骤：{D.as_posix()}/steps-raw.json
还原回执：{D.as_posix()}/最终还原回执.json

临时主仓6个登记文件与对应MR最终源文本逐一相等（四代码来自入口MR，手册C#/prefab来自!5944；主仓原先已无旧3行）。结束6文件/HEAD/index/status逐字节恢复，原MVID93900a16重新加载、helper不存在、偏好/GameBoot全一致、录屏回调移除，owner=leader。旧27秒中断片保留历史，本片替代其验收限制。未合任何MR、未发DLC。
'''
results=[]
for iid in [5953,5954]:
    m=request('GET',f'/projects/2859/merge_requests/{iid}');expected='c24fd61b3bbd3f6b9362662112458d5763386f68' if iid==5953 else '86482982f7dbfb9934203508e90cc29006ef80c9';assert m['sha']==expected
    desc='''玩家从海域藏品进入后，主动选黑五仍会被分流到节日新界面。本次让这条路径继续使用原主书架和原UICardBook详情，保留真实黑五册组数据；独立活动入口维持Festival→手册。

净改动仅4个C#：UIPlayerInfo传海域上下文；UICardBookEntrance保留原页并同步选册/回收币；CardGroupItem把上下文传到UICardBook，原章节详情沿用普通展示背景。上下文默认false，未按黑五ID特判；标题按实际字体宽度在原框单行适配。手册C#/prefab不进入口MR；17行资源绑定与master旧3行删除只在!5944原子生效，df对应!5941。

当前两分支冻结全量编译均exit0、0错误：master c24fd61b3bbd3f6b9362662112458d5763386f68（master-v2/tree a80a6ed）；df 86482982f7dbfb9934203508e90cc29006ef80c9（df-v3/tree2668c55）。日志在D:/SeaEntryOriginal_20261120。正常hooks push并核远端SHA一致。用户亲自实测回复“OK”，master交zhangli，df交leader；本窗口不合并、不发DLC。

## 最终组合连续实机与还原

'''+text
    body={'description':desc}
    if m['state']=='opened' and m['draft']:body['title']=m['title'].removeprefix('Draft: ').removeprefix('WIP: ')
    updated=request('PUT',f'/projects/2859/merge_requests/{iid}',body);note=request('POST',f'/projects/2859/merge_requests/{iid}/notes',{'body':text})
    results.append({'iid':iid,'sha':updated['sha'],'state':updated['state'],'draft':updated['draft'],'note_id':note['id'],'url':updated['web_url']})
    (R/('mr-master.json' if iid==5953 else 'mr-df.json')).write_text(json.dumps(updated,ensure_ascii=False,indent=2),encoding='utf-8')
rs.save('combined-mr-evidence.json',results)
header='# 最新：组合最终态完整实机与逐字节还原\n\n'+text+'\n\n---\n\n'
for path in [R/'README.md',Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md')]:
    path.write_text(header+path.read_text(encoding='utf-8'),encoding='utf-8')
print(json.dumps(results,ensure_ascii=False))
