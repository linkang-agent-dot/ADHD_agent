const fs = require('fs');
const vm = require('vm');
const path = process.argv[2];
if (!path) throw new Error('usage: node validate_v5.js <html>');
const html = fs.readFileSync(path, 'utf8');
const match = html.match(/<script>([\s\S]*?)<\/script>/);
if (!match) throw new Error('inline script missing');
new vm.Script(match[1]);
const localRefs = html.match(/(?:\.\.\/|_assets\/)[^"'\s)]+?\.(?:png|jpg|jpeg|webp|mp4)/gi) || [];
const required = [
  'data-screen="gacha"', 'data-screen="hero"', 'data-screen="interaction"',
  'data-interaction="drink"', 'data-interaction="whisper"', 'data-interaction="intimate"',
  'id="interactionBase"', 'id="unlockAction"', 'class="set-popup-asset"',
  'id="openSetHero"', 'id="draw"'
];
const missing = required.filter(token => !html.includes(token));
if (localRefs.length) throw new Error(`local runtime refs remain: ${localRefs.length}`);
if (missing.length) throw new Error(`required tokens missing: ${missing.join(', ')}`);
console.log(JSON.stringify({
  scriptSyntax: 'ok',
  bytes: fs.statSync(path).size,
  dataImages: (html.match(/data:image\//g) || []).length,
  dataVideos: (html.match(/data:video\//g) || []).length,
  localRefs: localRefs.length,
  requiredTokens: 'ok'
}, null, 2));
