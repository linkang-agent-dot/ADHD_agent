import hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent/'CardBookJump_CertPreview_重做5416';setup=json.loads((HERE/'worktree.json').read_text(encoding='utf-8'));inv=json.loads((HERE/'inventory.json').read_text(encoding='utf-8'));wt=Path(setup['wt'])
def git(*args):return subprocess.check_output(['git','-C',str(wt),*args]).decode().strip()
assert git('branch','--show-current')==setup['branch'] and git('rev-parse','HEAD')==inv['base'] and not git('status','--porcelain')
texts={f:(wt/f).read_bytes().decode('utf-8') for f in inv['files']}
for f,text in texts.items():assert text.encode()==(HERE/('df_'+Path(f).name)).read_bytes() and '\r' not in text
main,hand=inv['files'];text=texts[main]
anchor='''            if (IsDirectWindowTab(mActivityDatas[index]))
            {
'''
assert text.count(anchor)==1
text=text.replace(anchor,anchor+'''                // 恢复页签时 RefreshChildCount/ SwitchTempTab 也会同步回调；自动切换不能执行直达窗口。
                // 保留后续 SwitchTab 的普通页签落点，只有玩家点击才走下面的集卡册/钓鱼直达分支。
                if (mAutoSwitchingTab)
                {
                    return;
                }

''',1)
(wt/main).write_bytes(text.encode('utf-8'))
text=texts[hand]
old='''        private static readonly (int id, int num)[] CertPreview = { (11004, 32), (19003, 13), (7001, 11), (4302, 4) };'''
assert text.count(old)==1
text=text.replace(old,'''        // 这里只定义道具展示顺序；预览数量汇总本书 CardGallary.BpFirstGotRewards，与黑金页领取同源。
        private static readonly int[] CertPreviewOrder = { 52003, 230017, 230020, 230019, 7001, 11004 };''',1)
start=text.index('            // 黑金奖励预览（照船长通行证：权益 + 奖励格 + 付费按钮）；数值为 v1 草案占位')
end=text.index('        private void SetCertificateVisible(bool visible)',start)
replacement='''            // 预览完整黑金首得奖励，不修改 EndowHelper 的共享缓存；格子不足时先补齐，再统一绑定。
            var preview = GetCertPreviewItems();
            var slots = UIHelper.GetChild(m_GoCert, "Paper/Rewards");
            if (slots != null && slots.transform.childCount > 0)
            {
                var template = slots.transform.GetChild(0).gameObject;
                while (slots.transform.childCount < preview.Count)
                {
                    UnityEngine.Object.Instantiate(template, slots.transform, false).name = template.name;
                }
                for (var i = 0; i < slots.transform.childCount; i++)
                {
                    var slot = slots.transform.GetChild(i).gameObject;
                    var visible = i < preview.Count;
                    slot.SetActive(visible);
                    if (!visible) continue;
                    var view = slot.GetComponentInChildren<ItemUnitView>(true);
                    if (view != null) view.Refresh(preview[i].id, preview[i].num);
                }
            }
            SetCertificateVisible(true);
            // 激活证书面板后再强制布局，避免隐藏父节点下的 LayoutGroup 不参与重排。
            if (slots != null && slots.transform.childCount > 0)
            {
                FitCertPreviewRow(slots, slots.transform.GetChild(0).gameObject, preview.Count);
            }
        }

        private const int CertPreviewDesignSlots = 4;
        private const float CertPreviewTightSpacing = 16f;
        private float m_CertRewardsSpacing = -1f;

        private void FitCertPreviewRow(GameObject slots, GameObject template, int count)
        {
            var rect = (RectTransform)slots.transform;
            var layout = slots.GetComponent<UnityEngine.UI.HorizontalLayoutGroup>();
            if (layout != null)
            {
                if (m_CertRewardsSpacing < 0f) m_CertRewardsSpacing = layout.spacing;
                // 现役 prefab 的横排组件被禁用，四格是手摆位置；启用后克隆格才不会叠在模板位置。
                // 模板本身缩放为 0.62，布局和行宽计算都按这个实际尺寸，避免重复缩小图标。
                layout.enabled = true;
                layout.childScaleWidth = true;
                layout.spacing = count > CertPreviewDesignSlots ? CertPreviewTightSpacing : m_CertRewardsSpacing;
            }
            var templateRect = (RectTransform)template.transform;
            var slotWidth = templateRect.rect.width * Mathf.Abs(templateRect.localScale.x);
            var spacing = layout != null ? layout.spacing : 0f;
            var padding = layout != null ? layout.padding.horizontal : 0;
            var total = padding + count * slotWidth + Mathf.Max(0, count - 1) * spacing;
            var scale = rect.rect.width > 0f && total > rect.rect.width ? rect.rect.width / total : 1f;
            rect.localScale = new Vector3(scale, scale, 1f);
            UnityEngine.UI.LayoutRebuilder.ForceRebuildLayoutImmediate(rect);
        }

        /// <summary>汇总当前册全部藏品的黑金首得奖励，与是否已收集/已领取无关。</summary>
        private List<(int id, long num)> GetCertPreviewItems()
        {
            var sum = new Dictionary<int, long>();
            var firstSeen = new List<int>();
            foreach (var groupId in m_Groups)
            {
                foreach (var card in GetCards(groupId))
                {
                    var cfg = CCardGallary.I(card.CfgID);
                    if (cfg == null || cfg.BpFirstGotRewards <= 0) continue;
                    var items = EndowHelper.GetPreviewEndowItems(cfg.BpFirstGotRewards);
                    if (items == null) continue;
                    foreach (var item in items)
                    {
                        if (!sum.ContainsKey(item.itemID))
                        {
                            sum[item.itemID] = 0;
                            firstSeen.Add(item.itemID);
                        }
                        sum[item.itemID] += item.num;
                    }
                }
            }
            var seenOrder = new List<int>(firstSeen);
            int Rank(int id)
            {
                var order = System.Array.IndexOf(CertPreviewOrder, id);
                return order >= 0 ? order : CertPreviewOrder.Length + seenOrder.IndexOf(id);
            }
            firstSeen.Sort((a, b) => Rank(a).CompareTo(Rank(b)));
            var result = new List<(int id, long num)>(firstSeen.Count);
            foreach (var id in firstSeen) result.Add((id, sum[id]));
            return result;
        }

'''
text=text[:start]+replacement+text[end:]
(wt/hand).write_bytes(text.encode('utf-8'))
assert git('diff','--name-only').splitlines()==sorted(inv['files'])
assert 'ActvDirectWindowTab.Open' in (wt/main).read_text(encoding='utf-8')
report={'base':inv['base'],'branch':setup['branch'],'files':{f:hashlib.sha256((wt/f).read_bytes()).hexdigest() for f in inv['files']},'rebuilt_on_latest_df':True,'cherry_pick_used':False,'fishing_direct_branch_retained':True,'numstat':git('diff','--numstat'),'layout_adaptation':'Enable existing disabled HLG, use childScaleWidth and effective template width, rebuild after panel active'}
(HERE/'implementation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');(HERE/'implementation.diff').write_bytes(subprocess.check_output(['git','-C',str(wt),'diff']))
print(json.dumps(report,ensure_ascii=False),flush=True)
