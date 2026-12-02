// 새 버전을 올리기 전에 실행: node tools/make-update.js 2.4.1 "바뀐 점 한 줄"
// → update.json(버전 · 화면 파일 목록 · 지문)을 만들어요. 프로그램은 이 파일을 보고 업데이트해요.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const root = path.join(__dirname, '..');
const pkg = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8'));
const version = process.argv[2] || pkg.version;
const notes = process.argv[3] || '';
// 프로그램 뼈대 파일(이게 바뀌면 새 exe가 필요) — 화면 업데이트 목록에서 빼요
const SKIP = new Set(['main.js', 'preload.js', 'package.json', 'package-lock.json', 'update.json', 'README.md', 'CLAUDE.md', '.gitignore', 'icon.ico']);
const SKIPDIR = new Set(['node_modules', 'dist', 'tools', '.git', '.github', '.claude', 'gift']);
const files = [];
(function walk(dir, rel) {
  for (const n of fs.readdirSync(dir).sort()) {
    const p = path.join(dir, n), r = rel ? rel + '/' + n : n, st = fs.statSync(p);
    if (st.isDirectory()) { if (!SKIPDIR.has(n)) walk(p, r); continue; }
    if (!rel && SKIP.has(n)) continue;
    if (n.endsWith('.zip')) continue;
    files.push({ path: r, size: st.size, sha256: crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex') });
  }
})(root, '');
const shell = (() => { try { return JSON.parse(fs.readFileSync(path.join(root, 'update.json'), 'utf8')).shell; } catch (e) { return pkg.version; } })();
const out = { version, shell: process.env.SHELL_MIN || shell || pkg.version, giftShell: process.env.GIFT_MIN || '1.0.0', notes, date: new Date().toISOString().slice(0, 10), files };
fs.writeFileSync(path.join(root, 'update.json'), JSON.stringify(out, null, 1));
console.log(`update.json → v${version} · 파일 ${files.length}개 · 필요한 프로그램 v${out.shell}+`);
