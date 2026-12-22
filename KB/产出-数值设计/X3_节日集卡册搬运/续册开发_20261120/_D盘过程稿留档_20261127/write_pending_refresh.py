from pathlib import Path
import shutil
root=Path(__file__).parent;case=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_节日集卡册搬运\续册开发_20261120')
for name in ['README.md','CURRENT_TASK.md']:
    backup=root/('入口_合流前原件_'+name)
    if not backup.exists():shutil.copyfile(case/name,backup)
text='''# 当前接管点：Unity已交回，master后续推进正在再次合流

共享Unity已逐字节还原交回leader，不再操作。D:/X3PrestigeMerge_Handbook_20261120/runtime/最终还原回执.json 九项true；9748项基线与原MVID93900a16恢复，HEAD/index/status/8016偏好精确，GameMap原命令重启，Center未动。

df !5948源2e99c69f7f71无冲突。master !5957源329fe265f281曾无冲突；19:32最终回读因master继续推进又有冲突，正在本WT真3-way吸收目标1cf97a72aa8，证据D:/X3PrestigeMerge_Handbook_20261120/master-refresh-1933。不合MR，正式开关0，不占Unity。

首轮合流已各WT导表0/双端0错/各30测试、双向零丢行。新QA32840的626秒合流交叉实机已通过：R1→R2、原书架、续轮页奖、手册首格与章奖。最终阶段标注视频在D盘runtime，整片解码0、GUI门禁通过。本片没有重跑R3/防重/重连完整流程，沿前一轮分开证据。

待完成：master最新合流导表/编译/30测试/双向审计→正常commit/push→回读冲突清除→更新现役README与reports。若卡册相关UI源码无变化，保留已经冻结源码指纹的实机证据，不重占Unity。原旧入口已另存D盘“入口_合流前原件”文件。
'''
(case/'CURRENT_TASK.md').write_text(text,encoding='utf-8');(root/'README.md').write_text(text,encoding='utf-8')
print('Pending refresh and restored shared environment durably recorded')
