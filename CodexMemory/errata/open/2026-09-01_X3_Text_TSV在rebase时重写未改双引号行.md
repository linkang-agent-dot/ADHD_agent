# X3 Text TSV在rebase时重写未改双引号行

- 日期：2026-09-01
- 现象：正式命名提交经merge-backend rebase后，未改的TXT_Dialogue_DialogueTxt_30000028再次出现+30字节引号转义diff；此前单独还原后仍复发
- 根因：tsv3way的Text专用合并路径用csv.reader读取整表，再用csv.writer(QUOTE_MINIMAL)全量写回；含裸ASCII双引号的旧行被规范化，原始字节变化但27列解析值完全一致
- 处理：当前quoted形式已是writer幂等canonical表示，不再重复还原；审计应把csv解析向量相同的变化标为serialization_only_diff。若要求未改行字节稳定，必须先改driver保留原物理行，再还原数据
- 状态：已修正

- 再犯 2026-11-03：stdin查询TSV的list csv reader嵌套多写一个右括号导致SyntaxError，未执行任何查询或修改

- 再犯 2026-11-04：一次只读表查询的list(csv.reader(...))嵌套多写右括号，未执行任何查询/写入

- 再犯 2026-11-20：给CardGallaryBook尾加3列时csv.writer把现有OpenReq整体包引号并双写内层引号，虽然官方导表能读，逐字节读者会受影响
