const fs = require('fs');
const path = require('path');
const cp = require('child_process');

const payloadPath = path.join(__dirname, 'w1_igame_payload_20260904.json');
const resultPath = path.join(__dirname, 'w1_igame_submit_result_20260903.json');
const igameQuery = 'C:/Users/linkang/.claude/skills/igame-skill/scripts/igame-query.js';
const endpoint = process.env.IGAME_ENDPOINT || 'activity/add_activity/submitActivity';
const testServer = process.env.IGAME_TEST_SERVER;
const allPayload = JSON.parse(fs.readFileSync(payloadPath, 'utf8'));
const onlyId = process.env.IGAME_ONLY_ID;
const payload = onlyId ? allPayload.filter(x => x.activityConfigId === onlyId) : allPayload;
const results = [];

for (const item of payload) {
  // 按历史成功请求的实际 body：保留名称，分组 servers（字符串），展示期为 0。
  const rest = { ...item };
  const serverList = testServer ? [String(testServer)] : item.servers[0].map(String);
  const apiItem = { ...rest, previewTime: 0, endShowTime: 0, servers: [serverList] };
  // execFileSync 按单个 argv 传参；此处传数组 JSON 本身，避免被 CLI 再解析成字符串。
  const paramsJson = JSON.stringify([apiItem]);
  try {
    const raw = cp.execFileSync(process.execPath, [igameQuery, 'write', endpoint, paramsJson], {
      encoding: 'utf8',
      maxBuffer: 10 * 1024 * 1024,
    });
    let response;
    try { response = JSON.parse(raw); } catch { response = { raw }; }
    results.push({
      activityConfigId: item.activityConfigId,
      name: item.name,
      success: response?.success === true,
      response,
    });
    console.log(JSON.stringify({ activityConfigId: item.activityConfigId, success: response?.success === true, response }, null, 2));
  } catch (error) {
    results.push({
      activityConfigId: item.activityConfigId,
      name: item.name,
      success: false,
      error: String(error.stdout || error.message || error),
    });
    console.error(JSON.stringify({ activityConfigId: item.activityConfigId, success: false, error: String(error.stdout || error.message || error) }, null, 2));
  }
}

fs.writeFileSync(resultPath, JSON.stringify({ submittedAt: new Date().toISOString(), count: payload.length, results }, null, 2) + '\n');
const ok = results.filter(r => r.success).length;
console.log(`SUMMARY success=${ok} failed=${results.length - ok} total=${results.length}`);
console.log(`RESULT ${resultPath}`);
process.exitCode = ok === results.length ? 0 : 1;
