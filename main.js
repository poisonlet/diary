// Diary — 데스크톱 프로그램 (Electron)
// 자체 창(테두리 없는 창 + 앱이 그린 제목줄) · 창 바깥에 붙는 포스트잇 메모 창
const { app, BrowserWindow, Tray, Menu, nativeImage, shell, session, ipcMain, screen, net } = require('electron');
const path = require('path');
const fs = require('fs');
const crypto = require('crypto');

/* ---------- 프로그램 안에서 업데이트 (GitHub poisonlet/diary) ----------
   화면 파일(index.html · js · img · font …)은 GitHub에서 바로 받아 바꿔 끼우고,
   프로그램 뼈대(main.js · preload.js)가 바뀐 버전이면 새 프로그램 받기 안내를 띄워요. */
const REPO_RAW = process.env.DIARY_UPDATE_URL || 'https://raw.githubusercontent.com/poisonlet/diary/main/';
const RELEASES = 'https://github.com/poisonlet/diary/releases/latest';
const SHELL_VER = require('./package.json').version;
const WWW = () => path.join(app.getPath('userData'), 'www');
const cmpVer = (a, b) => { const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number); for (let i = 0; i < 3; i++) { if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0); } return 0; };
function bundledManifest() { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'update.json'), 'utf8')); } catch (e) { return { version: SHELL_VER, files: [] }; } }
function liveManifest() { try { const m = JSON.parse(fs.readFileSync(path.join(WWW(), 'update.json'), 'utf8')); if (fs.existsSync(path.join(WWW(), 'index.html'))) return m; } catch (e) {} return null; }
// 지금 보여 줄 화면 폴더: 받아 둔 새 화면이 더 새 버전이면 그것, 아니면 프로그램에 들어 있는 것
function uiDir() { const live = liveManifest(), b = bundledManifest(); if (live && cmpVer(live.version, b.version) > 0 && cmpVer(SHELL_VER, live.shell || '0') >= 0) return WWW(); return __dirname; }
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
    if (remote.shell && cmpVer(SHELL_VER, remote.shell) < 0) { updBusy = false; updSend({ state: 'shell', current: cur, version: remote.version, notes: remote.notes || '', url: RELEASES }); return updState; }
    // 바뀐 파일만 받기 (같은 파일은 지금 쓰는 폴더에서 복사)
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
      if (done % 10 === 0) updSend({ state: 'downloading', current: cur, version: remote.version, done, total: remote.files.length });
    }
    fs.writeFileSync(path.join(tmp, 'update.json'), JSON.stringify(remote));
    fs.rmSync(WWW(), { recursive: true, force: true }); fs.renameSync(tmp, WWW());
    updBusy = false; updSend({ state: 'ready', current: cur, version: remote.version, notes: remote.notes || '' });
  } catch (e) { updBusy = false; updSend({ state: 'error', current: uiVersion(), message: String(e && e.message || e), manual }); }
  return updState;
}
ipcMain.handle('upd:check', () => checkUpdate(true));
ipcMain.handle('upd:info', () => ({ ui: uiVersion(), shell: SHELL_VER, state: updState }));
ipcMain.on('upd:apply', () => { if (win && !win.isDestroyed()) win.loadFile(path.join(uiDir(), 'index.html')); for (const [k, w] of Object.entries(wwins)) if (w && !w.isDestroyed()) w.loadFile(path.join(uiDir(), 'index.html'), { query: { deskw: k } }); });
ipcMain.on('upd:open', () => shell.openExternal(RELEASES));

app.setAppUserModelId('Diary'); // 윈도우 알림에 'Diary'로 표시
if (!app.requestSingleInstanceLock()) { app.quit(); }

let win = null, tray = null, quitting = false;
let notes = [], notesOn = true;          // 메인 화면이 보내 준 메모 목록 · 켜짐 여부
const nwins = new Map();                 // 메모 id → 메모 창
let placing = false, placeT = null;      // 프로그램이 직접 옮기는 중인지
const icon = nativeImage.createFromPath(path.join(__dirname, 'icon.png'));
const PRELOAD = path.join(__dirname, 'preload.js');
const NOTE_W = 250, NOTE_H = 230, GAP = 8;

function createWindow() {
  win = new BrowserWindow({
    width: 1500, height: 960, minWidth: 420, minHeight: 520,
    frame: false, title: 'Diary', icon, backgroundColor: '#fffcda', show: false,
    webPreferences: { contextIsolation: true, sandbox: true, spellcheck: false, preload: PRELOAD }
  });
  win.loadFile(path.join(uiDir(), 'index.html'));
  win.once('ready-to-show', () => { if (!process.argv.includes('--hidden') && !process.argv.includes('--stage')) win.show(); });
  win.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('file:')) { e.preventDefault(); shell.openExternal(url); } });
  // 닫기 = 트레이로 숨기기 (알림이 계속 오도록)
  win.on('close', e => { if (!quitting) { e.preventDefault(); win.hide(); } });
  const st = () => win && !win.isDestroyed() && win.webContents.send('win:state', { max: win.isMaximized() });
  win.on('maximize', () => { st(); layoutNotes(); });
  win.on('unmaximize', () => { st(); layoutNotes(); });
  for (const ev of ['move', 'resize']) win.on(ev, layoutNotes);
  for (const ev of ['minimize', 'hide']) win.on(ev, applyVisibility);
  for (const ev of ['restore', 'show']) win.on(ev, () => { applyVisibility(); layoutNotes(); });
}

function show() { if (!win) createWindow(); win.show(); if (win.isMinimized()) win.restore(); win.focus(); }

/* ---------- 포스트잇 창 ---------- */
const mainReady = () => win && !win.isDestroyed();
const visibleNow = () => notesOn && mainReady() && win.isVisible() && !win.isMinimized();

function noteWin(n) {
  let w = nwins.get(n.id);
  if (w && !w.isDestroyed()) return w;
  w = new BrowserWindow({
    width: n.ww || NOTE_W, height: n.wh || NOTE_H, minWidth: 190, minHeight: 150,
    frame: false, resizable: true, skipTaskbar: true, show: false, parent: win,
    minimizable: false, maximizable: false, fullscreenable: false,
    backgroundColor: '#fffcda', title: '포스트잇', icon,
    webPreferences: { contextIsolation: true, sandbox: true, spellcheck: false, preload: PRELOAD }
  });
  w.noteId = n.id;
  w.loadFile(path.join(uiDir(), 'postit.html'), { query: { id: n.id } });
  w.once('ready-to-show', () => { if (visibleNow()) w.showInactive(); });
  let mt = null;
  const moved = () => {                       // 사용자가 끌어서 옮기면 → 따로 떼어 둔 메모
    if (placing) return;
    clearTimeout(mt);
    mt = setTimeout(() => {
      if (w.isDestroyed()) return;
      const b = w.getBounds();
      const n2 = notes.find(x => x.id === w.noteId); if (n2) { n2.docked = false; n2.wx = b.x; n2.wy = b.y; }
      if (mainReady()) win.webContents.send('note:edit', { id: w.noteId, patch: { docked: false, wx: b.x, wy: b.y } });
    }, 350);
  };
  w.on('move', moved);
  w.on('resize', () => {
    if (placing) return;
    clearTimeout(mt);
    mt = setTimeout(() => {
      if (w.isDestroyed()) return;
      const b = w.getBounds();
      if (mainReady()) win.webContents.send('note:edit', { id: w.noteId, patch: { ww: b.width, wh: b.height } });
      layoutNotes();
    }, 350);
  });
  w.on('closed', () => nwins.delete(n.id));
  nwins.set(n.id, w);
  return w;
}

function sendData(n) {
  const w = nwins.get(n.id);
  if (w && !w.isDestroyed()) w.webContents.send('note:data', n);
}

function reconcile() {
  const ids = new Set(notes.map(n => n.id));
  for (const [id, w] of nwins) if (!ids.has(id)) { if (!w.isDestroyed()) w.destroy(); nwins.delete(id); }
  for (const n of notes) {
    const w = noteWin(n);
    w.setAlwaysOnTop(!!n.pin, 'floating');
    sendData(n);
  }
  layoutNotes();
  applyVisibility();
}

// 붙어 있는 메모는 메인 창 오른쪽 바깥에 차곡차곡 (자리가 없으면 왼쪽)
function layoutNotes() {
  if (!mainReady() || !nwins.size) return;
  const b = win.getBounds();
  const area = screen.getDisplayMatching(b).workArea;
  const docked = notes.filter(n => n.docked !== false);
  const wMax = Math.max(NOTE_W, ...docked.map(n => n.ww || NOTE_W));
  let side = 'right';
  if (b.x + b.width + GAP + wMax > area.x + area.width) side = (b.x - GAP - wMax >= area.x) ? 'left' : 'inside';
  let col = 0, y = b.y + 44;
  placing = true; clearTimeout(placeT);
  for (const n of docked) {
    const w = nwins.get(n.id); if (!w || w.isDestroyed()) continue;
    const ww = n.ww || NOTE_W, wh = n.wh || NOTE_H;
    if (y + wh > area.y + area.height && y > b.y + 44) { col++; y = b.y + 44; }
    let x;
    if (side === 'right') x = b.x + b.width + GAP + col * (wMax + GAP);
    else if (side === 'left') x = b.x - GAP - ww - col * (wMax + GAP);
    else x = b.x + b.width - ww - 24 - col * (wMax + GAP);
    w.setBounds({ x: Math.round(x), y: Math.round(y), width: ww, height: wh });
    y += wh + GAP;
  }
  for (const n of notes.filter(n => n.docked === false)) {
    const w = nwins.get(n.id); if (!w || w.isDestroyed()) continue;
    if (n.wx != null) w.setBounds({ x: n.wx, y: n.wy, width: n.ww || NOTE_W, height: n.wh || NOTE_H });
  }
  placeT = setTimeout(() => { placing = false; }, 400);
}

function applyVisibility() {
  const v = visibleNow();
  for (const w of nwins.values()) {
    if (w.isDestroyed()) continue;
    if (v && !w.isVisible()) w.showInactive();
    else if (!v && w.isVisible()) w.hide();
  }
}

/* ---------- 메인 화면 ↔ 프로그램 ---------- */
ipcMain.on('win', (e, c) => {
  if (!mainReady()) return;
  if (c === 'min') win.minimize();
  else if (c === 'max') win.isMaximized() ? win.unmaximize() : win.maximize();
  else if (c === 'close') win.close();
});
ipcMain.handle('win:get', () => ({ max: mainReady() && win.isMaximized() }));

ipcMain.on('notes:sync', (e, d) => {
  if (!d) return;
  notes = Array.isArray(d.notes) ? d.notes : [];
  notesOn = d.show !== false;
  reconcile();
  if (d.focus) {
    const w = nwins.get(d.focus);
    if (w && !w.isDestroyed()) setTimeout(() => { if (visibleNow()) { w.show(); w.focus(); w.webContents.send('note:focus'); } }, 250);
  }
});

// 메모 창에서 온 것 → 메인 화면으로 넘김 (메인 화면이 저장하고 다시 보내 줌)
ipcMain.on('note:edit', (e, d) => {
  const n = notes.find(x => x.id === d.id); if (n) Object.assign(n, d.patch);
  if (mainReady()) win.webContents.send('note:edit', d);
});
ipcMain.on('note:cmd', (e, d) => {
  if (d.cmd === 'hideAll') { notesOn = false; applyVisibility(); if (mainReady()) win.webContents.send('notes:shown', false); return; }
  if (d.cmd === 'drag-end') { layoutNotes(); return; }
  if (mainReady()) win.webContents.send('note:cmd', d);
});
ipcMain.on('note:ready', (e, id) => { const n = notes.find(x => x.id === id); if (n) sendData(n); });

/* ---------- 바탕화면 위젯 (먼슬리 · 컷 타이머) ---------- */
const KINDS = { month: { w: 660, h: 470, mw: 500, mh: 380, title: 'Diary 먼슬리' }, timer: { w: 290, h: 420, mw: 250, mh: 360, title: 'Diary 컷 타이머' }, stage: { w: 720, h: 540, mw: 420, mh: 320, title: '말런 · 로망' } };
const WDG_FILE = () => path.join(app.getPath('userData'), 'widget.json');
let wcfg = { month: { open: false, top: false, lock: false, b: null }, timer: { open: false, top: false, lock: false, b: null }, stage: { open: false, top: false, lock: false, b: null } };
try {
  const old = JSON.parse(fs.readFileSync(WDG_FILE(), 'utf8'));
  if (old.month || old.timer) { for (const k of Object.keys(KINDS)) wcfg[k] = Object.assign(wcfg[k], old[k] || {}); }
  else wcfg.month = Object.assign(wcfg.month, { open: !!old.open, top: !!old.top, lock: !!old.lock }); // v2.8 한 개짜리 위젯 설정 이어받기
} catch (_) {}
const wsave = () => { try { fs.writeFileSync(WDG_FILE(), JSON.stringify(wcfg)); } catch (_) {} };
const wwins = {};
const wAlive = k => wwins[k] && !wwins[k].isDestroyed();
function wState() { const o = {}; for (const k of Object.keys(KINDS)) o[k] = { open: wAlive(k), top: !!wcfg[k].top, lock: !!wcfg[k].lock }; return o; }
function sendW() { const st = wState(); for (const w of [win, ...Object.values(wwins)]) if (w && !w.isDestroyed()) w.webContents.send('wdg:state', st); if (tray && trayMenu) tray.setContextMenu(trayMenu()); }
function onScreen(b) { return b && b.x != null && screen.getAllDisplays().some(d => { const r = d.workArea; return b.x < r.x + r.width - 40 && b.x + b.width > r.x + 40 && b.y >= r.y - 10 && b.y < r.y + r.height - 40; }); }
function openWidget(k, user) {
  if (!KINDS[k]) return;
  if (wAlive(k)) { const x = wwins[k]; if (user) { x.show(); x.moveTop(); } else x.showInactive(); return; }
  const K = KINDS[k], c = wcfg[k], wa = screen.getPrimaryDisplay().workArea;
  let b = onScreen(c.b) ? c.b : null;
  if (!b) b = k === 'month' ? { width: K.w, height: K.h, x: wa.x + wa.width - K.w - 24, y: wa.y + 24 } : k === 'timer' ? { width: K.w, height: K.h, x: wa.x + wa.width - K.w - 24, y: wa.y + Math.min(wa.height - K.h - 24, KINDS.month.h + 40) } : { width: K.w, height: K.h, x: wa.x + 24, y: wa.y + wa.height - K.h - 24 };
  const w = new BrowserWindow({
    ...b, minWidth: K.mw, minHeight: K.mh, frame: false, title: K.title, icon, backgroundColor: '#fff5f8',
    skipTaskbar: true, alwaysOnTop: !!c.top, resizable: !c.lock, movable: !c.lock,
    minimizable: false, maximizable: false, fullscreenable: false, show: false,
    webPreferences: { contextIsolation: true, sandbox: true, spellcheck: false, preload: PRELOAD }
  });
  wwins[k] = w;
  w.loadFile(path.join(uiDir(), 'index.html'), { query: { deskw: k } });
  w.once('ready-to-show', () => { if (user) { w.show(); w.moveTop(); } else w.showInactive(); });
  w.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: 'deny' }; });
  w.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('file:')) { e.preventDefault(); shell.openExternal(url); } });
  const keep = () => { if (!w.isDestroyed()) { wcfg[k].b = w.getBounds(); wsave(); } };
  w.on('moved', keep); w.on('resized', keep);
  w.on('closed', () => { if (wwins[k] === w) delete wwins[k]; sendW(); });
  wcfg[k].open = true; wsave(); sendW();
}
function closeWidget(k) { wcfg[k].open = false; wsave(); if (wAlive(k)) wwins[k].close(); sendW(); }
ipcMain.handle('wdg:get', () => wState());
// 바탕화면에 '말런 · 로망' 바로가기 (Diary.exe --stage)
ipcMain.handle('wdg:shortcut', () => {
  try {
    const ico = path.join(app.getPath('userData'), 'stage.ico');
    try { fs.writeFileSync(ico, fs.readFileSync(path.join(__dirname, 'stage.ico'))); } catch (_) {}
    const lnk = path.join(app.getPath('desktop'), '말런 · 로망.lnk');
    const ok = shell.writeShortcutLink(lnk, 'create', { target: process.execPath, args: '--stage', icon: fs.existsSync(ico) ? ico : process.execPath, iconIndex: 0, description: 'Diary 말런 · 로망 위젯' });
    return { ok, path: lnk };
  } catch (e) { return { ok: false, error: String(e && e.message || e) }; }
});
ipcMain.on('wdg:cmd', (e, d) => {
  let k = 'month', c = d;
  if (d && typeof d === 'object') { k = d.k; c = d.c; }
  if (!KINDS[k]) return;
  const w = wwins[k];
  if (c === 'open') openWidget(k, true);
  else if (c === 'close') closeWidget(k);
  else if (c === 'toggle') wAlive(k) ? closeWidget(k) : openWidget(k, true);
  else if (c === 'top') { wcfg[k].top = !wcfg[k].top; wsave(); if (wAlive(k)) w.setAlwaysOnTop(wcfg[k].top); }
  else if (c === 'lock') { wcfg[k].lock = !wcfg[k].lock; wsave(); if (wAlive(k)) { w.setMovable(!wcfg[k].lock); w.setResizable(!wcfg[k].lock); } }
  else if (c === 'main') show();
  sendW();
});
let trayMenu = null;

/* ---------- 시작 ---------- */
app.on('second-instance', (e, argv) => { if (argv && argv.includes('--stage')) openWidget('stage', true); else show(); });
app.whenReady().then(() => {
  session.defaultSession.setPermissionRequestHandler((wc, perm, cb) => cb(['notifications', 'clipboard-sanitized-write', 'clipboard-read'].includes(perm)));
  session.defaultSession.setPermissionCheckHandler((wc, perm) => ['notifications', 'clipboard-sanitized-write'].includes(perm));
  createWindow();
  setTimeout(() => checkUpdate(false), 8000);
  setInterval(() => checkUpdate(false), 10 * 60e3);
  setTimeout(() => { for (const k of Object.keys(KINDS)) if (wcfg[k].open || (k === 'stage' && process.argv.includes('--stage'))) openWidget(k, k === 'stage' && process.argv.includes('--stage')); }, 1200);
  tray = new Tray(icon.resize({ width: 16, height: 16 }));
  tray.setToolTip('Diary');
  const startup = () => app.getLoginItemSettings().openAtLogin;
  const menu = () => Menu.buildFromTemplate([
    { label: 'Diary 열기', click: show },
    { label: '먼슬리 위젯', type: 'checkbox', checked: wAlive('month'), click: () => (wAlive('month') ? closeWidget('month') : openWidget('month', true)) },
    { label: '컷 타이머 위젯', type: 'checkbox', checked: wAlive('timer'), click: () => (wAlive('timer') ? closeWidget('timer') : openWidget('timer', true)) },
    { label: '말런 · 로망 위젯', type: 'checkbox', checked: wAlive('stage'), click: () => (wAlive('stage') ? closeWidget('stage') : openWidget('stage', true)) },
    { label: '업데이트 확인', click: () => { show(); checkUpdate(true); } },
    { label: '포스트잇 보이기/숨기기', click: () => { notesOn = !notesOn; applyVisibility(); if (mainReady()) win.webContents.send('notes:shown', notesOn); } },
    { label: '윈도우 시작할 때 같이 켜기', type: 'checkbox', checked: startup(), click: m => { app.setLoginItemSettings({ openAtLogin: m.checked, args: ['--hidden'] }); tray.setContextMenu(menu()); } },
    { type: 'separator' },
    { label: '완전히 끄기', click: () => { quitting = true; app.quit(); } }
  ]);
  trayMenu = menu;
  tray.setContextMenu(menu());
  tray.on('click', show);
});
app.on('before-quit', () => { quitting = true; });
app.on('window-all-closed', () => {});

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
