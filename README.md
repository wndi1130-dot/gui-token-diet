# GUI Token Diet

웹·데스크톱 에이전트의 스크린샷·DOM 토큰 낭비를 줄이는 검증 우선 Codex 스킬입니다.

A verification-first Codex skill that reduces screenshot and DOM token waste in web and desktop agents.

## 한국어

### 무엇을 해결하나요?

에이전트가 `화면 촬영 → 수정 → 재촬영` 루프에 빠지지 않도록 가장 저렴하면서도 검증 가능한 경로를 먼저 선택합니다.

- API·CLI·파일·목적별 커넥터가 있으면 GUI보다 우선합니다.
- 전체 DOM이나 접근성 트리를 반복 출력하지 않고 질문별 정확 근거만 반환합니다.
- 여러 조작은 묶어서 실행하고 마지막에 권위 있는 상태 하나로 검증합니다.
- 스크린샷을 금지하지 않습니다. 겹침·잘림·캔버스처럼 실제 시각 판단이 필요할 때만 제한적으로 사용합니다.
- 필수 사실 누락, 빈 결과, 잘린 출력은 성공으로 처리하지 않습니다.

### 실측 결과

| 작업 | 개선 전 | 개선 후 | 성공률 |
|---|---:|---:|---:|
| 반복 웹 조작 | 스크린샷 6장·호출 12회 | 스크린샷 0장·호출 2회 | 성공 유지 |
| Chrome 공식 문서 3개 사실 | 21,116자 | 95자, **99.55% 감소** | 3/3 유지 |
| 창원시 공공기관 공고 4개 사실 | 23,332자 | 180자, **99.23% 감소** | 4/4 유지 |

정확한 과금 토큰이 아니라 실제 모델 입력 후보인 문자·UTF-8 바이트를 측정했습니다. 개별 사이트 결과를 모든 웹사이트의 보편 성능으로 일반화하지 않습니다.

### 설치

저장소를 Codex 스킬 폴더로 복제합니다.

```powershell
git clone https://github.com/wndi1130-dot/gui-token-diet.git "$env:USERPROFILE\.codex\skills\gui-token-diet"
```

또는 `dist/gui-token-diet-codex-v0.1.0.zip`을 내려받아 다음 위치에 압축을 풉니다.

```text
%USERPROFILE%\.codex\skills\gui-token-diet\SKILL.md
```

새 Codex 세션에서 자동으로 트리거되며, 명시적으로 `$gui-token-diet`를 호출할 수도 있습니다.

### 구성

```text
gui-token-diet/
├── SKILL.md
├── agents/openai.yaml
├── evals/evals.json
├── references/
│   ├── chrome.md
│   ├── hancom.md
│   ├── measurements.md
│   ├── recipe-the-internet.md
│   └── site-tools.md
├── scripts/
│   ├── filter_snapshot.py
│   └── test_filter_snapshot.py
└── dist/gui-token-diet-codex-v0.1.0.zip
```

### 검증

```powershell
python -m unittest -v scripts/test_filter_snapshot.py
```

배포 ZIP SHA-256:

```text
77ABD33D530BED3D9F859746938E131919CEEA18DB56813084508C4E095CEDCE
```

## English

### What does it solve?

GUI Token Diet prevents agents from getting trapped in a `screenshot → small edit → screenshot again` loop by choosing the cheapest path that still provides authoritative verification.

- Prefer purpose-built connectors, APIs, CLIs, and direct file operations over GUI automation.
- Search large DOM or accessibility snapshots internally and return only exact, question-specific evidence.
- Batch related actions and verify once with an authoritative state signal.
- Do not ban screenshots. Use them selectively for genuinely visual facts such as clipping, overlap, canvas content, or rendered layout.
- Treat missing facts, empty results, and truncated evidence as failures rather than silent success.

### Measured results

| Task | Before | After | Success |
|---|---:|---:|---:|
| Repeated web interaction | 6 screenshots, 12 calls | 0 screenshots, 2 calls | Preserved |
| Three facts from Chrome documentation | 21,116 characters | 95 characters, **99.55% reduction** | 3/3 preserved |
| Four facts from a municipal government notice | 23,332 characters | 180 characters, **99.23% reduction** | 4/4 preserved |

These measurements use characters and UTF-8 bytes as observable proxies for model input payload, not exact billed-token telemetry. Results from individual sites are not universal performance guarantees.

### Installation

Clone the repository directly into the Codex skills directory:

```powershell
git clone https://github.com/wndi1130-dot/gui-token-diet.git "$env:USERPROFILE\.codex\skills\gui-token-diet"
```

Alternatively, download `dist/gui-token-diet-codex-v0.1.0.zip` and extract it so the final path is:

```text
%USERPROFILE%\.codex\skills\gui-token-diet\SKILL.md
```

The skill supports implicit invocation in new Codex sessions and can also be called explicitly with `$gui-token-diet`.

### Validation

```powershell
python -m unittest -v scripts/test_filter_snapshot.py
```

Distribution ZIP SHA-256:

```text
77ABD33D530BED3D9F859746938E131919CEEA18DB56813084508C4E095CEDCE
```

## License

No license has been granted yet. The repository is publicly readable, but reuse rights remain reserved until a license is added.
