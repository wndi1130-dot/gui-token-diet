# the-internet.herokuapp.com — Add/Remove Elements

- 최종 확인: 2026-07-22
- 빠른 경로 버전: 2
- 대상 URL: `https://the-internet.herokuapp.com/add_remove_elements/`
- 적용 범위: 서버 API가 없는 일회성 DOM 상태의 Add/Remove Elements 테스트
- 화면예산: 0장. 버튼 존재·개수는 구조와 숫자로 검증한다.

## 생존확인

`await tab.playwright.getByRole("button", { name: "Add Element", exact: true }).count() === 1`; 아니면 레시피 실행을 중단하고 `domSnapshot()`으로 즉시 재정찰한다.

## 안정 앵커

| 용도 | 앵커 | 기대값 |
|---|---|---:|
| 페이지 식별 | heading `Add/Remove Elements` | 1개 |
| 추가 동작 | role=`button`, name=`Add Element`, exact | 1개 |
| 생성 결과 | role=`button`, name=`Delete`, exact | 요청한 N개 |
| 보조 식별 | link `Elemental Selenium` | 1개 |

클래스명·DOM 위치·좌표는 저장하지 않는다.

## 빠른 경로 계약

이 레시피는 셀렉터뿐 아니라 입력·출력·검증·폴백을 함께 저장한다.

```json
{
  "input": {
    "n": "integer, 0..50"
  },
  "directUrl": "https://the-internet.herokuapp.com/add_remove_elements/",
  "output": {
    "requested": "integer",
    "initialDeleteCount": "integer",
    "added": "integer",
    "deleteCount": "integer",
    "success": "boolean"
  },
  "invariants": [
    "Add Element button count === 1",
    "0 <= initialDeleteCount <= n",
    "final deleteCount === n"
  ]
}
```

- URL이 다르면 한 번만 `goto(directUrl)`로 이동한다. URL 후보를 추측해 반복하지 않는다.
- 입력 `n`이 정수가 아니거나 `0..50` 밖이면 브라우저를 조작하기 전에 실패시킨다.
- 이미 Delete 버튼이 일부 있으면 모두 지우거나 처음부터 다시 누르지 않는다. 현재 개수를 읽고 부족한 수만 추가한다.
- 현재 개수가 요청값보다 많으면 자동 삭제하지 않고 `FAST_PATH_DIVERGED`로 정찰에 넘긴다.

## 공통 실패 처리

다음 중 하나면 빈 결과를 성공으로 반환하지 않는다.

1. 생존확인이 `false`다.
2. 고유해야 할 앵커의 `count()`가 0 또는 2 이상이다.
3. Add N회 뒤 Delete 개수가 N이 아니다.
4. 현재 Delete 개수가 요청 N보다 많다.

실패 시 순서:

1. 마지막 정상 URL·요청 N·완료 클릭 수·현재 Delete 개수를 `lastGood`으로 남긴다.
2. 진행 상태를 지우는 reload를 먼저 하지 않는다. 현재 DOM에서 실패 지점을 확인한다.
3. `tab.playwright.domSnapshot()` 전체를 그대로 출력하지 말고 `Add Element`·`Delete` 일치 주변만 발췌한다.
4. 실제 `role`·접근성 이름·보이는 텍스트로 앵커를 다시 잡는다.
5. 성공한 새 앵커와 확인 날짜로 이 파일을 갱신한다.
6. 같은 낡은 앵커를 재시도하지 않는다.

## 레시피 — N개 추가 후 개수 검증

사전조건: 현재 탭이 대상 URL에 있고 생존확인이 통과했다.

```js
{
  const n = 5;
  if (!Number.isInteger(n) || n < 0 || n > 50) {
    throw new Error(`INVALID_INPUT: n=${n}`);
  }

  const add = tab.playwright.getByRole("button", {
    name: "Add Element",
    exact: true,
  });

  const addCount = await add.count();
  if (addCount !== 1) {
    throw new Error(`RECIPE_STALE: expected 1 Add Element, got ${addCount}`);
  }

  const deletes = tab.playwright.getByRole("button", {
    name: "Delete",
    exact: true,
  });

  const initialDeleteCount = await deletes.count();
  if (initialDeleteCount > n) {
    throw new Error(`FAST_PATH_DIVERGED ${JSON.stringify({
      lastGood: {
        url: await tab.url(),
        requested: n,
        completedClicks: 0,
        observedDeleteCount: initialDeleteCount,
      },
      reason: "current count exceeds requested count",
    })}`);
  }

  const remaining = n - initialDeleteCount;
  let completedClicks = 0;

  try {
    for (let i = 0; i < remaining; i += 1) {
      await add.click();
      completedClicks += 1;
    }
  } catch (error) {
    const observedDeleteCount = await deletes.count();
    throw new Error(`FAST_PATH_ABORTED ${JSON.stringify({
      lastGood: {
        url: await tab.url(),
        requested: n,
        completedClicks,
        observedDeleteCount,
      },
      reason: error.message,
    })}`);
  }

  const deleteCount = await deletes.count();
  if (deleteCount !== n) {
    throw new Error(`VERIFY_FAILED ${JSON.stringify({
      lastGood: {
        url: await tab.url(),
        requested: n,
        completedClicks,
        observedDeleteCount: deleteCount,
      },
      reason: `expected ${n} Delete buttons, got ${deleteCount}`,
    })}`);
  }

  nodeRepl.write(JSON.stringify({
    requested: n,
    initialDeleteCount,
    added: completedClicks,
    deleteCount,
    success: true,
  }));
}
```

## warm-start 폴백

`FAST_PATH_DIVERGED`, `FAST_PATH_ABORTED`, `VERIFY_FAILED`에는 모두 `lastGood`이 들어 있다. 정찰 모드는 이 상태에서 이어간다.

| 필드 | 의미 |
|---|---|
| `url` | 마지막으로 정상 확인한 페이지 |
| `requested` | 목표 Delete 개수 |
| `completedClicks` | 이번 실행에서 성공한 클릭 수 |
| `observedDeleteCount` | 실패 직후 실제 구조 개수 |

폴백 판정:

- `observedDeleteCount === requested`면 추가 조작 없이 검증만 다시 한다.
- `observedDeleteCount < requested`면 새 구조에서 Add 버튼 생존을 확인하고 차이만큼만 실행한다.
- `observedDeleteCount > requested`면 자동 삭제하지 않고 사용자 목표와 현재 상태의 충돌로 보고한다.
- URL·입력·진행 수치를 유지할 수 없을 때만 reload 후 처음부터 시작한다.

## 레시피 — 초기 상태로 되돌리기

이 페이지의 상태는 현재 문서에만 있으므로 같은 URL이면 `tab.reload()` 한 번으로 초기화한다. reload 뒤 Delete 버튼이 0개인지 숫자로 확인한다.

```js
{
  await tab.reload();
  await tab.playwright.waitForLoadState({
    state: "domcontentloaded",
    timeoutMs: 15_000,
  });

  const deleteCount = await tab.playwright
    .getByRole("button", { name: "Delete", exact: true })
    .count();
  if (deleteCount !== 0) {
    throw new Error(`RESET_FAILED: expected 0 Delete buttons, got ${deleteCount}`);
  }

  nodeRepl.write(JSON.stringify({ deleteCount, success: true }));
}
```
