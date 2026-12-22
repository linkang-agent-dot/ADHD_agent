"""Generate review supplements when GitLab omits an oversized file's diff."""
import argparse, collections, csv, hashlib, io, json, re, subprocess, urllib.parse
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(__doc__);ap.add_argument('--repo',required=True);ap.add_argument('--evidence',required=True);a=ap.parse_args();root=Path(a.evidence)
    plan=json.loads((root/'parts_v2/projection_receipt.json').read_text(encoding='utf-8'));mrs=json.loads((root/'mr_parts.json').read_text(encoding='utf-8'));by_num={x['number']:x for x in mrs['parts']}
    def git(*args):return subprocess.check_output(['git','-C',a.repo,*args])
    dev=plan['dev'];full=plan['full_tree'];path='gdconfig/tsv/Reward__Reward.tsv'
    before,after=[git('show',ref+':'+path) for ref in (dev,full)]
    def groups(raw):
        rr=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));g=collections.defaultdict(list)
        for row in rr:
            if len(row)>1 and row[0].isdigit() and row[1].isdigit():g[row[1]].append(row)
        return dict(g)
    b,f=groups(before),groups(after);changed=sorted((k for k in b.keys()|f.keys() if b.get(k)!=f.get(k)),key=int)
    patch=git('diff','--no-ext-diff','--no-color',dev,full,'--',path)
    (root/'Reward_full.patch').write_bytes(patch)
    lines=['# Reward按完整RewardID组的前后差异','',f'目标dev `{dev}` → 审定三方tree `{full}`。',f'实际改变的RewardID组：{len(changed)}；其他{len((b.keys()|f.keys())-set(changed))}组原始行内容及组内顺序相同。','GitLab把本表529KB级差异留空；此附件展示所有改变组的原始TSV行，完整物理顺序差异另附Reward_full.patch。全表物理重排不等于奖励数值变化。','', '## 改变组索引','', '|RewardID|旧行数|新行数|','|---|---:|---:|']
    lines += [f'|{k}|{len(b.get(k,[]))}|{len(f.get(k,[]))}|' for k in changed]
    for k in changed:
        lines += ['',f'## RewardID {k}','','旧：','```tsv']+['\t'.join(r) for r in b.get(k,[])]+['```','','新：','```tsv']+['\t'.join(r) for r in f.get(k,[])]+['```']
    (root/'reward_group_review.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    reward={'dev':dev,'full_tree':full,'table':path,'changed_groups':changed,'before_groups':len(b),'after_groups':len(f),'before_sha256':hashlib.sha256(before).hexdigest(),'after_sha256':hashlib.sha256(after).hexdigest(),'full_patch_bytes':len(patch),'full_patch_sha256':hashlib.sha256(patch).hexdigest(),'changed_rows':{k:{'before':b.get(k,[]),'after':f.get(k,[])} for k in changed}}
    (root/'reward_group_review.json').write_text(json.dumps(reward,ensure_ascii=False,indent=2),encoding='utf-8')
    assets=[]
    for n in (4,5):
        ref=by_num[n]['commit'];data=json.loads((root/f'part{n:02}_diffs.json').read_text(encoding='utf-8'))
        for c in data['changes']:
            if c.get('diff'):continue
            path=c['new_path'];raw=git('show',ref+':'+path);meta_path=path if path.endswith('.meta') else path+'.meta'
            meta_obj=git('ls-tree',ref,'--',meta_path).strip();meta=git('show',ref+':'+meta_path) if meta_obj else b''
            guid=re.search(rb'(?m)^guid:\s*(\w+)',meta);lfs=raw.startswith(b'version https://git-lfs.github.com/spec/v1');size_match=re.search(rb'(?m)^size (\d+)$',raw) if lfs else None
            prefix='https://git.tap4fun.com/x3/x3-project/-/'
            item={'number':n,'iid':by_num[n]['iid'],'path':path,'commit':ref,'git_blob':git('rev-parse',ref+':'+path).decode().strip(),'git_blob_bytes':len(raw),'git_blob_sha256':hashlib.sha256(raw).hexdigest(),'lfs_pointer':lfs,'lfs_declared_payload_bytes':int(size_match[1]) if size_match else None,'meta_guid':guid[1].decode() if guid else None,'new_file':c.get('new_file'),'exists_in_dev':bool(git('ls-tree',dev,'--',path).strip()),'blob_url':prefix+'blob/'+ref+'/'+urllib.parse.quote(path,safe='/'),'raw_url':prefix+'raw/'+ref+'/'+urllib.parse.quote(path,safe='/'),'unity_yaml':raw.startswith(b'%YAML'),'unity_document_count':len(re.findall(rb'(?m)^--- !u!',raw))}
            assert len(raw)>0 and item['new_file'] and not item['exists_in_dev']
            assets.append(item)
    lines=['# GitLab大资源空diff补充审阅','',f'{len(assets)}个新增资源被平台留空diff；它们在目标dev原来不存在，原文件完整内容就是新增内容。表内链接固定到已推送各小MR的SHA，可直接查看/下载。','Git内容非空不等于实机视觉通过；本轮未进入Unity。若是LFS指针，size为其声明的载荷大小，不冒充本轮媒体载荷读回。','', '|MR|原文件（可查看）|Git对象字节|LFS载荷字节|meta GUID|','|---|---|---:|---:|---|']
    for x in assets:lines.append(f"|!{x['iid']}|[{x['path']}]({x['blob_url']}) · [raw]({x['raw_url']})|{x['git_blob_bytes']}|{x['lfs_declared_payload_bytes'] or '非指针'}|{x['meta_guid']}|")
    (root/'large_asset_review.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');(root/'large_asset_review.json').write_text(json.dumps(assets,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'reward_changed_groups':len(changed),'patch_bytes':len(patch),'empty_resource_diffs':len(assets)},ensure_ascii=False))
if __name__=='__main__':main()
