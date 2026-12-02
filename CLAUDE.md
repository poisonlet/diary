# CLAUDE.md — Diary · 말런 · 로망

이 저장소에서 일하는 Claude가 처음에 읽는 안내서예요. 사용자는 한국어로 말하고, 웹툰 작가예요. 답과 화면 글은 모두 한국어로 써요.

## 무엇인가

웹툰 작가용 픽셀아트 마감 다이어리이고, 같은 화면 파일이 세 곳에서 돌아가요.

1. **Diary (Windows 프로그램)**: 저장소 루트 = Electron 앱입니다. `main.js`, `preload.js`, `postit.html`이 있어요.
2. **말런 · 로망 (선물용 프로그램)**: `gift/`에 프로그램 뼈대가 있고, 화면은 루트의 `index.html`을 그대로 씁니다.
3. **claude.ai 아티팩트**: 예전에 Claude 앱에서 올리던 웹 버전이에요. Claude Code에서는 올릴 수 없고, 필요하면 Claude 앱에서 따로 해야 해요.

두 프로그램은 켜져 있는 동안 GitHub `poisonlet/diary`의 `main`에 있는 `update.json`을 보고 화면 파일을 스스로 받아요. 그래서 **커밋하고 push만 하면 사용자 컴퓨터에 업데이트가 도착**해요.

## 캐릭터 (대사 쓸 때 꼭 지키기)

- **말런**: 초록 마녀이고 **남자**예요.
  - 로망에게 존댓말을 쓰고, 로망을 "로망"이라고 불러요.
  - 조용하고 다정하며 마른 유머가 있어요. 로망을 좋아하고, 개구리를 좋아해요.
  - 말끝은 "~습니다 / ~요"예요.
- **로망**: 분홍색이고 글린다를 닮은 **남자**예요. 정장, 연미복, 넥타이, 커프스 차림을 즐겨요.
  - 말런에게 존댓말을 쓰고, 말런을 "말로"라고 불러요.
  - 표독하고 새침하며 자신감이 넘치지만 다정해요. 말런을 좋아해요.
  - "공주", "드레스" 같은 표현은 쓰지 않아요. 대신 "왕자", "정장"이라고 써요.
- 사용자를 부를 때는 "작가님"이라고 해요.

## 파일 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 앱 전체예요. CSS와 JS가 한 파일에 들어 있고, 약 6,400줄이에요. |
| `img/` | 픽셀아트예요. `sky2/` 배경, `house/` 방, `prop/` 소품, `fx/` 입자, `px/` 아이콘, `ic/` 칩 아이콘, `emo/` 감정 표시가 있어요. |
| `font/`, `js/` | 폰트(마비노기 클래식, 갈무리 등)와 외부 라이브러리예요. 라이브러리는 고치지 않아요. |
| `main.js`, `preload.js`, `postit.html`, `package.json` | Diary 프로그램 뼈대예요. |
| `gift/` | 선물용 프로그램 뼈대예요. |
| `tools/make-update.js` | `update.json`을 만들어요. |
| `tools/check.js` | 스크립트 문법을 검사해요. |
| `tools/art/` | 픽셀아트 배경을 만드는 파이썬 렌더러예요. `r3/engine.py`가 엔진이고, `outdoor3.py`는 에메랄드 시티, `rooms6.py`는 로망 방, `duo/sprites.py`는 찻잔·이젤 같은 스프라이트를 만들어요. |
| `tools/dialogue/` | 상호작용 대사의 원본(1,150여 개)이에요. 실제 앱에는 `index.html` 안 `DLG` 블록으로 들어가 있어요. |

## index.html 구조와 고치는 규칙

- 새 기능은 기존 함수를 직접 고치기보다 **덮어씌우기(wrapping)**로 붙여 왔어요. 버전마다 블록이 쌓여 있어요.
  ```js
  {const _a=act;act=function(el,e){ /* 새 동작 */ return _a.apply(this,arguments)}}
  ```
  이렇게 감싸 온 함수는 `act`, `render`, `applySky`, `houseHTML`, `playTalk`, `startTalk`, `wxNow`, `todNow`, `cactsHTML`, `charAct`, `sfx`, `chVoice`예요.
- **새 JS 블록**은 `/* 할 일 칸: Enter 없이` 주석 바로 **앞**에 넣어요.
- **새 CSS**는 `<head>` 안 첫 번째 `</style>` 바로 앞이나, `/* v4.6 둘이 함께 */` 근처에 넣어요. 우선순위를 높여야 하면 `html body ...`를 앞에 붙여요.
- 블록 머리에 `/* vX.Y 무엇 */` 주석을 달아 둬요.
- 자주 쓰는 전역 함수와 값:
  - 상태·유틸: `S`(상태, `S.prefs`, `S.projects`, `S.ctimer`), `save()`, `$`, `T()`(오늘), `pick`, `esc`, `pad`, `modal(title, html)`, `closeModal()`, `island.flash(msg)`
  - 대사·캐릭터: `playTalk([[who, '대사#감정'], ...])`(who는 `'m'` 또는 `'r'`), `talkBusy`, `talkT`, `emote(who, emo)`, `chOf(who)`
  - 날씨·시간: `wxNow()`(clear, rain, snow, flower), `todNow()`(morn, noon, eve, night)
  - v4.6 이후 추가: `DLG` / `DP(key)`(대사 풀), `duoPlay`(둘이 같이 놀기), `duoAlbum`
- 감정 태그: `joy` `love` `shy` `angry` `sweat` `surprise` `question` `idea` `tear` `music` `dizzy`
- 화면 요소:
  - 무대는 `.stage`이고, 집 안이면 `.stage.house.h-m` / `.h-r`예요.
  - 캐릭터는 `.chw.who-m` / `.chw.who-r`예요.
  - 대화 말풍선은 `#tb1`(말런), `#tb2`(로망)예요.
  - 방 가구 버튼은 `.hspot2[data-act=hdo][data-k=…]`예요.
  - 바탕화면 위젯 창은 `?deskw=stage`처럼 주소에 붙는 값으로 열려요.

### 이미 겪은 함정

- 메인 스크립트의 변수는 `window`에 없어요. 그래서 브라우저 콘솔이나 Playwright `evaluate`에서는 `S`, `HACT`, `talkT`가 안 보여요. 테스트할 때는 `el.click()`로 실제 클릭을 흉내 내고, DOM(`#tb1` 글자 등)을 읽어서 확인해요.
- `window.act`는 처음 버전이라 감싼 기능이 빠져 있어요. 직접 부르지 말고 클릭으로 테스트해요.
- `MutationObserver` 안에서 `classList.add`를 하면 무한 반복이 생길 수 있어요. 먼저 `contains`로 이미 있는지 확인해요.
- 렌더링이 일어나면 캐릭터 DOM이 새로 만들어져요. 그래서 애니메이션 상태는 v4.6의 `DS` / `cl()` / `mv()`처럼 따로 기억해 뒀다가 다시 적용해요.
- 캐릭터에는 이미 `transform`, `animation`을 쓰는 동작(ride, 감정 표시)이 있어요. 같이 움직여야 하는 연출은 `translate` 속성과 JS 프레임으로 처리해요(v4.6.2 빗자루 참고).
- 이름 충돌을 조심해요. 예전에 `voice`라는 이름 때문에 앱 전체가 안 뜬 적이 있어요.

## 성능 규칙 (v4.8)

- 1초보다 짧은 `setInterval`은 새로 만들지 않아요. 상태가 바뀌는 순간(`render`, `applySky` 감싸기)에 처리해요.
- 쉬는 모드가 있어요.
  - `body.calm`: 창을 2분 동안 안 쓰고 포커스도 없을 때예요. 장식 애니메이션이 멈추고 수다가 줄어요.
  - `body.deep`: 30분이 지나면 전부 멈춰요.
  - 화면 밖에 있는 무대는 `.offv`가 붙어 멈춰요.
  - **새로 만드는 계속 도는(infinite) 장식 애니메이션은 calm 선택자 목록에 추가해요.**
- 저장은 모아서 해요. 사용 기록은 5분마다, 대사 기록은 4초 디바운스예요.
- 소리 장치(`AC`)는 10초 동안 조용하면 재워요.

## 확인하는 법

```bash
node tools/check.js                 # 문법 검사 (항상)
python -m http.server 8765          # 그리고 http://localhost:8765/index.html  (위젯: ?deskw=stage)
npm install && npm start            # Electron으로 실제 프로그램처럼 실행
```

`npm start`로 실행할 때, 사용자 컴퓨터에 받아 둔 업데이트가 저장소의 `update.json`보다 새 버전이면 그쪽 화면이 떠요. 그럴 때는 버전을 올려 다시 실행해요.

화면을 바꿨으면 스크린샷으로 직접 보고 확인해요. 픽셀아트는 `image-rendering: pixelated`를 써요.

## 새 버전 올리기

1. `node tools/check.js`로 검사해요.
2. `node tools/make-update.js 4.9.0 "바뀐 점 한 줄"`로 `update.json`을 새로 만들어요. 버전은 꼭 올려요.
3. 커밋 메시지는 한국어로 쓰고, push해요.
   ```bash
   git add -A && git commit -m "v4.9.0: …" && git push
   ```
4. 이러면 Diary와 선물용 프로그램이 업데이트를 알아서 받아요.

**프로그램 뼈대**(`main.js`, `preload.js`, `gift/main.js`)를 고쳤다면 화면 업데이트만으로는 전달되지 않아요.

1. `SHELL_MIN=새버전 node tools/make-update.js …`(선물용 프로그램은 `GIFT_MIN`)으로 만들어요.
2. 새 Windows zip을 만들어요.
   ```bash
   npx @electron/packager . Diary --platform=win32 --arch=x64 --out=dist --overwrite
   ```
   선물용은 `gift/` 뼈대에 루트의 화면 파일(`index.html`, `img`, `js`, `font`, `update.json`)을 한 폴더에 모아 같은 방식으로 패키징해요.
3. 만든 zip을 GitHub Releases에 올려요.

## 그림(픽셀아트) 다시 만들기

```bash
pip install numpy pillow
cd tools/art/r3 && python outdoor3.py   # 에메랄드 시티 배경 (시간·날씨별)
```

- 각 스크립트 안에 출력 경로가 들어 있어요. 리눅스 작업 폴더 기준(`/home/claude/app6/img/...`)이라서 쓰기 전에 저장소의 `img/`로 바꿔요.
- 사용자 취향:
  - 검정 테두리 대신 밑색에 맞춘 진한 색 테두리를 써요.
  - 2D 픽셀아트 느낌을 유지하고, 디더링을 넣어요.
  - 로망 쪽은 연핑크 파스텔이고, 말런 방은 초록·청록이에요.
  - 초록은 청록 쪽으로 26° 돌려 써요(`teal_arr`).
