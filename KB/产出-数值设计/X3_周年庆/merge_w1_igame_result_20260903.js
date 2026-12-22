const fs = require('fs');
const path = require('path');

const base = __dirname;
const oldFile = path.join(base, 'w1_igame_submit_result_20260903_before_recall.json');
const newFile = path.join(base, 'w1_igame_submit_result_20260903.json');
const oldResult = JSON.parse(fs.readFileSync(oldFile, 'utf8'));
const newResult = JSON.parse(fs.readFileSync(newFile, 'utf8'));
const replacement = newResult.results.find(x => x.activityConfigId === '102806');
const results = oldResult.results.filter(x => x.activityConfigId !== '102806');
results.unshift(replacement);
const out = path.join(base, 'w1_igame_submit_result_20260903.json');
fs.writeFileSync(out, JSON.stringify({ submittedAt: newResult.submittedAt, count: results.length, results }, null, 2) + '\n');
console.log(`MERGED count=${results.length} corrected=102806->${replacement.response.data.join(',')}`);
