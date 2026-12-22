import hashlib,json,math,subprocess,sys
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import runtime_session2 as rs
R=Path(__file__).parent;D=rs.ROOT
state=json.loads((D/'editor-restored-private.json').read_text(encoding='utf-8'))
base=json.loads((D/'editor-before-private.json').read_text(encoding='utf-8'))
checks=json.loads((D/'restore-files.json').read_text(encoding='utf-8'))
checks.update(files_exact=all((rs.sr.REPO/p).read_bytes()==(D/'original'/p).read_bytes() for p in rs.FILES),status_exact=rs.sr.git('status','--porcelain=v1','-z','--untracked-files=all')==(D/'status-before.bin').read_bytes(),index_exact=rs.sr.git('ls-files','-s','-z')==(D/'index-before.bin').read_bytes(),head_exact=rs.sr.git('rev-parse','HEAD')==(D/'head-before.txt').read_bytes(),mvid_exact=state['mvid']==base['mvid'],helper_absent=not state['helperPresent'],edit_stable=not any(state[k] for k in ['play','compiling','sceneDirty','recording']),boot_exact=all(state['bootMatches'].values()),prefs_exact=all(state['preferenceMatches'].values()))
assert all(checks.values()),checks
receipt={'at':datetime.now().isoformat(),'checks':checks,'original_mvid':state['mvid'],'tested_mvid':'50a52394-80fa-4865-bf6a-66746bb9c4ea','files':rs.FILES,'user_manual_acceptance':'用户：我测了 / OK；直接提MR到master吧 gkd','automatic_flow':'partial only; failed second card: missing UIFirstGetCard; no complete machine acceptance'}
rs.save('最终还原回执.json',receipt)
shots=json.loads((D/'screens.json').read_text(encoding='utf-8'));font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
sheet=Image.new('RGB',(1080,math.ceil(len(shots)/3)*700),(235,237,240));dr=ImageDraw.Draw(sheet)
for i,s in enumerate(shots):
    with Image.open(s['path']) as im:
        im.load();assert im.size==(1080,1920);im.thumbnail((350,622));x=i%3*360+5;y=i//3*700;sheet.paste(im,(x,y));dr.text((x,y+628),str(i+1)+' | '+s['label'],font=font,fill='black')
sheet.save(D/'接触表_部分实机.png')
status='''用户亲自实测后明确回复“我测了”“OK”，要求直接提master。master !5953已撤Draft，交zhangli，commit c24fd61b3bbd3f6b9362662112458d5763386f68；双支最终全量编译0错，master远端SHA核对一致。未合并、未发DLC。df !5954继续Draft。

新版共享Unity加载四文件同版代码，已录到海域藏品→普通原主书架/原详情→原页选黑五1081002（六章）→原UICardBook→首卡11232601。黑五标题单行可读，六章节牌对比清楚。自动录像在第二卡详情窗缺失处中断，只有27秒部分过程；六章翻页、卡包/回收及重进自动尾段未完成，不称完整自动回归通过。用户手验OK与自动部分取证分开记账。

新版运行目录：D:/SeaOriginalRuntime_20261120_1524；视频“海域藏品选黑五_原界面完整链_实机.mp4”虽沿用原文件名，实际为部分片；见flow-results.json与接触表_部分实机.png。旧50秒视频仅历史。

主仓四文件、HEAD/index/status逐字节恢复；原MVID93900a16-a8b0-4882-9c71-d849a79f0c8a、上下文helper不存在、Edit稳定、GameBoot和原偏好一致、录屏回调移除，最终还原回执见上述运行目录。共享owner交回leader。

自动commit兼容检查成功不等于MR pf-robot详细审查。用户指出未看到新报告后，已于15:41 close/reopen !5953触发MR webhook。新版pf-robot报告现已实际出现：note903811，“AI代码审查报告 ✅ 无问题”，报告耗时1m8s；链接https://git.tap4fun.com/x3/x3-project/-/merge_requests/5953#note_903811，平台回读见review-status-latest.json。不使用旧13:56报告充当新版审查。
'''
p=R/'README.md';old=p.read_text(encoding='utf-8');p.write_text('# 当前交付与验收边界\n\n'+status+'\n\n---\n\n以下为实现背景与历史状态，最新状态以上文为准。\n\n'+old,encoding='utf-8')
report=Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md');old=report.read_text(encoding='utf-8');report.write_text('# 最新交付：用户手验OK，master进入审查\n\n'+status+'\n\n---\n\n'+old,encoding='utf-8')
manifest=R/'gui-evidence.json';m=json.loads(manifest.read_text(encoding='utf-8'));m['runtime_status']='用户手验OK并要求转master审查；自动尾段未完成，不宣称完整验收';m['user_acceptance']={'evidence':'用户：我测了 / OK / 直接提MR到master吧 gkd','decision':'提交正式master审查，保留自动回归限制'};m['recording_required']=True;m['recording']={'path':str(D/'海域藏品选黑五_原界面完整链_实机.mp4'),'capture_kind':'continuous','reviewed':False,'scope':'partial until first blackfriday card; second-card interruption'};manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
recipe=Path('C:/ADHD_agent/CodexMemory/RECIPES.md');text=recipe.read_text(encoding='utf-8');line='海域藏品原页内选黑五';
if line not in text:
    with recipe.open('a',encoding='utf-8') as f:f.write('\n- **海域藏品原页内选黑五** → 用户11-20手验OK：海域入口KeepOriginalUI上下文传到原书架/原详情，普通展示背景保留实际黑五册组数据；同步卡包选册、回收币按册配置。独立AO仍手册；4文件master !5953，自动连续尾段未验全。入口=`'+str(R/'README.md')+'`。（2026-11-20）\n')
print(json.dumps(receipt,ensure_ascii=False))
