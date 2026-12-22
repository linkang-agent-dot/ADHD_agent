from fbase import *
def patch(i,before,after):
 f=Path(ps[i])
 b=f.read_bytes()
 nl='\r\n' if b'\r\n' in b else '\n'
 old=before.replace('\n',nl).encode()
 assert b.count(old)==1,(i,before)
 f.write_bytes(b.replace(old,after.replace('\n',nl).encode()))
patch(1,'        #region GM指令','''        // 圣诞返场链的第一档是永久皮肤。只补链内前置进度，不发放礼包、不累计实际购买次数。
        private const int FletcherChainId = 914;
        private const int FletcherBasePackId = 19454;
        private const int FletcherSkinId = 103001;

        internal static bool TrySkipFletcherBasePack(GiftInfo gift, bool ownsPermanentSkin)
        {
            if (!ownsPermanentSkin || gift.cfgID != FletcherBasePackId
                || gift.extraInfo?.chainInfo is not { chainCfgID: FletcherChainId } chain
                || chain.purchaseNums.GetValueOrDefault(FletcherBasePackId) != 0)
            {
                return false;
            }

            chain.purchaseNums[FletcherBasePackId] = 1;
            return true;
        }

        private void RefreshFletcherOwnerTier(bool notify)
        {
            // iGame 活动实例 ID 不等于链配置 ID，按链和首包定位。
            foreach (var gift in Data.gifts.Values)
            {
                if (gift.cfgID != FletcherBasePackId || gift.ChainCfgID != FletcherChainId
                    || !TrySkipFletcherBasePack(gift, GetMeta<HeroMeta>().IsHaveSkin(FletcherSkinId)))
                {
                    continue;
                }

                if (notify && Player.CanSendMsgToClient())
                {
                    SendMsgToClient(new NewGiftInfoNtf { giftInfo = gift });
                }
            }
        }

        #region GM指令''')
patch(2,'                giftInfo.extraInfo = extraInfo;','''                giftInfo.extraInfo = extraInfo;
                if (cfgID == FletcherBasePackId && giftInfo.ChainCfgID == FletcherChainId)
                {
                    TrySkipFletcherBasePack(giftInfo, GetMeta<HeroMeta>().IsHaveSkin(FletcherSkinId));
                }''')
for s in ['            base.OnReconnected();','        public override void OnLogin()\n        {','            RepairPhotoWallChainPackPurchaseNums(notify: true);']:
 patch(0,s,s+'\n            RefreshFletcherOwnerTier(notify: '+('true' if 'Repair' in s else 'false')+');')
Path(ps[3]).write_bytes(b'''extern alias SkillHotfix;

using cspb;
using Xunit;
using HotfixGiftMeta = SkillHotfix::Play.GiftMeta;

namespace Test.Gift
{
    public sealed class FletcherOwnerSkipTest
    {
        [Theory]
        [InlineData(914, 19454, true, 0, true)]
        [InlineData(914, 19454, false, 0, false)]
        [InlineData(914, 19454, true, 1, false)]
        [InlineData(913, 19454, true, 0, false)]
        [InlineData(914, 19455, true, 0, false)]
        public void OnlyPermanentOwnersSkipOnce(int chainId, int packId, bool owns, int bought, bool changed)
        {
            var chain = new GiftChainExtraInfo { chainCfgID = chainId };
            var gift = new GiftInfo
            {
                cfgID = packId,
                purchaseNum = bought,
                extraInfo = new GiftExtraInfo { chainInfo = chain }
            };
            if (bought > 0) chain.purchaseNums[19454] = bought;
            Assert.Equal(changed, HotfixGiftMeta.TrySkipFletcherBasePack(gift, owns));
            Assert.False(HotfixGiftMeta.TrySkipFletcherBasePack(gift, owns));
            Assert.Equal(bought, gift.purchaseNum);
            Assert.Equal(changed || bought > 0, chain.purchaseNums.ContainsKey(19454));
            Assert.False(chain.purchaseNums.ContainsKey(19455));
            Assert.False(chain.purchaseNums.ContainsKey(19456));
        }
    }
}
''')
print('edited')
