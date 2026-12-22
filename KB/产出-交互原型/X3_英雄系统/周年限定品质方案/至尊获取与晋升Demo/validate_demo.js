const fs = require('fs');
const path = require('path');

const file = process.argv[2];
if (!file) throw new Error('Usage: node validate_demo.js <html>');

const html = fs.readFileSync(file, 'utf8');
const scripts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/gi)].map((match) => match[1]);
for (const script of scripts) new Function(script);

const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map((match) => match[1]);
const duplicateIds = [...new Set(ids.filter((id, index) => ids.indexOf(id) !== index))];
const selectors = [...html.matchAll(/\$\(['"]#([^'"]+)['"]\)/g)].map((match) => match[1]);
const missingSelectors = [...new Set(selectors.filter((id) => !ids.includes(id)))];
const assetRefs = [...new Set([...html.matchAll(/_assets\/[A-Za-z0-9_\-.\/]+/g)].map((match) => match[0]))];
const missingAssets = assetRefs.filter((ref) => !fs.existsSync(path.join(path.dirname(file), ref)));

const result = {
  js: 'OK',
  idCount: ids.length,
  duplicateIds,
  selectorCount: selectors.length,
  missingSelectors,
  assetRefs: assetRefs.length,
  missingAssets,
  hasThreeTabs: ['1 抽奖', '2 英雄主页', '3 专属互动'].every((text) => html.includes(text)),
};

console.log(JSON.stringify(result, null, 2));
if (duplicateIds.length || missingSelectors.length || missingAssets.length || !result.hasThreeTabs) process.exit(1);

