---
description: 앱을 띄워서 지금 화면을 스크린샷으로 확인해요 (예: /preview 로망 방)
---
지금 앱 화면을 직접 확인해 주세요. 볼 곳: $ARGUMENTS

1. `node tools/check.js`로 문법부터 확인해요.
2. 저장소 폴더에서 `python -m http.server 8765`를 백그라운드로 띄워요.
3. Playwright(없으면 `npm i -D playwright` 후 `npx playwright install chromium`)로 `http://localhost:8765/index.html`을 1280×800으로 열어요. 위젯을 볼 때는 `?deskw=stage`, 720×540으로 열어요.
4. 4초 기다린 뒤 뜨는 편지 모달은 닫아요. 볼 곳으로 이동하는데, 집은 화면의 집 버튼을 클릭해요. 그다음 스크린샷을 찍어 직접 봐요.
5. 콘솔 오류(pageerror)가 있으면 함께 알려 줘요. 앱 변수는 window에 없으니 클릭과 DOM으로만 조작해요.
