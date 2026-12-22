from pathlib import Path
import json
P=Path(__file__).parent
proof=json.loads((P/'config_verification.json').read_text(encoding='utf-8'))
for r in proof:
 label=r['label']; target='dev_festival' if label=='df' else 'dev'
 text=f'''105609「黑五之约」拜访奖励从黑五钥匙1242改为星璃老虎机币3791001，数量按用户已确认方案：拜访10/20/30/50次四档各8枚，每消耗一张邀请函额外1枚；四档全领且7天每日5张为67枚，采购锚约$13.3732。

新建Reward组/行10560901（3791001×8）和10560902（3791001×1），ActvVisitPackReward157~160.Reward指10560901，ActvVisitPack5610.InvationReward指10560902。StageReward10仅5610使用。保留原Reward2097/2098及seq16151087/16151088，避免将来共享引用被连带修改。未采用原位改老Reward或逐笔取整6/1，后者全期价值下降14.18%，用户选8/1后下降约2.55%。

diff仅三张TSV、7增5删；门槛、每日邀请函5张、Pack211173本体和活动排期均不变。git grep数字撞号经字段核对均不是额外Reward引用。dev从df使用官方row_sync逐字节搬行，7行一致。

验证：本人WT完整官方ExportTable.export_tables，exit0，protoc/localization/MD5三签名齐，0错误，{r['warning_count']}条警告（详见回执）。命令：python -X utf8 -u <KB任务目录>/run_official_export.py {label}；cwd={r['worktree']}/gdconfig/Tools/table_exporter；输入为本WT/gdconfig/tsv，X3_CLIENT_ROOT指本WT/client；日志={r['export_log']}。提交={r['commit']}。只提交TSV，导表产物均在D:/X3Export隔离目录。

价值对账：主力付费包同价位$4.99分别20钥匙/25币，1钥匙=1.25币；旧55钥匙=$13.7225，新67币=$13.3732，差−$0.3493/−2.5455%。这是人均全领奖理论上限，实际人数N未知，全服新增发放量表达式67×N，不声称已核全服总量。用户明确批准8/1配置方案；独立验收清单中的seq从1/P2 QA引用/实际人数敞口三条旧规则冲突另记KB，未冒称独立清单全绿。官方X3规则为组内seq连续，新组单行均通过，DropPara10000、DisplayOrder1，引用链实际存在。

发布方式：配置MR → {target}，待用户合并；须在2026-11-30活动开启前完成配置热更。未触发jolt/Jenkins，未执行热更，未碰共享Unity，不涉及客户端或服务端代码/协议变更。MR提交不等于已上线。
'''
 (P/f'{label}_mr_description.md').write_text(text,encoding='utf-8')
 print(label,'description ready',r['commit'])
