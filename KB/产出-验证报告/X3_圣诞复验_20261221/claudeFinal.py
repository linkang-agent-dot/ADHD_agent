from slimfix import *
from shutil import which
import subprocess as sp
D=Path('ClaudeReview')
prompt="""作为 Claude 做最后一轮独立只读复核。仅按下面代码和 Git 比对结果判断是否还存在可确定的打包阻塞，两条分支分别说明。中文 400 字内，不用工具。此前发现 master 旧版 PackageSlim 加未投放船皮会触发 NativeAppearanceLayout 检查。已改为独立目录 DOWNLOAD，并把船皮独占动画索引和 meta 一起移入 Anim 下。船皮未在两条目标基线发布，源 DF 仍用旧索引路径。不能改服务器、投放表、跳过校验或加白名单。船皮已登记 tableResInfo、Display_Model 与 Path_Model。Unity 文件 GUID 计数及预制体引用已核。包名按顶层 Unit/ 末尾斜杠、目录末尾斜杠、source=OnDemand、prefix=x3.unit 构造。运行时 IsSplitShipPrefab 识别 x3.unit_worldmap_ship_ship_xmas26holynight__ondemand.ab。指出还需要验证的部分，勿把代码推断当构建结果。"""
for r,old in [('7d3f5ce3256','3ffc5522337'),('32d813029f2','7427a0a8965')]:
 prompt+='\n'+r+'\n'+git('diff','-M',old,r).decode()[:3200]
 for f,lo,hi in [('NativeAppearanceLayout.cs',40,91),('Context.cs',639,656),('AssetBundleCollect.Stats.cs',1071,1098),('AssetBundleCollect.Stats.cs',1268,1275)]:
  prompt+=f+'\n'+'\n'.join(git('show',r+':'+root+f).decode().splitlines()[lo-1:hi])
 src=git('show',r+':client/Assets/Scripts/Global/OnDemandExclusionPolicy.cs').decode()
 prompt+=src[src.index('internal static bool IsSplitShipPrefab'):][:920]
p=sp.run([which('claude.cmd') or which('claude'),'-p','--permission-mode','dontAsk','--strict-mcp-config','--tools','','--no-session-persistence','--output-format','json'],cwd=D,input=prompt.encode(),capture_output=True,timeout=240)
Path('ClaudeFinal.json').write_bytes(p.stdout)
print(p.returncode,len(p.stdout))
