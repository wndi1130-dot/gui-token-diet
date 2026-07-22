# Chrome 셋업 부록 — 외부 CDP가 필요할 때만

상태: v1.0 · 일상 작업에서는 읽지 않음

로그인된 현재 브라우저를 제어할 수 있으면 그 경로를 유지한다. 이 파일은 재사용 외부 스크립트, 브라우저 기동, CDP 연결·보안·의존성 문제에만 쓴다.

## 경계

- 원격 디버깅 없이 실행 중인 평소 Chrome에 포트를 사후 추가할 수 없다.
- Chrome 136+는 기본 사용자 데이터 디렉터리의 `--remote-debugging-port`를 무시한다. 비표준 `--user-data-dir`를 함께 사용한다.
- 지속형 자동화 프로필은 최초 1회 사용자가 직접 로그인한다. 기본 프로필 복사, 쿠키 추출, 인증 우회는 하지 않는다.
- 포트는 `127.0.0.1`에만 노출하고 포트 포워딩이나 외부 방화벽 공개를 하지 않는다.
- 패키지 설치·프로필 생성·인증 이전은 자동 승인하지 않는다.

근거: [Chrome 원격 디버깅 보안 변경](https://developer.chrome.com/blog/remote-debugging-port), [Playwright CDP 연결 제한](https://playwright.dev/docs/api/class-browsertype#browser-type-connect-over-cdp).

## Windows 기동과 생존 확인

```powershell
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$profile = Join-Path $env:LOCALAPPDATA 'Codex\ChromeCDPProfile'

Start-Process -FilePath $chrome -WindowStyle Hidden -ArgumentList @(
  '--remote-debugging-address=127.0.0.1',
  '--remote-debugging-port=9333',
  "--user-data-dir=$profile"
)

Invoke-RestMethod 'http://127.0.0.1:9333/json/version' |
  Select-Object Browser, 'Protocol-Version', webSocketDebuggerUrl
```

브라우저는 사용자가 로그인·제어해야 하면 숨김 창으로 시작하지 않는다. 위 예시의 숨김 옵션은 비대화형 자동화 프로필에만 적용한다.

## 외부 스크립트 최소 골격

```js
const { chromium } = require('playwright-core');

(async () => {
  const browser = await chromium.connectOverCDP('http://127.0.0.1:9333');
  const page = browser.contexts()[0]?.pages()[0];
  if (!page) throw new Error('NO_PAGE');

  const result = await page.locator('main').evaluate((main) =>
    [...main.querySelectorAll('[data-item]')].slice(0, 20).map((el) => ({
      title: el.querySelector('h2')?.textContent?.trim() || null,
      href: el.querySelector('a')?.href || null,
    }))
  );
  if (!result.length || result.some((x) => !x.title || !x.href)) {
    throw new Error('VERIFY_FAILED');
  }
  process.stdout.write(`${JSON.stringify(result)}\n`, () => process.exit(0));
  // 연결 대상 Chrome은 browser.close()로 닫지 않는다.
})().catch((error) => {
  process.stderr.write(`${error.stack || error.message}\n`);
  process.exit(1);
});
```

사용자가 소유한 살아 있는 Chrome을 닫지 말고 연결만 해제한다.

## 의존성·CLI

- `playwright-core` 또는 완전한 `playwright`가 실제 프로젝트에 설치됐는지 먼저 확인한다. 번들 이름만 보고 존재를 가정하지 않는다.
- CLI가 이미 설치돼 있고 반복 작업의 결과 스키마가 고정됐을 때만 CLI/파일 경로를 쓴다.
- 현재 기기 버전·포트·패키지 상태는 안정 규칙이 아니다. 재현 시 `measurements.md`의 관측일과 현재 환경을 분리해 기록한다.

셋업이 두 번 실패하면 같은 기동 명령을 반복하지 말고 현재 세션의 구조 질의, API/CLI, 또는 사람의 로그인·승인 경계로 돌아간다.
