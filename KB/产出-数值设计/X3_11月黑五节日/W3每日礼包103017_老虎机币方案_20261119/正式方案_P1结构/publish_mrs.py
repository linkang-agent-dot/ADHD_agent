"""Stage create and verify separately: GitLab diffs are asynchronous after POST."""
from pathlib import Path
import json,subprocess,urllib.parse,sys
from mr_preflight import api_module
P=Path(__file__).parent;m=api_module();api=m.API+'/projects/2859'
project=m._req('GET',api);assert project['id']==2859 and project['path_with_namespace']=='x3/x3-project'
if sys.argv[1]=='preflight':
 (P/'api_preflight.json').write_text(json.dumps({'authenticated':True,'project':project['path_with_namespace'],'id':project['id']},ensure_ascii=False,indent=2),encoding='utf-8');print('GitLab access verified 2859 x3/x3-project');sys.exit()
proof=json.loads((P/'config_verification.json').read_text(encoding='utf-8'))
expected={f'gdconfig/tsv/{f}.tsv' for f in ['ActvOnline__ActvOnline','ActvPack__ActvPack','Pack__Pack','Reward__Reward','i18n/Text__Text']}
receipts=[]
for record in proof['records']:
 label=record['label'];target='dev_festival' if label=='df' else 'dev';branch=f'feature/w3-daily-slots-{label}-20261119';head=record['commit']
 remote=m._req('GET',api+'/repository/branches/'+urllib.parse.quote(branch,safe=''));assert remote['commit']['id']==head
 query=urllib.parse.urlencode({'source_branch':branch,'state':'all','per_page':100})
 def find():
  rs=m._req('GET',api+'/merge_requests?'+query);assert isinstance(rs,list)
  return [r for r in rs if r['source_branch']==branch and r['target_branch']==target]
 found=find();assert len(found)<=1
 desc=f'''W3黑五每日礼包103017/ActvPack3013从英雄主题改为P1福箱结构的老虎机主题，按用户11-19 15:05正式指令落表；先前A/B候选已作废。

五包800060~800064各$4.99、限1，每包罗盘1057×10+星璃老虎机币3791001×25+钻石1002×2500+VIP道具2022×25；买齐五包大奖仅3791001×125。对应P1钥匙20→25币、大奖100→125币，严格1.25倍；新引用链移除经验/信物/书。合计250币、50罗盘、12500钻、VIP道具125，实付24.95美元。

新Reward10301701（seq10301701~04四行日包）、10301702（seq10301705单行大奖）；五Pack.Content和3013.FinalReward改新指针，旧40528/40628/40530/40630全部保持。Pack中文名/备注改老虎机主题；AO备注同步，英雄专属背景回用P1现役通用黑五背景。五Pack名同步现役16语；拆原AO+五Pack别名后AO入口名保持，扁平文本键只变五个。

Tag按用户明确要求沿P1保留2300%，但重算明显不吻合：采用前案币采购锚$0.1996、罗盘$0.998、钻$0.002、VIP道具2022官方200钻/个，新/旧P1内容等值，单包标定$29.97/ROI6.006x，满购含大奖$174.80/ROI7.006x。2300%只是按指令继承的营销标签，不宣称已算得23x；采购锚不是扣除附送的残值，不额外加老虎机奖池EV。

验证：diff仅5张TSV、14增8删；完整链/数量/旧组未变/五个文本键16语/两支行内容一致已核。完整官方ExportTable在本人WT exit0，protoc/localization/MD5三签名齐，0错误，{record['warning_count']}条警告。命令python -X utf8 -u <KB任务目录>/run_official_export.py {label}；cwd={record['worktree']}/gdconfig/Tools/table_exporter；日志={record['export_log']}；输入本WT/gdconfig/tsv，X3_CLIENT_ROOT本WT/client，输出隔离D:/X3Export。源提交={head}，导表产物未提交。

发布方式：本MR→{target}，待用户合并，须赶在W3提单前合入、2026-11-30活动开启前配置热更。未执行热更、不触碰共享Unity、不排jolt/Jenkins，不含代码/协议/新资源变更，不以源配置提交冒称已上线。完整证据与用户指令在KB/产出-数值设计/X3_11月黑五节日/W3每日礼包103017_老虎机币方案_20261119/正式方案_P1结构/。
'''
 (P/f'{label}_mr_description.md').write_text(desc,encoding='utf-8')
 if sys.argv[1]=='create':
  if found:mr=found[0]
  else:
   try:mr=m._req('POST',api+'/merge_requests',{'source_branch':branch,'target_branch':target,'title':'X3NEW-黑五每日礼包P3按福箱结构改为老虎机主题','description':desc})
   except BaseException:
    found=find()
    if len(found)!=1:raise
    mr=found[0]
  (P/f'{label}_mr_created.json').write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
 else:
  assert len(found)==1;mr=m._req('GET',api+'/merge_requests/'+str(found[0]['iid']))
  assert mr['state']=='opened' and mr['sha']==head
  diffs=m._req('GET',api+'/merge_requests/'+str(mr['iid'])+'/diffs?per_page=100')
  (P/f'{label}_mr_diffs.json').write_text(json.dumps(diffs,ensure_ascii=False,indent=2),encoding='utf-8')
  if not diffs:print('DIFF_PENDING',mr['iid']);sys.exit(3)
  assert {d['new_path'] for d in diffs}==expected
  (P/f'{label}_mr_receipt.json').write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
 receipts.append(mr)
 print(json.dumps({k:mr.get(k) for k in ['iid','web_url','state','sha','source_branch','target_branch','has_conflicts','detailed_merge_status']},ensure_ascii=False))
if sys.argv[1]=='verify':
 for mr,other,label in [(receipts[0],receipts[1],'df'),(receipts[1],receipts[0],'dev')]:
  desc=(P/f'{label}_mr_description.md').read_text(encoding='utf-8')+f'\n\n另一分支MR：{other["web_url"]}（!{other["iid"]}），两支均交用户合并。'
  result=m._req('PUT',api+'/merge_requests/'+str(mr['iid']),{'description':desc});assert result['description']==desc
