from slimfix import *
from shutil import which
from pathlib import Path
import subprocess as sp
D=Path('ClaudeReview')
def subset(file,lo,hi):return '\n'.join((D/file).read_text(encoding='utf-8-sig').splitlines()[lo-1:hi])
prompt="""受用户委托，作为 Claude 独立复查 X3 客户端 MR !7913(dev)和 !7914(master)最新打包改动，仅按下方源码证据作答。不要用工具或修改文件。请分别判断原方案和修订后有无阻塞、隐藏风险、还要验什么。中文 600 字内，指出证据，不预设结论。当前没有 ShipSkin 和 UnitConfigTroop 对应活动投放行，但 tableResInfo 和 Display_Model/Path_Model 均登记 DK_Ship_Xmas26HolyNight。船皮 prefab 是独立目录 Assets/Res/Unit/WorldMap/Ship/Ship_Xmas26HolyNight/Ship_Xmas26HolyNight.prefab，外部预制体无直引。旧方案将船皮路径同航迹和3个异步加载的活动特效prefab一起加到 PackageSlimOnDemand.txt，2个通过LoadResourceAsync<Sprite>加载的遮罩加到 NativeUiOnDemand.txt。修订方案从两边 PackageSlim 清单只拿掉船皮，改在现有 BundleMarkConfig 的 keys 和 values 同步增加船皮独立目录guid，markType=1 DOWNLOAD。MarkedFolder 按最近祖先继承，非禁标目录。两条分支均有 IsSplitShipPrefab，按 x3.unit_worldmap_ship_ship_xmas26holynight__ondemand.ab 识别。原有校验逻辑不改。另请评估分段视频等待与抽奖逻辑改动，下方提供对应 diff。"""
for file,lo,hi in [('master-NativeAppearanceLayout.cs',41,115),('NativeAppearanceLayout.cs',41,72),('master-Context.cs',634,657),('master-Context.cs',800,837),('AssetBundleCollect.Stats.cs',1071,1105),('AssetBundleCollect.Stats.cs',1267,1274),('master-AssetBundleCollect.cs',208,247)]:
 prompt+='\n'+file+':'+str(lo)+'\n'+subset(file,lo,hi)
prompt+='\n'+git('diff','55a16f6f222','313b305589d','--','*.cs').decode()
exe=which('claude.cmd') or which('claude')
p=sp.run([exe,'-p','--permission-mode','dontAsk','--strict-mcp-config','--tools','','--no-session-persistence','--output-format','json'],cwd=D,input=prompt.encode(),capture_output=True,timeout=260)
Path('ClaudeRecheck.json').write_bytes(p.stdout)
Path('ClaudeRecheck.err').write_bytes(p.stderr)
print(p.returncode,len(p.stdout),len(p.stderr))
