"""Create master MR, then comment/close the superseded dev MR without deleting branches."""
from pathlib import Path
import sys,json,urllib.parse,subprocess
from mr_preflight import api_module
P=Path(__file__).parent;W=Path(r'D:\X3Worktrees\adina-plate-master-20261119');m=api_module();api=m.API+'/projects/2859'
BRANCH='feature/adina-supreme-plate-v22-master-20261119';REL='client/Assets/Res/UI/Spirits/Skin/img_heros_card_skin_title_supreme_adina.png'
assert m._req('GET',api)['path_with_namespace']=='x3/x3-project'
if sys.argv[1]=='preflight':
 old=m._req('GET',api+'/merge_requests/5891')
 (P/'dev_before.json').write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8')
 print('GitLab verified',json.dumps({k:old.get(k) for k in ['iid','state','source_branch','target_branch','merged_at']},ensure_ascii=False));sys.exit()
proof=json.loads((P/'verification.json').read_text(encoding='utf-8'));head=proof['commit']
remote=m._req('GET',api+'/repository/branches/'+urllib.parse.quote(BRANCH,safe=''));assert remote['commit']['id']==head
q=urllib.parse.urlencode({'source_branch':BRANCH,'state':'all','per_page':100})
def find():
 rs=m._req('GET',api+'/merge_requests?'+q);assert isinstance(rs,list)
 return [r for r in rs if r['source_branch']==BRANCH and r['target_branch']=='master']
rs=find();assert len(rs)<=1
if sys.argv[1]=='create':
 if rs:mr=rs[0]
 else:
  desc=f'''按用户11-19新口径：今天改动改投master，dev不再合。阿迪娜至尊底板v2-2已由leader14:36验收，df已推e72133eba54；本MR从origin/master最新基线{proof['master_base']}独立建立，仅搬入同一已验PNG原名替换，未cherry-pick或混入df其他改动。

198×72 RGBA，字底对比5.27、最暗字色保守下限3.48，均≥3。保持外框/alpha/尺寸/位置，PNG SHA256=da9934577c2bf6ea20cd20c49f22602128002d4532bcf70ab4d4c6e78be30950。meta不变，GUID af0828c8acea41ccad32e3cbee2c76a0不变；仅1个PNG，不含TSV/代码/导表产物。

按本次要求在本人master基线WT完整本地ExportTable exit0，protoc/localization/MD5三签名齐，0错误，{proof['warning_count']}条警告。命令python -X utf8 -u <KB本任务目录>/run_official_export.py；cwd=D:/X3Worktrees/adina-plate-master-20261119/gdconfig/Tools/table_exporter；输入本WT/gdconfig/tsv，X3_CLIENT_ROOT本WT/client；日志D:/X3Export/adina-plate-master-20261119/export.log。commit={head}。

本MR交用户或zhangli合。旧dev MR!5891将在本MR建立并核实后留言改投去向并关闭（若已合则如实报告，不回滚）；不删除其分支。不直推master，不合并、不热更、不触碰共享Unity。源图发布需客户端资源更新，提交/本地导表不代替DLC或实机发布验证。
'''
  (P/'mr_description.md').write_text(desc,encoding='utf-8')
  try:mr=m._req('POST',api+'/merge_requests',{'source_branch':BRANCH,'target_branch':'master','title':'X3NEW-阿迪娜至尊底板v2-2改投master','description':desc})
  except BaseException:
   rs=find()
   if len(rs)!=1:raise
   mr=rs[0]
 (P/'mr_created.json').write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({k:mr.get(k) for k in ['iid','web_url','state','sha','detailed_merge_status']},ensure_ascii=False));sys.exit()
assert len(rs)==1
mr=m._req('GET',api+'/merge_requests/'+str(rs[0]['iid']));assert mr['sha']==head and mr['state']=='opened'
diffs=m._req('GET',api+'/merge_requests/'+str(mr['iid'])+'/diffs?per_page=100')
(P/'master_mr_diffs.json').write_text(json.dumps(diffs,ensure_ascii=False,indent=2),encoding='utf-8')
if not diffs:print('DIFF_PENDING',mr['iid']);sys.exit(3)
assert len(diffs)==1 and diffs[0]['new_path']==REL and diffs[0]['old_path']==REL
(P/'master_mr_receipt.json').write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
print('MASTER',json.dumps({k:mr.get(k) for k in ['iid','web_url','state','sha','detailed_merge_status','has_conflicts']},ensure_ascii=False))
if sys.argv[1]!='verify-close':sys.exit()
old=m._req('GET',api+'/merge_requests/5891')
body=f'按用户 11-19 口径改投 master，见 !{mr["iid"]}：{mr["web_url"]}。dev 不再合；保留源分支。'
notes=m._req('GET',api+'/merge_requests/5891/notes?per_page=100&sort=desc&order_by=created_at');assert isinstance(notes,list)
if not any(n.get('body')==body for n in notes):
 note=m._req('POST',api+'/merge_requests/5891/notes',{'body':body});assert note['body']==body
 (P/'dev_redirect_note.json').write_text(json.dumps(note,ensure_ascii=False,indent=2),encoding='utf-8')
if old['state']=='opened':m._req('PUT',api+'/merge_requests/5891',{'state_event':'close'})
old=m._req('GET',api+'/merge_requests/5891');assert old['state'] in {'closed','merged'}
(P/'dev_after.json').write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8')
print('DEV',json.dumps({k:old.get(k) for k in ['iid','state','source_branch','target_branch','merged_at']},ensure_ascii=False))
if old['state']=='merged':print('旧dev已被合并，不能关闭已合MR；未执行回滚。')
else:
 branch=m._req('GET',api+'/repository/branches/'+urllib.parse.quote(old['source_branch'],safe=''));assert branch['name']==old['source_branch'];print('旧dev已关闭，源分支仍存在。')
