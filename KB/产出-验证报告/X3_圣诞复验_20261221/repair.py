from resources import *
native='client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/NativeUiOnDemand.txt'
stage=next(p for p in mono if p.endswith('VideoStage.cs'))
preview=next(p for p in mono if p.endswith('HunterPreview.cs'))
ps=[native,gacha,stage,preview]
def sub(v,x,y):
 assert v.count(x)==1,(x,v.count(x))
 return v.replace(x,y)
def part(v,x,y):return v[v.index(x):v.index(y,v.index(x))]
source=git('show',df+':'+gacha).decode()
images=sorted(p[7:] for p in assets if '101711_interact_' in p and p.endswith('.png'))
assert len(images)==3
for t,ref in zip(targets,['e0fef9711fb','55a16f6f222']):
 w=wt(t)
 assert git('rev-parse',ref)==s.check_output(['git','-C',w,'rev-parse','HEAD'])
 run(w,'sparse-checkout','add','/'+native)
 old=blobs(ref,ps)
 data={p:old[p].decode() for p in ps}
 for p in ps:assert (w/p).read_bytes().replace(b'\r\n',b'\n')==old[p],p
 v=data[native]
 for path in images:
  assert path not in v and (w/'client'/path).is_file()
  lines=v.splitlines(True)
  k=max(i for i,l in enumerate(lines) if l.startswith('Assets/Res/UI/Spirits/Skin/') and l.strip()<path)
  lines.insert(k+1,path+'\n')
  v=''.join(lines)
 data[native]=v
 v=data[stage]
 v=sub(v,'        private const float PrepareTimeout', '''        // Bound this viewer's wait without cancelling the shared extraction.
        internal const float AssetWaitTimeout = 15f;
        private const float PrepareTimeout''')
 v=sub(v,'                var pending = MediaPlaybackUrlResolver','                var waitDeadline = Time.realtimeSinceStartup + AssetWaitTimeout;\n                var pending = MediaPlaybackUrlResolver')
 v=sub(v,'                    if (!Current(generation, skip, token))\n                    {\n                        wait.Cancel();','                    if (!Current(generation, skip, token) || Time.realtimeSinceStartup >= waitDeadline)\n                    {\n                        wait.Cancel();')
 data[stage]=v
 v=data[preview]
 v=sub(v,'            mPreviewWait = new CancellationTokenSource();','            mDeadline = Time.realtimeSinceStartup + MonsterMonopolyVideoStage.AssetWaitTimeout;\n            mPreviewWait = new CancellationTokenSource();')
 v=sub(v,'            if (mSurface == null || mImage.enabled)','''            // The decoder timeout starts only after the asset URL is ready.
            if (mSurface == null && mPreviewWait != null && Time.realtimeSinceStartup >= mDeadline)
            {
                Release();
                return;
            }
            if (mSurface == null || mImage.enabled)''')
 data[preview]=v
 v=data[gacha]
 x='            // 回包迟迟不到的兜底'
 y='        private void ReleaseSkinPopup()'
 v=sub(v,part(v,x,y),part(source,x,y))
 x='        private void FlushEndowItems('
 y='        private void KillSpin()'
 ins=part(source,x,y)
 ins=sub(ins,'if (quiet)\n','if (quiet && TryPopRewardTips(items))\n')
 ins=sub(ins,'                PopRewardTips(items);\n','')
 ins=sub(ins,'private static void PopRewardTips','private static bool TryPopRewardTips')
 ins=sub(ins,'                var name = CItem.I','''                // 无法完整显示的混合奖励仍走通用获得窗。
                if (item.itemType != EndowHelper.REWARD_ITEM_TYPE_ITEM)
                {
                    return false;
                }
                var name = CItem.I''')
 ins=sub(ins,'                    continue;','                    return false;')
 ins=sub(ins,'            UIHelper.PopTips(sb.ToString());','            UIHelper.PopTips(sb.ToString());\n            return true;')
 v=sub(v,part(v,x,y),ins)
 v=sub(v,'            if (IsSkipAnim)\n','            var skipped = IsSkipAnim;\n            if (skipped)\n')
 v=sub(v,'                mSpinSeq = null;\n                OnSpinDone();','                mSpinSeq = null;\n                OnSpinDone(skipped);')
 v=sub(v,'        private void OnSpinDone()\n        {\n            FlushEndowItems();','        private void OnSpinDone(bool skipped = false)\n        {\n            FlushEndowItems(skipped && IsActive && mWheelPage.activeSelf);')
 data[gacha]=v
 for p,v in data.items():(w/p).write_bytes(v.encode())
 run(w,'diff','--check','--',*ps)
 run(w,'diff','--stat','--',*ps)
