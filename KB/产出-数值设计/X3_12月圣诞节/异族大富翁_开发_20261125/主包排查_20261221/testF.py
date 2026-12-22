from fbase import *
import shutil
d=out/'isolated'
d.mkdir(exist_ok=True)
cfg=Path('Fletcher.csproj').read_text(encoding='utf-8-sig')
cfg=cfg[:cfg.index('<Compile')]+ '<Compile Include="Skip.cs"/></ItemGroup></Project>'
(d/'test.csproj').write_text(cfg)
s=Path(ps[1]).read_text(encoding='utf-8-sig')
s=s[s.index('        private const int FletcherChainId'):s.index('        private void RefreshFletcherOwnerTier')]
tests=Path(ps[3]).read_text().split('namespace Test.Gift')[1].strip()[1:-1].replace('[Theory]','').replace('[InlineData','[TestCase').replace('Assert.Equal','Assert.AreEqual')
(d/'Skip.cs').write_text("""using System.Collections.Generic;
using NUnit.Framework;
public class GiftInfo {public int cfgID,purchaseNum;public GiftExtraInfo extraInfo;}
public class GiftExtraInfo {public GiftChainExtraInfo chainInfo;}
public class GiftChainExtraInfo {public int chainCfgID;public Dictionary<int,int> purchaseNums=new();}
public class HotfixGiftMeta {
"""+s+"}\n"+tests)
for p in ps[:3]:
 print(p,Path(p).read_text().count('Fletcher'))
print(local('diff','--stat','--',*ps))

