仅移植钓鱼的配置品质触发与鱼图警报横幅：Indigo渔场读取服务端preview最高鱼Quality，Q1不显示，Q2/Q3/Q4分别显示约650/1050/1500ms，批量一批一次。横幅显示真实鱼图、品质标题及与当前网页一致的第二行短句，按品质用蓝/紫/红金样式；独立helper/partial实现，公共主文件只留生命周期和输入接点。

警报与原咬钩视频均结束才开放收线操作和时钟；结算、关闭或后续预览会清理警报。最高竿跳过走原AutoReq，不触发警报。保持现有收线难度、请求、扣饵和发奖逻辑。

用户已收窄范围：不新增飞鱼入篓、天气、运镜、全屏暗角、全屏雨/放射白线或DianJin；不改规则页。已有飞鱼入篓实现保持原样。六条新警报文案16语，土语/泰语/日语品质词已对齐仓内拍板术语。

验证：独立WT基于origin/dev_festival d3f5fb8c；离线客户端7632源/343引用，0错误、305既有编译警告；官方i18n_check增量0 ERROR/0 INFO；官方GenI18n导出回读6键×16语=96值一致。源码改动仅三个钓鱼C#文件及两份meta，Text只新增六行，不提交生成bytes。

状态：按leader要求先开Draft。共享Unity等待新顺序（19→e3→linkang-fd（远航赛运行档约1h）→本窗口），尚未取得交接，未修改共享主仓、未触发重编、未做本轮实机；普通/Q2/Q3/Q4连续实机录像及网页同阶段并排对照待该窗口完成后补充并去Draft。

证据：E:/X3FishingRareWarning_20261117（commit.json、host-hooks.patch、build-zero-size/client_compile.log、text-export-result.json、gui-evidence.json）。

发布方式：客户端DLC + Text配置；无服务端代码/协议变更，无需服务端部署重启，不改MESSAGE_VERSION。不自动合并。

补充：按真实网页200ms参考帧调整鱼图+两行文字的组合居中，以字体preferredWidth测宽并限制在450设计像素内。最新离线编译仍7632源0错/305旧警告；Bite三键独立11/11、Caption三键独立10/10，现役术语三处已对齐。当前网页参考图E:/X3FishingRareWarning_20261117/web-reference/q1..4-bite-200ms.png；仅网页参考，尚不作Unity实机证据。

最新底座：已通过2-parent合并同步df的!5679与!5701（82bf1547b2b），Text按key融合并保持所有目标原字节，只追加本MR六行。完整本地ExportTable exit0；丢行2表0、值级2表0、串列0、目标未改行真变0、资源丢失0；独立客户端7632源0错。pre-push硬拦截0，唯一结构软告警为官方新增六行各带1个空尾列，已逐行核实为空且不丢值，见audit-tsv-structure-explanation.json。相对最新df净差仍只有警报六文件。

视频顺带回归：已取得!5701两段精确LFS对象，均720×1280/24fps/61帧/2.541667s，离线解码exit0。当前共享文件与发布版SHA不一致，拿到fd/leader登记交接后，将在备份/逐字节还原约束内临时验证这两段发布版；播放无黑帧/跳帧尚待实机，不能用离线解码冒充。

零尺寸网格保护：零宽/零高不生成网格，极小高度时限制斜纹循环工作量，避免布局初帧卡死。最新提交9293498b94ef，离线客户端7632源/343引用编译0错（build-zero-size/client_compile.log）；实际Unity零尺寸探针待owner交接后执行。