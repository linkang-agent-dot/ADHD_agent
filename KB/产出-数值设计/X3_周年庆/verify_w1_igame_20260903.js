const fs = require('fs');
const path = require('path');
const cp = require('child_process');

const base = __dirname;
const result = JSON.parse(fs.readFileSync(path.join(base, 'w1_igame_submit_result_20260903.json'), 'utf8'));
const query = 'C:/Users/linkang/.claude/skills/igame-skill/scripts/igame-query.js';
const checks = [];

for (const row of result.results) {
  const ids = row.response?.data || [];
  for (const id of ids) {
    const raw = cp.execFileSync(process.execPath, [query, 'read', 'activity/operation/getData', JSON.stringify({ id: Number(id) })], { encoding: 'utf8', maxBuffer: 10 * 1024 * 1024 });
    const response = JSON.parse(raw);
    const d = response?.data || {};
    checks.push({
      submitId: String(id),
      activityConfigId: d.activityConfigId ?? d.configId ?? null,
      status: d.status ?? null,
      startTime: d.startTime ?? null,
      endTime: d.endTime ?? null,
      acrossServer: d.acrossServer ?? null,
      acrossServerRank: d.acrossServerRank ?? null,
      serverCount: Array.isArray(d.servers) ? d.servers.flat().length : null,
      raw: response,
    });
  }
}

const out = path.join(base, 'w1_igame_verify_20260903.json');
fs.writeFileSync(out, JSON.stringify({ checkedAt: new Date().toISOString(), count: checks.length, checks }, null, 2) + '\n');
for (const c of checks) console.log(JSON.stringify({ submitId: c.submitId, activityConfigId: c.activityConfigId, status: c.status, startTime: c.startTime, endTime: c.endTime, acrossServer: c.acrossServer, acrossServerRank: c.acrossServerRank, serverCount: c.serverCount }));
console.log(`VERIFY count=${checks.length}`);
console.log(`VERIFY_RESULT ${out}`);
