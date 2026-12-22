import json,sys
from datetime import datetime
from pathlib import Path
R=Path(__file__).parent;D=Path('D:/SeaCombinedRuntime_20261120_1555');sys.path.insert(0,str(R.parent))
from mr_ops import request
states=json.loads((R/'handoff-mr-status.json').read_text(encoding='utf-8'));df=next(m for m in states if m['iid']==5954);assert df['sha']=='86482982f7dbfb9934203508e90cc29006ef80c9' and df['latest_ai']['id']==903872 and '✅ 无问题' in df['latest_ai']['summary']
replacements={
'df !5954/!5941为正式审查，!5954新版机器人已重触发，暂不拿旧报告作新版本结论。':'df !5954/!5941为正式审查；!5954新版pf-robot note903872已返回“✅ 无问题”，待leader处理。',
'df入口!5954已转正式审查并于16:13 close/reopen重触发新版机器人；旧13:56报告不能替代最新4文件审查，以handoff-mr-status.json后续回读为准。':'df入口!5954已转正式审查，新版pf-robot note903872于16:15实际返回“✅ 无问题”；与旧13:56报告分开核对，待leader处理。',
'df!5954/8648298与!5941待leader审，5954新版AI重触发，不能认旧报告。':'df!5954/8648298新版AI note903872无问题，与!5941均交leader处理。'
}
for path in [R/'README.md',R/'FINAL_接管说明.md',Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md'),Path('C:/ADHD_agent/CodexMemory/MEMORY.md')]:
    raw=path.read_bytes();text=raw.decode('utf-8')
    for before,after in replacements.items():text=text.replace(before,after)
    assert path.read_bytes()==raw,'concurrent edit; reread before writing';path.write_bytes(text.encode('utf-8'))
review=json.loads((D/'runtime-review.json').read_text(encoding='utf-8'));receipt=json.loads((D/'最终还原回执.json').read_text(encoding='utf-8'));assert review['passed'] and not review['visual_review_pending'] and all(receipt['checks'].values())
out={'at':datetime.now().isoformat(),'mrs':states,'runtime':review,'restoration_receipt':str(D/'最终还原回执.json'),'restoration_checks':receipt['checks'],'shared_unity_handed_to':'leader','gui_finish':True,'gui_complete':True,'merges_performed_by_this_session':False,'dlc_published_by_this_session':False}
(R/'delivery-final.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
n=request('POST','/projects/2859/merge_requests/5954/notes',{'body':'新版4文件SHA 86482982f7dbfb9934203508e90cc29006ef80c9 的pf-robot审查已实际回读“✅ 无问题”，见note903872（16:15），不是旧13:56结论。75秒完整组合实机和还原证据见note903866；GUI finish/complete通过，共享Unity已还原交leader。本窗口不合并，由leader处理。'})
print(json.dumps({'df_fresh_ai_note':903872,'confirmation_note':n['id'],'final_receipt':str(R/'delivery-final.json')},ensure_ascii=False))
