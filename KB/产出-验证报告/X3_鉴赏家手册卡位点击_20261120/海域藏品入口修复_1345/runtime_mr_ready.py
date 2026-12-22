import json,re,sys
from pathlib import Path
CASE=Path(__file__).parent
sys.path.insert(0,str(CASE.parent))
from mr_ops import request
ROOT=Path('D:/SeaEntryRuntime_20261120_1412')
receipt=json.loads((ROOT/'最终还原回执.json').read_text(encoding='utf-8'))
assert receipt['original_mvid_loaded'] and receipt['status_exact'] and receipt['files_exact']
review=json.loads((ROOT/'runtime-review.json').read_text(encoding='utf-8'));assert review['flow_passed'] and not review['visual_review_pending']
prefix='''## 11-20真实入口连续实机通过，现场已还原

Unity2022.3.61f1c1，主仓仅临时叠本入口两处C#+手册prefab17行最终态；测试QA32693/local3080，运行MVID38868dd8-9ab5-42f1-b3ea-3f3650b969c9。两入口源文件与分支文本一致，手册资源/原逻辑与!5944最终态一致。

玩家信息实际按钮→海域藏品→原1081001大收藏家主书架→点章节→原UICardBook→首卡详情11231001通过；真实切册列表主动选1081002→Festival点章→手册，普通/黑金第1及第2张卡分别打开11232601/02；退出后再点海域藏品仍1081001。节日链按leader允许的“主动切册”入口验，没有宣称本轮实点活动中心AO106113按钮。

连续约50.4秒MP4（左游戏右说明）：D:/SeaEntryRuntime_20261120_1412/海域藏品原界面与手册点击_连续实机.mp4；15步接触表：同目录/接触表_15步.png；15张原尺寸1080x1920图：screens/。全片解码exit0，已看接触表及首/中/尾，原生捕获约6fps，输出30fps，非截图拼片。QA所有被点卡Num0，未拥有态不伪造；未支付/领奖/发许愿。

4文件逐字节还原，HEAD/index/status一致；PlayFalse/场景无脏/原MVID93900a16-a8b0-4882-9c71-d849a79f0c8a/测试helper消失，偏好与Boot还原；共享JSON current_owner=leader。回执同目录/最终还原回执.json。GUI inspect/finish/complete已通过。按13:47“实机过再去Draft”恢复审查；leader/用户先看视频，本窗口不合任何MR、不发布DLC。

---
'''
out=[]
for iid,sha in [(5953,'1629490afc1621c362de115ba27eee5c06dfd72d'),(5954,'ee59aedd4b0c7d733533634e1128cf589a4e1be9')]:
    m=request('GET',f'/projects/2859/merge_requests/{iid}');assert m['state']=='opened' and m['sha']==sha
    desc=re.sub(r'^- \*\*未实机\*\*.*\n','- 原离线提交阶段未实机的说明已由上方本轮连续实机证据覆盖。\n',m['description'],flags=re.M)
    if not desc.startswith('## 11-20真实入口连续实机通过'):desc=prefix+desc
    m=request('PUT',f'/projects/2859/merge_requests/{iid}',{'title':m['title'].removeprefix('Draft: '),'description':desc})
    assert not m['draft'] and m['sha']==sha
    out.append({'iid':iid,'draft':m['draft'],'sha':m['sha'],'state':m['state'],'url':m['web_url']})
(CASE/'MR实机后恢复审查.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
