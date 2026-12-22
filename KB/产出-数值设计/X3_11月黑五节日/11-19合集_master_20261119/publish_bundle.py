"""One master MR; retire only superseded MRs after the bundle is concrete and verified."""
from pathlib import Path
import sys,json,urllib.parse
from mr_preflight import api_module
P=Path(__file__).parent;m=api_module();api=m.API+'/projects/2859';BRANCH='fix/bf-bundle-master-20261119'
TITLE='X3NEW-黑五 11-19 合集→master（阿迪娜至尊底板 / 拜访礼包换老虎机币 / W3 每日礼包改老虎机）'
assert m._req('GET',api)['path_with_namespace']=='x3/x3-project'
if sys.argv[1]=='preflight':
 rs=[m._req('GET',api+'/merge_requests/'+str(i)) for i in [5900,5904,5891,5894,5901]]
 (P/'mr_states_before.json').write_text(json.dumps(rs,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps([{k:r.get(k) for k in ['iid','state','source_branch','target_branch','sha','merged_at']} for r in rs],ensure_ascii=False));sys.exit()
proof=json.loads((P/'verification.json').read_text(encoding='utf-8'));head=proof['commit']
remote=m._req('GET',api+'/repository/branches/'+urllib.parse.quote(BRANCH,safe=''));assert remote['commit']['id']==head
query=urllib.parse.urlencode({'source_branch':BRANCH,'state':'all','per_page':100})
def find():
 rows=m._req('GET',api+'/merge_requests?'+query);assert isinstance(rows,list)
 return [r for r in rows if r['source_branch']==BRANCH and r['target_branch']=='master']
found=find();assert len(found)<=1
desc=f'''按用户11-19最新口径，将三项已定稿改动合成一个master MR；dev不再合。分支fix/bf-bundle-master-20261119从origin/master@{proof['master_base']}新建，未cherry-pick、未整支合df。

1. 阿迪娜至尊底板v2-2：df commit e72133eba54ac5abba867689e20a010dd5cc77df，leader14:36验收通过。按git checkout该df commit仅搬原名PNG，198×72 RGBA、对比5.27/最暗下限3.48；批准SHA256 da9934577c2bf6ea20cd20c49f22602128002d4532bcf70ab4d4c6e78be30950，meta/GUID af0828c8acea41ccad32e3cbee2c76a0不变。旧单项master!5904由本合集替代。

2. 拜访礼包105609换老虎机币：df MR!5893，merge commit f0414c9c337251954935fc2a2064f15261f83c57；逐行源commit6ce6c2748d6e18bf359a85f6a2ce87ea2e345367（base e72133eba54）。新Reward10560901=币3791001×8、10560902=币×1，157~160及5610.InvationReward指新组；旧2097/2098保留。四阶段全领且7天每日5函理论67币。

3. W3每日礼包103017/ActvPack3013老虎机主题：df MR!5900，source commit242bbea2508f783f372ed4ea2e9945547ce3d522（base f0414c9c337），该df MR继续独立保留由leader合。Pack800060~64各$4.99、限1，每包罗盘1057×10+币3791001×25+钻1002×2500+VIP道具2022×25，买齐最终奖仅币125；五包合计250币/50罗盘/12500钻/VIP道具125。新组10301701/02，旧40528/40628/40530/40630不动，英雄经验/信物/书从新链去掉。五Pack及AO备注改老虎机主题，AO英雄背景回P1通用黑五背景；五Pack名同步16语，AO原译文和其他Text别名（含既有重复值）保持。按用户要求继承Tag2300%；采购锚重算单包6.006x、含大奖7.006x，不将标签称为已验证ROI。旧A/B均已作废，25/125已确认。

两份TSV源改动均先官方baseline_check确认master相关行等于源基线、零冲突，再分别x3_row_sync_branch逐字节搬行、零不一致。diff仅7张TSV+1PNG，23增15删，不夹带df其他内容；源旧Reward组、其他行及全部其他文本键每次出现值不变。

本合集master WT完整官方ExportTable exit0，protoc/localization/MD5三签名齐、0错误、{proof['warning_count']}条警告，非复用df/阿迪娜单项旧导表。命令python -X utf8 -u <KB合集目录>/run_official_export.py；cwd D:/X3Worktrees/bf-bundle-master-20261119/gdconfig/Tools/table_exporter；输入本WT/gdconfig/tsv，X3_CLIENT_ROOT本WT/client；日志D:/X3Export/bf-bundle-master-20261119/export.log，所有生成物隔离未提交。合集commit={head}。

本MR就绪后旧master!5904及dev!5891/!5894/!5901留言合集去向并关闭，不删除任何源分支；若已由他人合入，只报告事实，不回滚。W3 df!5900不关闭、不代合。独立配置核验若记录旧清单条款冲突/全服人数N未知，将在KB报告透明保留，不宣称清单全绿；无真实配置引用缺失或seq不连续结论。

交用户或zhangli合master。配置须W3提单前合入、11-30开期前热更；图片需另走客户端资源/DLC发布。未直接推master、未执行合并/热更/DLC、未碰共享Unity。提交与本地导表不等于实机或线上已生效。
完整证据：KB/产出-数值设计/X3_11月黑五节日/11-19合集_master_20261119/README.md、verification.json及各MR回执。
'''
(P/'mr_description.md').write_text(desc,encoding='utf-8')
if sys.argv[1]=='create':
 if found:mr=found[0]
 else:
  try:mr=m._req('POST',api+'/merge_requests',{'source_branch':BRANCH,'target_branch':'master','title':TITLE,'description':desc})
  except BaseException:
   found=find()
   if len(found)!=1:raise
   mr=found[0]
 (P/'mr_created.json').write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({k:mr.get(k) for k in ['iid','web_url','state','sha','detailed_merge_status']},ensure_ascii=False));sys.exit()
assert len(found)==1
mr=m._req('GET',api+'/merge_requests/'+str(found[0]['iid']));assert mr['sha']==head and mr['state']=='opened' and mr['title']==TITLE
diffs=m._req('GET',api+'/merge_requests/'+str(mr['iid'])+'/diffs?per_page=100');(P/'mr_diffs.json').write_text(json.dumps(diffs,ensure_ascii=False,indent=2),encoding='utf-8')
if not diffs:print('DIFF_PENDING',mr['iid']);sys.exit(3)
assert {d['new_path'] for d in diffs}==set(proof['files'])|{proof['asset']}
(P/'master_mr_receipt.json').write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
print('BUNDLE',json.dumps({k:mr.get(k) for k in ['iid','web_url','state','sha','detailed_merge_status','has_conflicts']},ensure_ascii=False))
if sys.argv[1]!='verify-retire':sys.exit()
out=[]
for iid in [5904,5891,5894,5901]:
 old=m._req('GET',api+'/merge_requests/'+str(iid))
 body=f'按用户 11-19 口径改投 master 合集，见 !{mr["iid"]}：{mr["web_url"]}。本MR由合集替代，不再单独合并；保留源分支。'
 notes=m._req('GET',api+f'/merge_requests/{iid}/notes?per_page=100&sort=desc&order_by=created_at');assert isinstance(notes,list)
 if not any(x.get('body')==body for x in notes):
  note=m._req('POST',api+f'/merge_requests/{iid}/notes',{'body':body});assert note['body']==body
  (P/f'redirect_note_{iid}.json').write_text(json.dumps(note,ensure_ascii=False,indent=2),encoding='utf-8')
 if old['state']=='opened':m._req('PUT',api+f'/merge_requests/{iid}',{'state_event':'close'})
 after=m._req('GET',api+f'/merge_requests/{iid}');assert after['state'] in {'closed','merged'}
 record={k:after.get(k) for k in ['iid','state','source_branch','target_branch','merged_at']}
 if after['state']=='closed':
  branch=m._req('GET',api+'/repository/branches/'+urllib.parse.quote(after['source_branch'],safe=''));assert branch['name']==after['source_branch'];record['source_branch_preserved']=True
 else:record['already_merged_no_rollback']=True
 out.append(record);print('RETIRED',json.dumps(record,ensure_ascii=False))
(P/'retired_mrs.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
# Read-only confirmation: the independent W3 df MR remains untouched by this script.
df=m._req('GET',api+'/merge_requests/5900');(P/'w3_df_mr_preserved.json').write_text(json.dumps(df,ensure_ascii=False,indent=2),encoding='utf-8')
print('DF_PRESERVED',json.dumps({k:df.get(k) for k in ['iid','state','target_branch','merged_at']},ensure_ascii=False))
