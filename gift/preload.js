// 화면 ↔ 프로그램 다리 (메인 화면과 포스트잇 창이 같이 씀)
const { contextBridge, ipcRenderer } = require('electron');
const on = (ch, cb) => ipcRenderer.on(ch, (e, d) => cb(d));
contextBridge.exposeInMainWorld('diaryApp', {
  isApp: true,
  // 창 단추
  win: c => ipcRenderer.send('win', c),
  winState: () => ipcRenderer.invoke('win:get'),
  onWinState: cb => on('win:state', cb),
  // 메인 화면 쪽
  notesSync: d => ipcRenderer.send('notes:sync', d),
  onNoteEdit: cb => on('note:edit', cb),
  onNoteCmd: cb => on('note:cmd', cb),
  onNotesShown: cb => on('notes:shown', cb),
  // 포스트잇 창 쪽
  noteReady: id => ipcRenderer.send('note:ready', id),
  noteEdit: (id, patch) => ipcRenderer.send('note:edit', { id, patch }),
  noteCmd: (id, cmd) => ipcRenderer.send('note:cmd', { id, cmd }),
  onNoteData: cb => on('note:data', cb),
  onNoteFocus: cb => on('note:focus', cb),
  // 업데이트
  updCheck: () => ipcRenderer.invoke('upd:check'),
  updInfo: () => ipcRenderer.invoke('upd:info'),
  updApply: () => ipcRenderer.send('upd:apply'),
  updOpen: () => ipcRenderer.send('upd:open'),
  onUpd: cb => on('upd:status', cb),
  // 바탕화면 위젯
  wdgV: 3,
  wdgShortcut: () => ipcRenderer.invoke('wdg:shortcut'),
  // 작업 프로그램 추적
  onTrk: cb => on('trk:tick', cb),
  trkGet: () => ipcRenderer.invoke('trk:get'),
  trkSet: c => ipcRenderer.send('trk:set', c),
  wdgGet: () => ipcRenderer.invoke('wdg:get'),
  wdgCmd: c => ipcRenderer.send('wdg:cmd', c),
  onWdg: cb => on('wdg:state', cb)
});
