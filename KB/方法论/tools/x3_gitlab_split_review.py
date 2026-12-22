"""Create/recover small X3 review MRs and verify their diff endpoints.

Uses UTF-8 JSON. A failed POST is followed by a source-branch lookup, never a
blind duplicate POST. --phase describe adds the complete same-batch MR map.
"""
import argparse, datetime, hashlib, json, os, urllib.error, urllib.parse, urllib.request
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(__doc__);ap.add_argument('--receipt',required=True);ap.add_argument('--evidence',required=True);ap.add_argument('--phase',choices=['create','describe','verify'],required=True);ap.add_argument('--only',type=int);a=ap.parse_args()
    root=Path(a.evidence);plan=json.loads(Path(a.receipt).read_text(encoding='utf-8-sig'))
    token=os.environ.get('GITLAB_TAP4FUN_TOKEN')
    if not token:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as key: token=winreg.QueryValueEx(key,'GITLAB_TAP4FUN_TOKEN')[0]
    api='https://git.tap4fun.com/api/v4/projects/2859'
    def req(method,path,payload=None):
        headers={'PRIVATE-TOKEN':token};data=None
        if payload is not None:data=json.dumps(payload,ensure_ascii=False).encode('utf-8');headers['Content-Type']='application/json; charset=utf-8'
        request=urllib.request.Request(api+path,method=method,data=data,headers=headers)
        with urllib.request.urlopen(request,timeout=25) as response:
            raw=response.read();return json.loads(raw.decode('utf-8')),{'http':response.status,'raw_body_bytes':len(raw),'raw_body_sha256':hashlib.sha256(raw).hexdigest(),'_raw_body':raw}
    statefile=root/'mr_parts.json'
    state=json.loads(statefile.read_text(encoding='utf-8')) if statefile.exists() else {'full_merge':'458adecb3fa656225c1b35d721f623b4059122f0','full_tree':plan['full_tree'],'parts':[]}
    known={p['number']:p for p in state['parts']}
    attachment=json.loads((root/'text_key_attachment_receipt.json').read_text(encoding='utf-8-sig'))['markdown']
    def description(part,complete=False):
        n=part['number'];count=part['file_count']
        text=f"df11→dev 拆分 第 {n}/8 份\n\n本份：{part['title']}，{count}个文件；SHA `{part['commit']}`，目标dev。取自最新df11含!5099与dev的完整审定三方结果，替代!5101大单。\n\n"
        text+='## 合并及生效顺序\n\n'
        if complete:
            text+=' → '.join('!'+str(known[i]['iid']) for i in range(1,9))+'。\n\n'
            text+='| 份 | MR | 模块 | 文件 |\n|---|---|---|---:|\n'+''.join(f"|{i}|!{known[i]['iid']}|{plan['parts'][i-1]['title']}|{plan['parts'][i-1]['file_count']}|\n" for i in range(1,9))+'\n'
        else:text+='按第1～8份依次合入；全批单号建齐后补齐此表。\n\n'
        text+='所有份均以同一dev基线独立开单，文件互不重叠，避免堆叠MR累计超过80文件。第1份贴图→2/3材质→4模型/动画/船及Model DK→5主城；第6份文案→7配置→8代码/协议/DK/3735界面。\n\n**必须同批业务发布**：资源与材质/模型互有引用；第7配置、第8代码与第6文案共同生效。可依次合并审阅，整批合齐前不要只部署某一份或据此开始实机验收。\n\n'
        text+='## 验证与身份\n\n'
        if n<=5:text+='本份为资源/DK份，导表源输入与冻结dev精确相等；显式复用本轮baseline全量ExportTable exit0，未虚称重复执行五次命令。\n'
        else:text+='本份导表输入变体已独立全量ExportTable exit0；代码份最终投影仅调整两Model登记的归属，导表源输入无变化，等价证明保留。\n'
        text+='完整真实双父整合锚点 `458adecb3fa656225c1b35d721f623b4059122f0`，父dev `f17fbe42aab0c105013d9a817b5788040f4fb4df` 与df11 `f32baeb0b1d5461a36b515cbfd4b76796fe02d2d`；完整tree `6feb881ebb99a732d20fec975a513ea060d5c83a`。完整导表exit0，7427源离线编译0错，DK0阻断，L3/L4三家族0。\n\nL1原始1仅四条既定629重复任务删重（633等价任务及奖励保留）；L2原始1仅五白名单双亲共10条并集第三值报告，无未解释丢失/覆盖。105表语义检查原五格顺序比较误判，按实际dev-first复核零异常；原始红项及解释未抹掉。\n\n保护值：AchievePack121=108502；白名单215/210/210/210/210且含208511~208525；16key×16语深渊探宝新值保留，实际bytes1078项通过。629仅10档、633仅4档，奖励值不变。\n\n八份383个路径的blob/mode精确等完整三方树，0漏项、0重项。小单是已审定整合结果的内容投影，不是cherry-pick，也不声称单份已把整支df11祖先历史并入dev；完整merge锚点本地保留供审计。\n\n'
        if n==6:text+='## Text附件\n\n新增55key（含4个Text_BFShop_*）、移除0、16语值修改7key；物理diff48增/6删，含打包key分组调整。'+attachment+'\n\n'
        supplements=root/'review_supplement_uploads.json'
        if supplements.exists() and n in (4,5,7):
            uploads=json.loads(supplements.read_text(encoding='utf-8-sig'))
            text+='## 平台大文件diff留空的补充审阅\n\n本实例响应没有overflow字段；HTTP200与路径齐不代表每文件正文都显示。\n\n'
            if n==7:
                text+='Reward的diff被平台留空：完整物理patch为529856字节，实际改变26个RewardID组。'+uploads['reward_group_review.md']['markdown']+' · '+uploads['Reward_full.patch']['markdown']+'\n\n<details><summary>直接查看26组全部原始行的前后差异</summary>\n\n'+(root/'reward_group_review.md').read_text(encoding='utf-8')+'\n</details>\n\n'
            else:
                text+=f'本份{17 if n==4 else 4}个大资源diff为空，均为目标dev原来不存在的非空新增资源；原文件完整内容就是新增内容。附件提供固定SHA的网页原文/raw链接、大小、GUID：'+uploads['large_asset_review.md']['markdown']+'\n\n<details><summary>大资源原文审阅清单</summary>\n\n'+(root/'large_asset_review.md').read_text(encoding='utf-8')+'\n</details>\n\n'
        if n==4:text+='资源非空核对：Fx_zhucheng_Haitun_tiaoyue02.anim 302905字节，JuneSuit2025All.prefab 1450388字节；均完整YAML非LFS指针，动画GUID与controller:67一致。此前空文件告警为误报，无资源修补。\n\n'
        text+='## 发布边界\n\n服务端：整批含ServerCommon/协议及Hotfix，需按同版部署核验，未起服/未部署。\n客户端：DLC或整包资格未核；本次只有离线编译，未连接Unity/未作GUI实机验收。\nMESSAGE版本：2653，发布双端兼容策略由负责人核定。\n\n证据唯一入口：`C:\\ADHD_agent\\KB\\产出-数值设计\\X3_11月黑五节日\\df11拆分合dev_20261105\\README.md`。\n\n## 本份路径\n\n'+''.join('- `'+path+'`\n' for path in part['paths'])
        return text
    if a.phase=='create':
        for part in plan['parts']:
            n=part['number']
            if n in known:continue
            query=urllib.parse.urlencode({'source_branch':part['branch'],'state':'all','per_page':10})
            existing,_=req('GET','/merge_requests?'+query)
            matches=[m for m in existing if m['source_branch']==part['branch'] and m['target_branch']=='dev']
            assert len(matches)<=1
            if matches:m=matches[0]
            else:
                desc=description(part);(root/f'part{n:02}_description.md').write_text(desc,encoding='utf-8')
                try:m,_=req('POST','/merge_requests',{'source_branch':part['branch'],'target_branch':'dev','title':f"X3NEW-df11→dev {n}/8：{part['title']}",'description':desc})
                except Exception as exc:
                    (root/f'part{n:02}_create_error.txt').write_text(str(exc),encoding='utf-8')
                    recovered,_=req('GET','/merge_requests?'+query);matches=[m for m in recovered if m['source_branch']==part['branch'] and m['target_branch']=='dev']
                    if len(matches)!=1:raise
                    m=matches[0]
            assert m['sha']==part['commit'] and not m.get('work_in_progress',False)
            entry={**part,'iid':m['iid'],'url':m['web_url'],'create_merge_status':m.get('merge_status'),'create_state':m['state']}
            known[n]=entry;state['parts']=list(known.values());statefile.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
            (root/f'part{n:02}_mr_receipt.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
            print('CREATED',n,m['iid'],m['merge_status'],flush=True)
    elif a.phase=='describe':
        assert set(known)==set(range(1,9))
        for part in plan['parts']:
            if a.only is not None and part['number']!=a.only:continue
            n=part['number'];desc=description(part,True);(root/f'part{n:02}_description.md').write_text(desc,encoding='utf-8')
            m,_=req('PUT',f"/merge_requests/{known[n]['iid']}",{'description':desc})
            assert m['description'].startswith(f'df11→dev 拆分 第 {n}/8 份') and m['sha']==part['commit']
            (root/f'part{n:02}_description_receipt.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
            print('DESCRIBED',n,known[n]['iid'],flush=True)
    else:
        assert set(known)==set(range(1,9));results=[]
        for part in plan['parts']:
            n=part['number'];iid=known[n]['iid'];route=f'/merge_requests/{iid}/diffs?page=1&per_page=100'
            try:data,receipt=req('GET',route)
            except urllib.error.HTTPError as exc:
                if exc.code!=404:raise
                # Older GitLab exposes the same webpage diff through /changes.
                route=f'/merge_requests/{iid}/changes';data,receipt=req('GET',route)
            changes=data if isinstance(data,list) else data['changes']
            actual={c['new_path'] for c in changes};expected=set(part['paths'])
            raw_body=receipt.pop('_raw_body')
            (root/f'part{n:02}_diffs_http_raw.json').write_bytes(raw_body)
            saved=json.dumps(data,ensure_ascii=False,indent=2).encode('utf-8')
            entry={'number':n,'iid':iid,'route':route,**receipt,'saved_json_bytes':len(saved),'saved_json_sha256':hashlib.sha256(saved).hexdigest(),'file_count':len(changes),'expected_count':len(expected),'paths_exact':actual==expected,'overflow_field_present':isinstance(data,dict) and 'overflow' in data,'reported_overflow':data.get('overflow') if isinstance(data,dict) else None,'empty_diff_paths':[c['new_path'] for c in changes if not c.get('diff')]}
            assert actual==expected,(n,sorted(expected-actual),sorted(actual-expected))
            (root/f'part{n:02}_diffs.json').write_bytes(saved)
            results.append(entry);(root/'mr_diff_verification.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print('DIFF200',n,iid,len(changes),flush=True)
        print('ALL_DIFF_LISTS_HTTP200',len(results),flush=True)
if __name__=='__main__':main()
