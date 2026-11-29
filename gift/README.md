# 말런 · 로망 (선물용 프로그램)

Diary의 말런 · 로망 무대만 따로 떼어 낸 바탕화면 프로그램이에요.

- 화면 파일은 이 저장소의 Diary와 같아서, Diary가 업데이트되면 같이 업데이트돼요 (`update.json`의 `giftShell` 버전 이상이면).
- 기록(호감도 등)은 받은 사람 컴퓨터에만 따로 저장돼요. Diary 기록과 섞이지 않아요.
- 만들기: 이 폴더의 `main.js` · `preload.js` · `package.json` · 아이콘 + 저장소 루트의 화면 파일(index.html, img, js, font, update.json)을 한 폴더에 모아 Electron으로 패키징해요.
