# GUI Token Diet 1.0

웹·데스크톱 에이전트의 화면·DOM 토큰 낭비를 줄이되 성공 검증과 필요한 시각 확인을 보존하는 Codex 스킬입니다.

A Codex skill that reduces screenshot and DOM token waste while preserving success checks and genuinely visual verification.

## 한국어

### 원리

- 목적별 커넥터·API·CLI·파일 경로가 작업 전체를 끝내면 GUI를 열지 않습니다.
- 이미 제한된 1~2개 사실은 부록과 스크립트 없이 직접 확인합니다.
- 큰 DOM·접근성 구조는 질문별 근거만 제한 반환합니다.
- 반복 조작은 묶고 마지막에 권위 있는 상태 하나로 검증합니다.
- 스크린샷을 금지하지 않습니다. 겹침·잘림·캔버스처럼 픽셀만 답할 수 있을 때 필요한 영역만 봅니다.
- 누락·빈 근거·중복 요구·다중 일치·잘린 출력은 무음 성공으로 처리하지 않습니다.

### 1.0에서 달라진 점

- 필터 기본 출력: 작은 사실에서 JSON 260바이트 → 근거 5바이트
- 필터 회귀 테스트: 4개 → 11개(BOM, 공백, 중복, 모호성, UTF-8 바이트 상한 포함), 지금은 15개
- Chrome 일상 선행 읽기: 25,305 → 11,780바이트, **53.45% 감소**
- CDP·Windows 기동·버전 정보는 조건부 `chrome-setup.md`로 분리
- snapshot timeout 시 text→alt/aria/table 제한 폴백과 `partial`·출처 표시
- 네트워크 없는 사실추출 fixture 3건과 릴리스 게이트 추가
- 성공 사례뿐 아니라 동적 UI 6/7 실패와 캔버스 시각 예외도 측정 기록에 포함

### 실측

| 작업 | 개선 전 | 개선 후 | 성공 |
|---|---:|---:|---:|
| 반복 웹 조작 | 화면 6장·호출 12회 | 화면 0장·호출 2회 | 유지 |
| Chrome 문서 3개 사실 | 21,116자 | 95자, -99.55% | 3/3 유지 |
| 창원시 공고 4개 사실 | 23,332자 | 180자, -99.23% | 4/4 유지 |
| 국립수목원 4개 사실 | 2,917자 | 109자, -96.26% | 4/4 유지 |
| 지연 DOM·SPA형 UI | 완주 기준선 없음 | 28,418→2,510자 | **6/7, 미통과** |

문자·UTF-8 바이트는 관측 가능한 대리지표이며 정확한 과금 토큰이 아닙니다. 개별 사이트 결과를 보편 성능으로 일반화하지 않습니다.

### 설치

```powershell
git clone https://github.com/wndi1130-dot/gui-token-diet.git "$env:USERPROFILE\.codex\skills\gui-token-diet"
```

또는 `dist/gui-token-diet-codex-v1.0.0.zip`을 내려받아 다음 경로가 되도록 풉니다.

```text
%USERPROFILE%\.codex\skills\gui-token-diet\SKILL.md
```

### 구성

```text
gui-token-diet/
├── SKILL.md
├── agents/openai.yaml
├── evals/
│   ├── evals.json
│   └── offline_fixtures.json
├── references/
│   ├── chrome.md
│   ├── chrome-setup.md
│   ├── hancom.md
│   ├── measurements.md
│   ├── recipe-the-internet.md
│   └── site-tools.md
├── scripts/
│   ├── filter_snapshot.py
│   ├── run_release_evals.py
│   └── test_filter_snapshot.py
└── dist/gui-token-diet-codex-v1.0.0.zip
```

### 검증

```powershell
python -m unittest discover -s scripts -p "test_*.py" -v
python scripts/run_release_evals.py
```

배포 ZIP SHA-256:

```text
16165EEFE538EFBE2578BC4CAC6205A5A66A13F5894755ED3083236463697326
```

`scripts/filter_snapshot.py`는 BOM이 있는 UTF-16(PowerShell 5.1 `>` 저장 포함) 스냅샷도 읽고, 해독할 수 없으면 UTF-8로 다시 저장하라는 안내를 붙입니다.

## English

### How it works

- Finish through a purpose-built connector, API, CLI, or file path before opening a GUI.
- Bypass appendices and scripts for one or two facts in already bounded text.
- Return bounded, question-specific evidence instead of repeated full DOM or accessibility dumps.
- Batch repeated actions and verify once with an authoritative state signal.
- Keep screenshots for visual-only facts such as clipping, overlap, canvas content, and rendered layout.
- Fail visibly on missing, empty, duplicate, ambiguous, or truncated evidence.

### What changed in 1.0

- Small-fact default output: 260-byte JSON → 5-byte evidence
- Regression tests: 4 → 11, including BOM, whitespace, duplicates, ambiguity, and UTF-8 byte ceilings (15 today)
- Routine Chrome pre-read: 25,305 → 11,780 bytes, a **53.45% reduction**
- CDP setup, Windows launch, versions, and dependencies moved to conditional `chrome-setup.md`
- Bounded text→alt/aria/table fallback with provenance and explicit `partial` status
- Three deterministic offline extraction fixtures and executable release gates
- Failure evidence is retained: the dynamic UI trial finished only 6/7, while one cropped screenshot found canvas clipping that structure queries missed

Characters and UTF-8 bytes are observable payload proxies, not exact billed-token telemetry. Results from individual sites are not universal guarantees.

### Install

```powershell
git clone https://github.com/wndi1130-dot/gui-token-diet.git "$env:USERPROFILE\.codex\skills\gui-token-diet"
```

Alternatively, extract `dist/gui-token-diet-codex-v1.0.0.zip` so the final path is:

```text
%USERPROFILE%\.codex\skills\gui-token-diet\SKILL.md
```

### Validate

```powershell
python -m unittest discover -s scripts -p "test_*.py" -v
python scripts/run_release_evals.py
```

Distribution ZIP SHA-256:

```text
16165EEFE538EFBE2578BC4CAC6205A5A66A13F5894755ED3083236463697326
```

`scripts/filter_snapshot.py` also reads BOM-marked UTF-16 snapshots (including PowerShell 5.1 `>` redirects), and tells you to re-save as UTF-8 when it cannot decode a file.

## License

No license has been granted yet. The repository is publicly readable, but reuse rights remain reserved until a license is added.
