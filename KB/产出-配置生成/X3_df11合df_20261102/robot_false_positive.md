MR !4819 机审核验（2026-11-02）

pf-robot唯一问题：声称UIBlackGoldSkinPack.prefab为空。它的报告注明仅diff、仓库体积超限。
实际GitLab /changes的该文件new_file=true但diff为空；repository/files接口显示size=397747，blob=ff175188ce1bed70c04e0b3b88aa3ddcdaeae3f7。本地提交有13136新增行完整YAML，与df11源blob完全一致。
Root/Top/Middle/BonusItems/Certificate为显式GameObject；VideoRoot为12551行的子prefab名称覆写；UIBtnPurchase为12144/13074行子prefab名称覆写。子prefab GUID存在性已由GUID闸检验通过。
因此“空文件”事实不成立，不需要修改已确认prefab。运行时未验。

发布范围补充：effect工具按GiftConst.cs文件路径给出服务端部署建议；实际本次新增行全部位于该文件248~372行的_CLIENTLOGIC_条件内，不进服务端编译。本次服务端仅HeroSkin/Item数据同步；客户端DLC。本轮未进行部署或DLC发布。
