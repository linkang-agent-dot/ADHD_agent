from pathlib import Path
s=Path('recallBugs.py').read_text(encoding='utf-8-sig')
s=s.replace("out=[]","""keys=r'NativeUiOnDemand|按需资源|旧包.*DLC|按需下载|包体瘦身|必下包|静态引用|打包规则|资源路径|下载清单|首包瘦身'
bug=r'按需|路径|包体|必下|旧包|直引|资源|冷启动'
out=[]""").replace("relevant-bugs.json","pack-history.json").replace("if not tag or (not u and not hits):continue","if not hits:continue").replace("if not re.search(bug,l,re.I)","if not re.search(keys,l,re.I) or not re.search(bug,l,re.I)")
exec(s)
