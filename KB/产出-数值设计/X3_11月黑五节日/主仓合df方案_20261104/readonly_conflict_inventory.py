"""Plan evidence only: read shared files/Git; write reports beside this script.

Never writes the shared repository, index, refs, Unity or a UI source file.
"""
from pathlib import Path
import subprocess, json, collections, hashlib, re, csv, io

OUT=Path(__file__).resolve().parent
MAIN=Path(r'C:\x3-project')
REPO=r'D:\X3Worktrees\df11-devfestival-refresh-20261104'
inv=json.loads((OUT/'readonly_inventory.json').read_text(encoding='utf-8'))
pre=json.loads((OUT/'overlap_preflight.json').read_text(encoding='utf-8'))
T,B,H=pre['post_MR_target_preview_tree'],pre['merge_base'],inv['head']
queries=[(ref,x['path']) for x in inv['records'] for ref in [H,T,B]]
proc=subprocess.run(['git','-C',REPO,'cat-file','--batch'],
    input=''.join(ref+':'+path+'\n' for ref,path in queries).encode('utf-8'),
    stdout=subprocess.PIPE,stderr=subprocess.PIPE)
assert proc.returncode==0,proc.stderr
buf,pos,data=proc.stdout,0,{}
for ref,path in queries:
    end=buf.index(b'\n',pos);header=buf[pos:end];pos=end+1
    if header.endswith(b' missing'):
        data[ref,path]=None
        continue
    size=int(header.rsplit(b' ',1)[1]);data[ref,path]=buf[pos:pos+size];pos+=size+1
assert pos==len(buf)

def content_sha(raw):
    if raw is None:return None
    m=re.fullmatch(rb'version https://git-lfs.github.com/spec/v1\noid sha256:([a-f0-9]{64})\nsize \d+\n',raw.replace(b'\r\n',b'\n'))
    return m.group(1).decode() if m else hashlib.sha256(raw).hexdigest()

text_ext={'.cs','.tsv','.proto','.py','.md','.meta','.txt','.asset','.prefab','.mat',
    '.anim','.controller','.def','.spriteatlas','.asmdef','.bat','.cmd','.json',
    '.shader','.csproj','.ini','.schema'}
rows=[];over=set(pre['dirty_overlap'])
for x in inv['records']:
    path=x['path'];t,b,h=[data[ref,path] for ref in [T,B,H]]
    wsha=x.get('sha256');category='local_only_no_target_overlap'
    eq_t=wsha is not None and wsha==content_sha(t)
    eq_h=wsha is not None and wsha==content_sha(h)
    eol=False
    if not eq_t and t is not None and x.get('exists') and b'\0' not in t and Path(path).suffix.lower() in text_ext:
        wb=(MAIN/path).read_bytes()
        eol=wb.replace(b'\r\n',b'\n')==t.replace(b'\r\n',b'\n')
    if eq_t:category='already_in_target_exact_content'
    elif eol:category='already_in_target_EOL_only'
    elif path in over:
        if t is None:category='target_deleted_local_present'
        elif b is None:category='add_add_different'
        elif content_sha(t)==content_sha(b):category='target_unchanged_preserve_local'
        else:category='both_changed_requires_three_way'
    if eq_h:category+=';worktree_equals_HEAD'
    rows.append({**x,'overlap':path in over,'classification':category,
        'target_content_sha256':content_sha(t),
        'main_HEAD_blob_content_sha256':content_sha(h),
        'base_content_sha256':content_sha(b),'target_present':t is not None,
        'base_present':b is not None})

counts=dict(collections.Counter(x['classification'] for x in rows))
(OUT/'file_disposition_inventory.json').write_text(json.dumps(
    {'H':H,'B':B,'T_preview':T,'counts':counts,'records':rows},
    ensure_ascii=False,indent=2),encoding='utf-8')
fields=['status','path','classification','overlap','sha256','target_content_sha256','size']
for name,selection in [('全部1318项_只读处置台账.tsv',rows),
        ('重叠904项_完整清单.tsv',[x for x in rows if x['overlap']])]:
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',
        lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(selection)
    (OUT/name).write_text(f.getvalue(),encoding='utf-8-sig')
(OUT/'git_blob_hash_inventory.json').write_text(json.dumps(
    {ref+':'+path:content_sha(raw) for (ref,path),raw in data.items()},
    ensure_ascii=False),encoding='utf-8')
print(json.dumps({'counts':counts,'nine_tsv':[x['path'] for x in rows if x['path'].endswith('.tsv')],
    'untracked_top':collections.Counter('/'.join(x['path'].split('/')[:3])
        for x in rows if x['status']=='??').most_common(12)},ensure_ascii=False))
