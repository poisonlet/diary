# Diary

말런 · 로망과 함께 쓰는 웹툰 작가용 픽셀 마감 다이어리 (Windows 프로그램 · Electron).

- 대시보드 · 먼슬리 · 위클리 · 루틴 · 원고 마감(하루 평균 컷수 계산)
- 반복 일정(매주/매달) · 윈도우 알림 · 창 옆에 붙는 포스트잇 메모

## 실행

```bash
npm install
npm start
```

## Windows 프로그램 만들기

```bash
npx @electron/packager . Diary --platform=win32 --arch=x64 --out=dist --overwrite
```

## 사용한 재료

Pretendard (OFL) · 갈무리 Galmuri (OFL) · Fluent Emoji (MIT) · pixelarticons (MIT) · Phosphor Icons (MIT) · OpenMoji (CC BY-SA 4.0) · NES.css (MIT) · GSAP · Rough.js · Rough Notation · JsBarcode · canvas-confetti · Paper Shaders

배너와 캐릭터 그림(`img/banner.gif`, `img/witch*.png`, `img/pink*.png`)의 저작권은 작가에게 있어요.

## 새 버전 올리는 법 (프로그램 안 업데이트)

1. 화면 파일(`index.html`, `js/`, `img/` …)을 고쳐요.
2. `node tools/make-update.js 2.4.1 "바뀐 점"` 으로 `update.json`을 새로 만들어요.
3. 커밋하고 `main`에 올리면, 켜져 있는 Diary가 6시간 안에(또는 설정 → 업데이트 확인을 누르면 바로) 새 화면을 받아요.

`main.js`·`preload.js`처럼 프로그램 뼈대를 고친 경우에는 `SHELL_MIN=새버전`으로 만들고, GitHub Releases에 새 Windows zip을 올려 주세요. 프로그램이 "새로 받아 주세요" 안내와 함께 받으러 가기 버튼을 띄워요.

## Claude Code로 이어서 작업하기

```bash
git clone https://github.com/poisonlet/diary.git
cd diary
claude
```

`CLAUDE.md`에 캐릭터 설정, 코드 구조, 확인·배포 방법이 정리돼 있어서 Claude Code가 처음부터 이어서 작업할 수 있어요. `/release 4.9.0 바뀐 점`, `/preview 로망 방` 명령도 쓸 수 있어요.
