from night import *
p=B/'fixed.py';s=txt(p).replace('接入前对照仓库同类异步加载、文件路径与 URL 播放实现。','接入前对照仓库已有异步加载、文件路径与 URL 播放实现。解除预制体引用时查 decoder.clip 判空、HasClip、数组索引与 Editor 回退；老包 IL2CPP 裁剪过的 VideoClip.length/width/height 不得新增直调。')
s=s.replace("  stat=scan(info['sha'],d/'assets-check');summarize(stat,d/'assets-check')","""  stat=scan(info['sha'],d/'assets-check');summarize(stat,d/'assets-check')
  compare_static(d)""")
s+="""
def compare_static(d):
 from night import get,write,txt
 data=get(d/'assets-check/scan.json')
 def items(v):
  return set([x[2] for x in v.get('staticVideos',[])]+['合包 '+x[0] for x in v.get('videos',[]) if x[4]=='多段可能合包'])
 prev=next((f for f in sorted(d.parent.glob('20??-??-??/assets-check/scan.json'),reverse=True) if f.parents[1].name<d.name and get(f).get('sha')),None)
 now=items(data);old=items(get(prev)) if prev else set()
 changes={'baseline':str(prev or '首轮，无可比基线'),'新增' if prev else '首轮':sorted(now-old),'仍命中':sorted(now&old),'不再命中_待实包复验':sorted(old-now)}
 write(d/'assets-check/前次对照.json',changes)
 p=d/'assets-check/结论.md'
 write(p,txt(p).split('## 与上轮对照')[0]+'\\\\n## 与上轮对照\\\\n\\\\n'+('；'.join(k+' '+str(len(v)) for k,v in changes.items() if k!='baseline'))+'。分包按目录、直引按路径计数，用真实包复核后再销项。\\\\n')
"""
write(p,s)
p=B/'night.py';s=txt(p)
s=s.replace("if d.get('too_large') or d.get('collapsed') or len(body)>60000:gaps.append(path)", """if d.get('too_large') or d.get('collapsed') or len(body)>60000:
      gaps.append(path)
      if len(body)>60000:
       short=hashlib.sha256(path.encode()).hexdigest()[:12]
       write(folder/'diff-parts'/(short+'-'+c['sha'][:10]+'.txt'),path+'\\\\n'+'\\\\n'.join(safe(line) for line in body.splitlines()))""")
s=s.replace("大文件用 Grep 与 Read 分段读。","大文件用 Grep 与 Read 分段读。长差异可补查 diff-parts/*.txt，按首行路径匹配，不可据截断片段判通过。")
s=s.replace("   for x in items:\n    body+=", "   for x in sorted(items,key=lambda r:r['item']):\n    body+=")
write(p,s)

