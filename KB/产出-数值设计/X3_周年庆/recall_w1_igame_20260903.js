const fs = require('fs');
const path = require('path');
const cp = require('child_process');

const base = __dirname;
const source = JSON.parse(fs.readFileSync(path.join(base, 'w1_igame_submit_result_20260903.json'), 'utf8'));
const query = 'C:/Users/linkang/.claude/skills/igame-skill/scripts/igame-query.js';
const rows = [];

for (const item of source.results) {
  const ids = item.response?.data || [];
  for (const id of ids) {
    const detailRaw = cp.execFileSync(process.execPath, [query, 'read', 'activity/operation/getData', JSON.stringify({ id: Number(id) })], { encoding: 'utf8', maxBuffer: 10 * 1024 * 1024 });
    const detail = JSON.parse(detailRaw)?.data || {};
    const row = { activityConfigId: item.activityConfigId, name: item.name, id: String(id), beforeStatus: detail.status ?? null };
    if (detail.status === 2) {
      const recallRaw = cp.execFileSync(process.execPath, [query, 'write', 'activity/operation/recall', JSON.stringify({ id: Number(id) })], { encoding: 'utf8', maxBuffer: 2 * 1024 * 1024 });
      row.recall = JSON.parse(recallRaw);
      const afterRaw = cp.execFileSync(process.execPath, [query, 'read', 'activity/operation/getData', JSON.stringify({ id: Number(id) })], { encoding: 'utf8', maxBuffer: 10 * 1024 * 1024 });
      row.afterStatus = JSON.parse(afterRaw)?.data?.status ?? null;
    }
    rows.push(row);
    console.log(JSON.stringify(row));
  }
}

const out = path.join(base, 'w1_igame_recall_result_20260903.json');
fs.writeFileSync(out, JSON.stringify({ recalledAt: new Date().toISOString(), count: rows.length, rows }, null, 2) + '\n');
const bad = rows.filter(x => x.beforeStatus !== 2 || x.afterStatus !== 19);
console.log(`RECALL count=${rows.length} bad=${bad.length}`);
console.log(`RECALL_RESULT ${out}`);
process.exitCode = bad.length ? 1 : 0;
