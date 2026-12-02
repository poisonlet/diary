// 고친 뒤 실행: node tools/check.js
// index.html 안의 큰 <script>를 꺼내 문법 오류가 없는지 확인해요. (오류가 있으면 화면이 통째로 안 떠요)
const fs = require('fs'), path = require('path'), vm = require('vm');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
let bad = 0;
scripts.forEach((s, i) => {
  try { new vm.Script(s, { filename: `index.html#script${i}` }); }
  catch (e) { bad++; console.error(`✗ script ${i}: ${e.message}`); console.error(String(e.stack).split('\n').slice(0, 3).join('\n')); }
});
// 짧은 간격 반복(1초 미만 setInterval)이 새로 생기지 않았는지도 알려 줘요
const fast = [...html.matchAll(/setInterval\([^;]*?,\s*(\d+)\)/g)].filter(m => +m[1] >= 10 && +m[1] < 1000).map(m => m[1] + 'ms');
console.log(bad ? `문법 오류 ${bad}개` : `✓ 스크립트 ${scripts.length}개 문법 이상 없음`);
if (fast.length) console.log(`참고: 1초보다 짧은 반복 ${fast.length}개 (${fast.join(', ')}) — 꼭 필요한 것만 남겨 두세요.`);
process.exit(bad ? 1 : 0);
