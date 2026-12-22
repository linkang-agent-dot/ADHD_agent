import hashlib,json,subprocess,sys
from datetime import datetime
from pathlib import Path
R=Path(__file__).parent;S=R/'补充验收_1524';SID='01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498'
artifact_root=Path('D:/SeaCombinedRuntime_20261120_1555')
artifacts=[artifact_root/'海域原界面与独立节日手册_完整实机_交付.mp4',artifact_root/'接触表_完整实机.png',artifact_root/'最终还原回执.json']
preserved={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in artifacts}
receipt={'at':datetime.now().isoformat(),'status':'补录用户取消','authority':'leader16:42转用户18:1x：入口/手册修复已完成，补录取消，不接Unity，不动B现场','remaining_recording':'canceled by user, not executed and not marked passed','queue_canceled':True,'fourth_round_claimed':(Path('D:/SeaSupplementRuntime_20261120_1630')/'baseline.json').exists(),'unity_calls_this_closeout':False,'shared_files_modified_this_closeout':False,'existing_final_evidence_sha256':preserved,'offline_notes':[903936,903938],'keep_selection_notes':[903959,903960],'scripts_retained':True}
assert not receipt['fourth_round_claimed']
(S/'补录用户取消_回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
header='> **补录用户取消（leader16:42转用户意见）**：入口／手册修复已获用户确认收口；剩余大奖预览、互赠、提示重复性、节日开包、领奖状态不再补录，不标成实机通过。取消B之后的Unity排队，补验脚本留档并停用执行入口。原74.9秒／26步实录、接触表、还原回执和离线结论保留，选册同步“用户确认保持”。本轮未接Unity、未改B现场；下方排队与补录计划均为历史，不再执行。\n\n'
for p in [R/'README.md',R/'FINAL_接管说明.md',R/'补充验收_1524指令.md',S/'续作入口.md',Path('C:/ADHD_agent/CodexDispatch/reports')/(SID+'.md')]:
    content=p.read_text(encoding='utf-8')
    if not content.startswith(header):p.write_text(header+content,encoding='utf-8')
for name in ['排队状态_1618.json','gui-evidence.json']:
    p=S/name;data=json.loads(p.read_text(encoding='utf-8'));data.update(status='补录用户取消',canceled_by_user=True,cancel_authority='leader16:42',queue_canceled=True,runtime_status='补录用户取消，未接Unity、未实机，不冒充通过',recording_required=False);p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
prompt='入口/手册修复已完成，补录3点取消（不再用Unity，补验脚本留档即可），这单收口，标补录用户取消，不接Unity，不动B现场。'
hook={'hook_event_name':'UserPromptSubmit','session_id':SID,'prompt':prompt}
r=subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','hook'],input=json.dumps(hook,ensure_ascii=False).encode('utf-8'),capture_output=True,check=True)
(S/'取消补录_GUI_hook.json').write_text(json.dumps({'input':hook,'exit_code':r.returncode,'stdout':r.stdout.decode('utf-8',errors='replace'),'stderr':r.stderr.decode('utf-8',errors='replace')},ensure_ascii=False,indent=2),encoding='utf-8')
memory=Path('C:/ADHD_agent/CodexMemory/MEMORY.md');raw=memory.read_bytes();lines=raw.decode('utf-8').splitlines(keepends=True);key='../KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/'
entry='- [海域原界面/手册收口，补录用户取消 11-20](../KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/黑五走原界面_用户确认/FINAL_接管说明.md)：最新leader16:42转用户明确入口/手册已完成，剩余补录取消，不接Unity、不动B现场，取消排队，脚本留档且第四轮入口/录屏/等候脚本已停用；从未claim第四轮。原74.9秒26步a/b/c/d获leader验收，6文件/状态/偏好/原MVID93900a16已还原交leader，证据D:/SeaCombinedRuntime_20261120_1555保留。余3点16:12离线全引用核查已写MR note903936/903938，未冒称实点；选册副作用用户确认保持，note903959/903960，不提修复MR。大奖BubbleTip→SkinPreview、互赠选牌当前册/奖励联盟币1009、提示同期key独立；入口master!5953与df!5954均平台已merged，本窗未合。未验已拥有态/交易/HUD及取消的追加实点；方法归KB/方法论/活动程序开发/X3客户端GUI知识.md。\n'
out=[];inserted=False
for line in lines:
    if key in line:
        if not inserted:out.append(entry);inserted=True
    else:out.append(line)
if not inserted:out.append('\n'+entry)
assert memory.read_bytes()==raw;memory.write_bytes(''.join(out).encode('utf-8'))
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==preserved[str(p)] for p in artifacts)
print(json.dumps({'status':receipt['status'],'fourth_round_claimed':False,'preserved_final_artifacts':len(artifacts),'no_unity_calls':True,'receipt':str(S/'补录用户取消_回执.json')},ensure_ascii=False))
