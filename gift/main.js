// 말런 · 로망 — 선물용 데스크톱 프로그램 (Electron)
// Diary와 같은 화면 파일을 쓰고, GitHub(poisonlet/diary)에서 같이 업데이트돼요. 기록은 이 프로그램에만 따로 저장돼요.
const { app, BrowserWindow, Tray, Menu, nativeImage, shell, session, ipcMain, screen, net } = require('electron');
const path = require('path');
const fs = require('fs');
const crypto = require('crypto');

const REPO_RAW = process.env.DIARY_UPDATE_URL || 'https://raw.githubusercontent.com/poisonlet/diary/main/';
const RELEASES = 'https://github.com/poisonlet/diary/releases/latest';
const SHELL_VER = require('./package.json').version;
const WWW = () => path.join(app.getPath('userData'), 'www');
const cmpVer = (a, b) => { const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number); for (let i = 0; i < 3; i++) { if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0); } return 0; };
const needShell = m => (m && m.giftShell) || '1.0.0';
function bundledManifest() { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'update.json'), 'utf8')); } catch (e) { return { version: '0.0.0', files: [] }; } }
function liveManifest() { try { const m = JSON.parse(fs.readFileSync(path.join(WWW(), 'update.json'), 'utf8')); if (fs.existsSync(path.join(WWW(), 'index.html'))) return m; } catch (e) {} return null; }
function uiDir() { const live = liveManifest(), b = bundledManifest(); if (live && cmpVer(live.version, b.version) > 0 && cmpVer(SHELL_VER, needShell(live)) >= 0) return WWW(); return __dirname; }
function uiVersion() { return uiDir() === __dirname ? bundledManifest().version : liveManifest().version; }
async function getBuf(url) { const r = await net.fetch(url + (url.includes('?') ? '&' : '?') + 't=' + Date.now(), { cache: 'no-store' }); if (!r.ok) throw new Error(r.status + ' ' + url); return Buffer.from(await r.arrayBuffer()); }
const sha = b => crypto.createHash('sha256').update(b).digest('hex');
let updBusy = false, updState = { state: 'idle' };
function updSend(st) { updState = st; if (win && !win.isDestroyed()) win.webContents.send('upd:status', st); }
async function checkUpdate(manual) {
  if (updBusy) return updState; updBusy = true;
  try {
    updSend({ state: 'checking', current: uiVersion() });
    const remote = JSON.parse((await getBuf(REPO_RAW + 'update.json')).toString('utf8'));
    const cur = uiVersion();
    if (cmpVer(remote.version, cur) <= 0) { updBusy = false; updSend({ state: 'latest', current: cur, manual }); return updState; }
    if (cmpVer(SHELL_VER, needShell(remote)) < 0) { updBusy = false; updSend({ state: 'shell', current: cur, version: remote.version, notes: '', url: RELEASES }); return updState; }
    const tmp = path.join(app.getPath('userData'), 'www-new');
    fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp, { recursive: true });
    const from = uiDir(); let done = 0;
    for (const f of remote.files) {
      if (f.path.includes('..') || path.isAbsolute(f.path)) throw new Error('bad path');
      const dst = path.join(tmp, f.path); fs.mkdirSync(path.dirname(dst), { recursive: true });
      let buf = null; const local = path.join(from, f.path);
      if (fs.existsSync(local)) { const b = fs.readFileSync(local); if (sha(b) === f.sha256) buf = b; }
      if (!buf) { buf = await getBuf(REPO_RAW + f.path.split('/').map(encodeURIComponent).join('/')); if (sha(buf) !== f.sha256) throw new Error('파일이 깨졌어요: ' + f.path); }
      fs.writeFileSync(dst, buf); done++;
    }
    fs.writeFileSync(path.join(tmp, 'update.json'), JSON.stringify(remote));
    fs.rmSync(WWW(), { recursive: true, force: true }); fs.renameSync(tmp, WWW());
    updBusy = false; updSend({ state: 'ready', current: cur, version: remote.version, notes: '말런 · 로망이 새로워졌어요.' });
  } catch (e) { updBusy = false; updSend({ state: 'error', current: uiVersion(), message: String(e && e.message || e), manual }); }
  return updState;
}
const load = () => win.loadFile(path.join(uiDir(), 'index.html'), { query: { deskw: 'stage', gift: '1' } });
ipcMain.handle('upd:check', () => checkUpdate(true));
ipcMain.handle('upd:info', () => ({ ui: uiVersion(), shell: SHELL_VER, state: updState }));
ipcMain.on('upd:apply', () => { if (win && !win.isDestroyed()) load(); });
ipcMain.on('upd:open', () => shell.openExternal(RELEASES));

app.setAppUserModelId('MalrunRomang');
if (!app.requestSingleInstanceLock()) { app.quit(); }
let win = null, tray = null;
const icon = nativeImage.createFromPath(path.join(__dirname, 'icon.png'));
const CFG = () => path.join(app.getPath('userData'), 'window.json');
let cfg = { top: false, lock: false, b: null };
try { cfg = Object.assign(cfg, JSON.parse(fs.readFileSync(CFG(), 'utf8'))); } catch (_) {}
const csave = () => { try { fs.writeFileSync(CFG(), JSON.stringify(cfg)); } catch (_) {} };
function onScreen(b) { return b && b.x != null && screen.getAllDisplays().some(d => { const r = d.workArea; return b.x < r.x + r.width - 40 && b.x + b.width > r.x + 40 && b.y >= r.y - 10 && b.y < r.y + r.height - 40; }); }
function state() { return { stage: { open: true, top: !!cfg.top, lock: !!cfg.lock } }; }
function sendState() { if (win && !win.isDestroyed()) win.webContents.send('wdg:state', state()); if (tray) tray.setContextMenu(menu()); }
function create() {
  const wa = screen.getPrimaryDisplay().workArea;
  const b = onScreen(cfg.b) ? cfg.b : { width: 720, height: 540, x: wa.x + wa.width - 744, y: wa.y + wa.height - 564 };
  win = new BrowserWindow({
    ...b, minWidth: 420, minHeight: 320, frame: false, title: '말런 · 로망', icon, backgroundColor: '#fff5f8',
    alwaysOnTop: !!cfg.top, resizable: !cfg.lock, movable: !cfg.lock, maximizable: false, fullscreenable: false, show: false,
    webPreferences: { contextIsolation: true, sandbox: true, spellcheck: false, preload: path.join(__dirname, 'preload.js') }
  });
  load();
  win.on('page-title-updated', e => e.preventDefault());
  win.once('ready-to-show', () => { if (!process.argv.includes('--hidden')) win.show(); else win.showInactive(); });
  win.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('file:')) { e.preventDefault(); shell.openExternal(url); } });
  const keep = () => { if (win && !win.isDestroyed()) { cfg.b = win.getBounds(); csave(); } };
  win.on('moved', keep); win.on('resized', keep);
}
function show() { if (!win || win.isDestroyed()) create(); win.show(); win.moveTop(); win.focus(); }
ipcMain.handle('wdg:get', () => state());
ipcMain.on('wdg:cmd', (e, d) => {
  const c = d && typeof d === 'object' ? d.c : d;
  if (c === 'top') { cfg.top = !cfg.top; csave(); win.setAlwaysOnTop(cfg.top); }
  else if (c === 'lock') { cfg.lock = !cfg.lock; csave(); win.setMovable(!cfg.lock); win.setResizable(!cfg.lock); }
  else if (c === 'close') { app.quit(); return; }
  sendState();
});
ipcMain.handle('win:get', () => ({ max: false }));
const startup = () => app.getLoginItemSettings().openAtLogin;
const menu = () => Menu.buildFromTemplate([
  { label: '말런 · 로망 보기', click: show },
  { label: '항상 맨 위에 두기', type: 'checkbox', checked: !!cfg.top, click: () => { cfg.top = !cfg.top; csave(); if (win) win.setAlwaysOnTop(cfg.top); sendState(); } },
  { label: '자리 고정', type: 'checkbox', checked: !!cfg.lock, click: () => { cfg.lock = !cfg.lock; csave(); if (win) { win.setMovable(!cfg.lock); win.setResizable(!cfg.lock); } sendState(); } },
  { label: '윈도우 시작할 때 같이 켜기', type: 'checkbox', checked: startup(), click: m => { app.setLoginItemSettings({ openAtLogin: m.checked, args: ['--hidden'] }); tray.setContextMenu(menu()); } },
  { label: '업데이트 확인', click: () => { show(); checkUpdate(true); } },
  { type: 'separator' },
  { label: '끄기', click: () => app.quit() }
]);
app.on('second-instance', show);
app.whenReady().then(() => {
  session.defaultSession.setPermissionRequestHandler((wc, perm, cb) => cb(['notifications'].includes(perm)));
  create();
  setTimeout(() => checkUpdate(false), 8000);
  setInterval(() => checkUpdate(false), 10 * 60e3);
  tray = new Tray(icon.resize({ width: 16, height: 16 }));
  tray.setToolTip('말런 · 로망');
  tray.setContextMenu(menu());
  tray.on('click', show);
});
app.on('window-all-closed', () => app.quit());

const TRK_TARGET = () => win;
/* ---------- 작업 프로그램 추적 (클립스튜디오 등) ---------- */
// 1분마다: 고른 프로그램이 켜져 있고, 2분 안에 키보드·마우스를 썼으면 '작업 중'으로 화면에 알려요.
const { powerMonitor } = require('electron');
const { execFile } = require('child_process');
const TRK_FILE = () => path.join(app.getPath('userData'), 'track.json');
let trk = { apps: ['CLIPStudioPaint.exe'], on: true }, trkLast = null;
try { trk = Object.assign(trk, JSON.parse(fs.readFileSync(TRK_FILE(), 'utf8'))); } catch (_) {}
const trkSave = () => { try { fs.writeFileSync(TRK_FILE(), JSON.stringify(trk)); } catch (_) {} };
function procList() {
  return new Promise(res => {
    if (process.platform !== 'win32') return res([]);
    execFile('tasklist', ['/FO', 'CSV', '/NH'], { windowsHide: true, maxBuffer: 8e6 }, (e, out) => {
      if (e) return res([]);
      res(String(out).split(/\r?\n/).map(l => (l.match(/^"([^"]+)"/) || [])[1]).filter(Boolean));
    });
  });
}
async function trkTick() {
  if (!trk.on || !trk.apps.length) return;
  const list = (await procList()).map(s => s.toLowerCase());
  const hit = trk.apps.find(a => list.includes(String(a).toLowerCase())) || null;
  const idle = powerMonitor.getSystemIdleTime();
  trkLast = { running: !!hit, app: hit, idle, active: !!hit && idle < 120, t: Date.now() };
  const w = TRK_TARGET();
  if (w && !w.isDestroyed()) w.webContents.send('trk:tick', trkLast);
}
ipcMain.handle('trk:get', () => ({ apps: trk.apps, on: trk.on, last: trkLast, platform: process.platform }));
ipcMain.on('trk:set', (e, c) => { if (c && Array.isArray(c.apps)) trk.apps = c.apps.filter(x => typeof x === 'string' && /\.exe$/i.test(x)).slice(0, 12); if (c && typeof c.on === 'boolean') trk.on = c.on; trkSave(); trkTick(); });
app.whenReady().then(() => { setTimeout(trkTick, 6000); setInterval(trkTick, 60e3); });
