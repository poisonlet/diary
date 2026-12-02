---
description: 화면 업데이트를 검사하고 새 버전으로 올려요 (예: /release 4.9.0 말런 방 대사 추가)
---
새 버전을 올려 주세요. 인자: $ARGUMENTS (첫 단어 = 버전, 나머지 = 바뀐 점 한 줄)

1. `node tools/check.js` — 실패하면 멈추고 고칠 곳을 알려 줘요.
2. 버전이 `update.json`의 지금 버전보다 큰지 확인해요. 인자가 없으면 지금 버전의 마지막 자리를 1 올려요.
3. `node tools/make-update.js <버전> "<바뀐 점>"`
4. `git add -A && git commit -m "v<버전>: <바뀐 점>" && git push`
5. 무엇이 올라갔는지 한두 문장으로 알려 줘요. 프로그램 뼈대(main.js, preload.js, gift/main.js)가 바뀌었다면 새 zip이 필요하다고 꼭 말해 줘요.
