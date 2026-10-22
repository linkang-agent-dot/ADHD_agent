using System.Collections.Generic;
using GameCommon;
using GameCommon.Cfg;
using GameEvent;
using Logic;
using TFW;
using TFW.Localization;
using TFW.UI;
using UnityEngine;
using UnityEngine.EventSystems;
using EventTriggerType = TFW.EventTriggerType;

namespace UI
{
    /// <summary>
    /// 至尊套装弹窗入参。只需给进阶皮肤的行 ID —— 三件展示的是「解锁这款皮肤所需的三个碎片道具」，
    /// 由该皮肤配置的 <c>AdvanceCost</c> 自己带出来，调用方不用也不该关心具体是哪三个道具。
    /// </summary>
    public class UIHeroSupremeSetPopData : UIData
    {
        /// <summary>进阶皮肤 —— <see cref="CHeroSkin"/> 的行 ID，其 <c>AdvanceCost</c> 即三件碎片</summary>
        public int heroSkinCfgID;
    }

    /// <summary>
    /// 至尊套装解锁弹窗。展示「解锁进阶皮肤所需的三个碎片道具」各自的持有状态，
    /// 底部进度条与右上角 <c>N/3</c> 汇总已集齐件数。
    /// <para>
    /// 三件碎片来自 <c>CHeroSkin.AdvanceCost</c>，持有状态读本地背包
    /// （<see cref="StorageMeta.GetItemNum"/>），没有专属查询协议。
    /// 碎片入包会派发 <c>OnStorageChanged</c>、集齐后服务端推皮肤解锁 Ntf 会派发
    /// <c>RefreshHeroSkinUI</c>，两个事件都挂上，所以开着窗时进度也能实时刷。
    /// </para>
    /// <para>
    /// 本界面没有 <c>Auto_UIHeroSupremeSetPop.cs</c> —— 节点在 <see cref="OnLoad"/> 里按路径自绑，
    /// <c>[UIDescribe]</c> / <c>[Identifier]</c> 直接标在本类上（生成器产出的 Auto 文件也只做这两件事）。
    /// </para>
    /// </summary>
    [Identifier(UI_IDENTIFIER)]
    [UIDescribe(assetPath: PREFAB_PATH, layer: nameof(UILayer.Window), label: UILabel.None)]
    public class UIHeroSupremeSetPop : UIBase<UIHeroSupremeSetPopData>
    {
        #region 生命周期

        protected override void OnLoad()
        {
            BindNodes();
            BindListeners();
        }

        protected override void RegisterEvent()
        {
            base.RegisterEvent();
            // 开着窗时碎片入包 / 集齐解锁皮肤都要立刻反映
            EventMgr.I.RegisterEvent(TEventType.RefreshHeroSkinUI, OnRefreshHeroSkinUI, this);
            EventMgr.I.RegisterEvent(TEventType.OnStorageChanged, OnStorageChanged, this);
        }

        protected override void UnregisterEvent()
        {
            EventMgr.I.UnregisterEvent(this);
            base.UnregisterEvent();
        }

        protected override void OnShown()
        {
            base.OnShown();
            RefreshView();
        }

        #endregion

        #region 对外入口

        /// <summary>
        /// 打开至尊套装弹窗。只需给进阶皮肤的行 ID，三件碎片由该皮肤的 <c>AdvanceCost</c> 带出。
        /// </summary>
        public static void Open(int heroSkinCfgID)
        {
            WndMgr.Show<UIHeroSupremeSetPop>(new UIHeroSupremeSetPopData
            {
                heroSkinCfgID = heroSkinCfgID,
            });
        }

        #endregion

        #region 刷新

        private void RefreshView()
        {
            var ownedCount = 0;

            for (var i = 0; i < PART_COUNT; i++)
            {
                mPartOwned[i] = IsPartOwned(i);

                if (mPartOwned[i])
                {
                    ownedCount++;
                }

                RefreshPart(i);
            }

            RefreshProgress(ownedCount);
        }

        private void RefreshPart(int index)
        {
            var owned = mPartOwned[index];

            // 图标由各自配置的 DK 提供；取不到就保持 prefab 里那张临时占位图不动。
            // （SetImageWithDisplayKey 对空 key 本身就是提前 return，这里显式判一次是为了让
            //   「配置缺失 ⇒ 留占位」这条意图写在明面上，而不是依赖被调方的实现细节。）
            var dk = GetPartIconDK(index);

            if (!string.IsNullOrEmpty(dk))
            {
                UIHelper.SetImageWithDisplayKey(mImgPartIcons[index], dk);
            }

            if (mTxtPartStates[index] != null)
            {
                // 这里赋 text 会清掉 prefab 上的 languageKey（TFWText.text 的 setter 行为），
                // prefab 里绑的 TXT_HeroSupremeSet_NotOwned 只作编辑器内的默认态预览。
                mTxtPartStates[index].text = LocalizationMgr.Get(owned ? TID_OWNED : TID_NOT_OWNED);
            }

            mGoPartLocks[index]?.SetActive(!owned);
        }

        private void RefreshProgress(int ownedCount)
        {
            for (var i = 0; i < PART_COUNT; i++)
            {
                // 节点是「第 i 件到手了没」的逐件标记，不是累计进度（与 UX 稿一致）
                mGoNodeFilleds[i]?.SetActive(mPartOwned[i]);
            }

            if (mImgProgressFill != null)
            {
                mImgProgressFill.fillAmount = FILL_AT_NODE[Mathf.Clamp(ownedCount, 0, PART_COUNT)];
            }

            if (mTxtCount != null)
            {
                mTxtCount.text = $"{ownedCount}/{PART_COUNT}";
            }
        }

        #endregion

        #region 三件碎片的数据来源

        /// <summary>
        /// 第 index 件碎片的道具 ID，取自进阶皮肤的 <c>AdvanceCost</c>；下标越界或没配返回 0。
        /// </summary>
        private int GetPartItemCfgID(int index)
        {
            if (Data.heroSkinCfgID <= 0 || CHeroSkin.I(Data.heroSkinCfgID) is not { } skinCfg)
            {
                return 0;
            }

            var cost = skinCfg.AdvanceCost;
            return cost != null && index >= 0 && index < cost.Count ? cost[index] : 0;
        }

        /// <summary>
        /// 单件碎片是否已持有 —— 背包里有一个就算到手。集齐三件后服务端会自动扣碎片并解锁皮肤，
        /// 所以皮肤已解锁时这三件都会变回未持有；此时整窗按「已集齐」处理（见 <see cref="IsSkinUnlocked"/>）。
        /// </summary>
        private bool IsPartOwned(int index)
        {
            if (IsSkinUnlocked)
            {
                return true;
            }

            var itemCfgID = GetPartItemCfgID(index);
            return itemCfgID > 0 && (StorageMeta?.GetItemNum(itemCfgID) ?? 0) > 0;
        }

        /// <summary>单件碎片的图标 DisplayKey。取不到配置或字段为空时返回空串，调用方据此保留占位图。</summary>
        private string GetPartIconDK(int index)
        {
            var itemCfgID = GetPartItemCfgID(index);
            return itemCfgID > 0 ? CItem.I(itemCfgID)?.DKIcon ?? "" : "";
        }

        /// <summary>进阶皮肤本身是否已解锁。碎片集齐会被自动扣掉，只能靠皮肤来判「已完成」。</summary>
        private bool IsSkinUnlocked =>
            Data.heroSkinCfgID > 0 && (HeroMeta?.IsSkinCanUse(Data.heroSkinCfgID) ?? false);

        private HeroMeta HeroMeta => G.Player?.GetMeta<HeroMeta>();

        private StorageMeta StorageMeta => G.Player?.GetMeta<StorageMeta>();

        #endregion

        #region 事件与点击

        private void OnRefreshHeroSkinUI(Dictionary<int, long> unlockSkins)
        {
            RefreshView();
        }

        /// <summary>背包变化。只在本窗展示的那三个碎片发生变动时才刷，避免无关道具进出也重绘。</summary>
        private void OnStorageChanged(HashSet<int> itemCfgIDs)
        {
            if (itemCfgIDs == null || itemCfgIDs.Count == 0)
            {
                return;
            }

            for (var i = 0; i < PART_COUNT; i++)
            {
                var itemCfgID = GetPartItemCfgID(i);

                if (itemCfgID > 0 && itemCfgIDs.Contains(itemCfgID))
                {
                    RefreshView();
                    return;
                }
            }
        }

        private void OnBtnCloseTrigger(GameObject go, PointerEventData data)
        {
            CloseSelf();
        }

        #endregion

        #region 绑定

        private void BindNodes()
        {
            for (var i = 0; i < PART_COUNT; i++)
            {
                mImgPartIcons[i] = GameObject.GetComponent<TFWImage>(NODE_ROWS[i] + NODE_SUB_ICON);
                mTxtPartStates[i] = GameObject.GetComponent<TFWText>(NODE_ROWS[i] + NODE_SUB_STATE);
                mGoPartLocks[i] = GameObject.FindByFullPath(NODE_ROWS[i] + NODE_SUB_LOCK);
                mGoNodeFilleds[i] = GameObject.FindByFullPath(NODE_NODE_FILLEDS[i]);
            }

            mImgProgressFill = GameObject.GetComponent<TFWImage>(NODE_PROGRESS_FILL);
            mTxtCount = GameObject.GetComponent<TFWText>(NODE_COUNT);
        }

        private void BindListeners()
        {
            UIHelper.AddListener(EventTriggerType.Click, GameObject, NODE_BTN_CLOSE, OnBtnCloseTrigger,
                out mGoBtnClose);
        }

        #endregion

        #region 常量与字段

        /// <summary>
        /// 生成器口径的界面 ID：<c>int32</c> 溢出哈希 <c>h = h * 31 + c</c>，输入是带目录前缀的名字，
        /// 即 <c>hash("Role/UIHeroSupremeSetPop") = 224710977</c>（落地时已 grep 全工程确认未撞号）。
        /// </summary>
        private const int UI_IDENTIFIER = 224710977;

        private const string PREFAB_PATH = "Assets/Res/UI/Prefab/Role/UIHeroSupremeSetPop.prefab";

        // 三件按 CHeroSkin.AdvanceCost 的下标一一对应，不再有「皮肤/头像框/头衔」的分件语义
        private const int PART_COUNT = 3;

        private const string TID_OWNED = "TXT_HeroSupremeSet_Owned";
        private const string TID_NOT_OWNED = "TXT_HeroSupremeSet_NotOwned";

        private const string NODE_BTN_CLOSE = "Root/Animation/BG/BtnClose";
        private const string NODE_PROGRESS_FILL = "Root/Animation/BG/ProgressBar/ProgressBar_Fill";
        private const string NODE_COUNT = "Root/Animation/BG/Txt_Count";

        private const string NODE_SUB_ICON = "/Img_Icon";
        private const string NODE_SUB_STATE = "/Txt_State";
        private const string NODE_SUB_LOCK = "/Img_Lock";

        /// <summary>三行的节点路径（prefab 节点名沿用旧的 Skin/Frame/Title，下标即 AdvanceCost 的下标）</summary>
        private static readonly string[] NODE_ROWS =
        {
            "Root/Animation/BG/SetRows/Row_Skin",
            "Root/Animation/BG/SetRows/Row_Frame",
            "Root/Animation/BG/SetRows/Row_Title",
        };

        private static readonly string[] NODE_NODE_FILLEDS =
        {
            "Root/Animation/BG/Node_1/Filled",
            "Root/Animation/BG/Node_2/Filled",
            "Root/Animation/BG/Node_3/Filled",
        };

        /// <summary>
        /// 「已集齐 N 件」时进度条该填到哪 —— 取值是三个节点中心在槽内的归一化位置，
        /// 让填充端头正好停在节点上而不是线性的 1/3、2/3。
        /// 算法：量稿里节点 cx 为 0.30597 / 0.5 / 0.69403，槽 cx 0.5 宽 0.56115，
        /// 故 (cx - (0.5 - 0.56115/2)) / 0.56115 = 0.154 / 0.5 / 0.846。
        /// </summary>
        private static readonly float[] FILL_AT_NODE = { 0f, 0.154f, 0.5f, 0.846f };

        private readonly bool[] mPartOwned = new bool[PART_COUNT];
        private readonly TFWImage[] mImgPartIcons = new TFWImage[PART_COUNT];
        private readonly TFWText[] mTxtPartStates = new TFWText[PART_COUNT];
        private readonly GameObject[] mGoPartLocks = new GameObject[PART_COUNT];
        private readonly GameObject[] mGoNodeFilleds = new GameObject[PART_COUNT];

        private TFWImage mImgProgressFill;
        private TFWText mTxtCount;
        private GameObject mGoBtnClose;

        #endregion
    }
}
