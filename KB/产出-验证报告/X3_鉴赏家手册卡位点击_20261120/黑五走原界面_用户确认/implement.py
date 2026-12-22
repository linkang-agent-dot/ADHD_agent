from pathlib import Path
ROOT=Path(__file__).parent
def edit(wt,rel,old,new):
    p=wt/'client/Assets/Scripts'/rel;raw=p.read_bytes();nl='\r\n' if b'\r\n' in raw else '\n';s=raw.decode('utf-8-sig').replace('\r\n','\n');assert s.count(old)==1,(rel,s.count(old));p.write_bytes(s.replace(old,new).replace('\n',nl).encode('utf-8'))
for tag in ('master','df'):
    wt=Path(f'D:/X3Worktrees/cardbook-sea-entry-{tag}-20261120')
    edit(wt,'UI/Player/UIPlayerInfo.cs','''                BookId = curBookId,
            });''','''                BookId = curBookId,
                KeepOriginalUI = true,
            });''')
    rel='UI/CardBook/UICardBookEntrance.cs'
    edit(wt,rel,'        public int BookId = -1;','''        public int BookId = -1;
        /// <summary>仅海域藏品入口填写，主动切节日册时仍使用原主书架和原章节详情。</summary>
        public bool KeepOriginalUI { get; set; }''')
    edit(wt,rel,'            m_TitleText = UIHelper.GetComponent<TFWText>(GameObject, "Content/ContTop/BtnSwitchRoot/Layout/Title1");','''            m_TitleText = UIHelper.GetComponent<TFWText>(GameObject, "Content/ContTop/BtnSwitchRoot/Layout/Title1");
            m_OriginalTitleFontSize = m_TitleText.fontSize;
            m_OriginalTitleBestFit = m_TitleText.resizeTextForBestFit;
            m_OriginalTitleOverflow = m_TitleText.horizontalOverflow;''')
    edit(wt,rel,'            m_TitleText.text = LocalizationMgr.Get(bookCfg.LcName);','''            m_TitleText.text = LocalizationMgr.Get(bookCfg.LcName);
            m_TitleText.fontSize = m_OriginalTitleFontSize;
            m_TitleText.resizeTextForBestFit = m_OriginalTitleBestFit;
            m_TitleText.horizontalOverflow = m_OriginalTitleOverflow;
            if (Data?.KeepOriginalUI == true)
            {
                FitOriginalTitleToOneLine();
            }''')
    edit(wt,rel,'''            UIHelper.SetImageWithDisplayKey(m_ThemeBG, bookCfg.DisplayKey2);
            UIHelper.SetImageWithDisplayKey(m_CardBookBigThemeCover, bookCfg.DisplayKey3);''','''            if (Data?.KeepOriginalUI == true)
            {
                var presentationCfg = CCardGallaryBook.I(ResolveOrdinaryEntryBookId(m_CurBookId)) ?? bookCfg;
                UIHelper.SetImageWithDisplayKey(m_ThemeBG, presentationCfg.DisplayKey2);
                UIHelper.SetImageWithDisplayKey(m_CardBookBigThemeCover, presentationCfg.DisplayKey3);
            }
            else
            {
                UIHelper.SetImageWithDisplayKey(m_ThemeBG, bookCfg.DisplayKey2);
                UIHelper.SetImageWithDisplayKey(m_CardBookBigThemeCover, bookCfg.DisplayKey3);
            }''')
    edit(wt,rel,'var cardGroupItem = new CardGroupItem(trans.gameObject, CardMgr.Instance.GetCardBookGroup(m_CurBookId, index));','var cardGroupItem = new CardGroupItem(trans.gameObject, CardMgr.Instance.GetCardBookGroup(m_CurBookId, index), keepOriginalUI: Data?.KeepOriginalUI == true);')
    edit(wt,rel,'        private void ClearSpotlightReward()','''        // 原框宽度有限；按实际字体测量单行宽度，避免节日册长标题折成两行。
        private void FitOriginalTitleToOneLine()
        {
            m_TitleText.resizeTextForBestFit = false;
            m_TitleText.horizontalOverflow = HorizontalWrapMode.Overflow;
            var settings = m_TitleText.GetGenerationSettings(Vector2.zero);
            float preferredWidth = m_TitleText.cachedTextGeneratorForLayout.GetPreferredWidth(m_TitleText.text, settings) / m_TitleText.pixelsPerUnit;
            float availableWidth = m_TitleText.rectTransform.rect.width;
            if (availableWidth > 0 && preferredWidth > availableWidth)
            {
                m_TitleText.fontSize = Mathf.Max(1, Mathf.FloorToInt(m_OriginalTitleFontSize * availableWidth / preferredWidth));
            }
        }

        private void ClearSpotlightReward()''')
    edit(wt,rel,'''        private bool TryRedirectToFestival(int bookId)
        {
            if (!IsFestivalBook(bookId))''','''        private bool TryRedirectToFestival(int bookId)
        {
            if (Data?.KeepOriginalUI == true)
            {
                return false;
            }
            if (!IsFestivalBook(bookId))''')
    edit(wt,rel,'        private UICardBookEntranceData m_Data;','''        private int m_OriginalTitleFontSize;
        private bool m_OriginalTitleBestFit;
        private HorizontalWrapMode m_OriginalTitleOverflow;
        private UICardBookEntranceData m_Data;''')
    rel='UI/CardBook/CardGroupItem.cs'
    edit(wt,rel,'public CardGroupItem(GameObject go, int cardGroupId, bool showRedPoint = true)','public CardGroupItem(GameObject go, int cardGroupId, bool showRedPoint = true, bool keepOriginalUI = false)')
    edit(wt,rel,'''                UIHelper.SetImageWithDisplayKey(m_TFWImageBkComplete, m_GroupCfg.DisplayKey2);
                UIHelper.SetImageWithDisplayKey(m_TFWImageBk, m_GroupCfg.DisplayKey1);''','''                if (keepOriginalUI)
                {
                    int bookId = CardMgr.Instance.GetCardBookIdByGroupId(cardGroupId);
                    int presentationBookId = UICardBookEntrance.ResolveOrdinaryEntryBookId(bookId);
                    var frameCfg = presentationBookId == bookId ? m_GroupCfg
                        : CCardGallaryGroup.I(CardMgr.Instance.GetCardBookGroup(presentationBookId, 0)) ?? m_GroupCfg;
                    UIHelper.SetImageWithDisplayKey(m_TFWImageBkComplete, frameCfg.DisplayKey2);
                    UIHelper.SetImageWithDisplayKey(m_TFWImageBk, frameCfg.DisplayKey1);
                }
                else
                {
                    UIHelper.SetImageWithDisplayKey(m_TFWImageBkComplete, m_GroupCfg.DisplayKey2);
                    UIHelper.SetImageWithDisplayKey(m_TFWImageBk, m_GroupCfg.DisplayKey1);
                }''')
    edit(wt,rel,'                    CardGroupId = cardGroupId,','''                    CardGroupId = cardGroupId,
                    KeepOriginalUI = keepOriginalUI,''')
    rel='UI/CardBook/UICardBook.cs'
    edit(wt,rel,'        public int CardGroupId;','''        public int CardGroupId;
        /// <summary>仅从海域藏品原主书架进入时填写，沿用原详情的普通册背景。</summary>
        public bool KeepOriginalUI { get; set; }''')
    edit(wt,rel,'''                UIHelper.SetImageWithDisplayKey(m_ThemeBG, m_CardBookCfg.DisplayKey2);
                UIHelper.SetImageWithDisplayKey(m_CardBookBigThemeCover, m_CardBookCfg.DisplayKey3);''','''                if (Data?.KeepOriginalUI == true)
                {
                    int bookId = CardMgr.Instance.GetCardBookIdByGroupId(m_GroupCfgID);
                    var presentationCfg = CCardGallaryBook.I(UICardBookEntrance.ResolveOrdinaryEntryBookId(bookId)) ?? m_CardBookCfg;
                    UIHelper.SetImageWithDisplayKey(m_ThemeBG, presentationCfg.DisplayKey2);
                    UIHelper.SetImageWithDisplayKey(m_CardBookBigThemeCover, presentationCfg.DisplayKey3);
                }
                else
                {
                    UIHelper.SetImageWithDisplayKey(m_ThemeBG, m_CardBookCfg.DisplayKey2);
                    UIHelper.SetImageWithDisplayKey(m_CardBookBigThemeCover, m_CardBookCfg.DisplayKey3);
                }''')
    print(tag,'4 source files updated; handbook/festival/config unchanged')
