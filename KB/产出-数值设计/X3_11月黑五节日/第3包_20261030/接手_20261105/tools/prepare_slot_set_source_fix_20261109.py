from pathlib import Path
import json,subprocess,sys
R=Path(__file__).resolve().parents[1];D=R/'界面接手实现_20261106';N=R/'Unity实机_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
rel='client/Assets/Scripts/UI/Hero/UIHeroSupremeSetPop.cs';p=W/rel;assert p.is_file()
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()=='feature/bf-slot-v1-df-20261105'
i=D/'inspection.json';j=json.loads(i.read_text(encoding='utf-8'));j['targets'].append(str(p));j['nodes'].append({'path':'UIHeroSupremeSetPop/Root/Animation/BG/SetRows/Row_Frame/Txt_Source','parent_chain':['UIHeroSupremeSetPop','Root','Animation','BG','SetRows','Row_Frame'],'layout_owner':'Native shared popup prefab; this fix changes only source-label data binding','layout':{'actual_prefab':'C:/x3-project/client/Assets/Res/UI/Prefab/Role/UIHeroSupremeSetPop.prefab','languageKey':'TXT_HeroSupremeSet_SrcGacha','runtime_text':'福箱抽奖','reviewed_runtime':str(N/'核心_04套装.png')},'binding_review':'RefreshPart previously only assigned owned state, source labels remained static prefab defaults; optional caller context must reset fallback when cached popup reused. AdvanceCost is 5304411/5304412/82046; frame in exchange3791002, skin/title in rank reward379501.'});i.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',str(D/'gui-evidence.json'),'--phase','inspect'],check=True)
s=p.read_text(encoding='utf-8')
old='        public int heroSkinCfgID;';assert s.count(old)==1
s=s.replace(old,old+'\n        /// <summary>Optional localized source keys for the activity context, aligned with AdvanceCost.</summary>\n        public IReadOnlyList<string> partSourceKeys;')
s=s.replace('public static void Open(int heroSkinCfgID)','public static void Open(int heroSkinCfgID, IReadOnlyList<string> partSourceKeys = null)')
s=s.replace('                heroSkinCfgID = heroSkinCfgID,','                heroSkinCfgID = heroSkinCfgID,\n                partSourceKeys = partSourceKeys,')
old='            mGoPartLocks[index]?.SetActive(!owned);';assert s.count(old)==1
s=s.replace(old,'''            if (mTxtPartSources[index] != null)
            {
                var sourceKey = Data.partSourceKeys != null && index < Data.partSourceKeys.Count
                    ? Data.partSourceKeys[index] : null;
                // Always restore defaults for other callers when this cached popup is reused.
                mTxtPartSources[index].text = !string.IsNullOrEmpty(sourceKey) ? sourceKey
                    : index == 0 ? "TXT_HeroSupremeSet_SrcRank" : "TXT_HeroSupremeSet_SrcGacha";
            }

'''+old)
s=s.replace('只为加粗而绑，文案仍由 prefab 的 languageKey 提供','默认文案与 prefab 一致；活动调用方可传入本期来源 key')
p.write_text(s,encoding='utf-8')
p=W/'client/Assets/Scripts/UI/SlotMachine/UISlotMachine.V5.cs';s=p.read_text(encoding='utf-8');old='            if (mCfg?.SupremeSkinID > 0) UIHeroSupremeSetPop.Open(mCfg.SupremeSkinID);';assert s.count(old)==1
s=s.replace(old,'''            if (mCfg?.SupremeSkinID > 0) UIHeroSupremeSetPop.Open(mCfg.SupremeSkinID,
                new[] { "TXT_HeroSupremeSet_SrcRank", "Text_WonderGoddess_ShopTitle", "TXT_HeroSupremeSet_SrcRank" });''');p.write_text(s,encoding='utf-8')
print('SET_SOURCE_CONTEXT_FIX_PREPARED_IN_OWN_WT',flush=True)
