# GUI Token Diet 1.0 릴리스 기록

README에 있던 1.0 변경점, 저장소 구성, 배포 ZIP 지문을 여기로 옮겼음. 측정 원본과 실패 기록은 [references/measurements.md](../references/measurements.md)에 있음.

## 1.0에서 달라진 점

- 필터 기본 출력: 작은 사실에서 JSON 260바이트 → 근거 5바이트
- 필터 회귀 테스트: 4개 → 11개(BOM, 공백, 중복, 여러 군데 걸림, UTF-8 바이트 상한 포함), 지금은 15개
- Chrome 작업 전에 늘 읽는 분량: 25,305 → 11,780바이트, 53.45% 줄었음
- CDP 준비, Windows에서 띄우는 법, 버전 정보는 필요할 때만 여는 `chrome-setup.md`로 뺐음
- snapshot이 timeout 나면 text→alt/aria/table 순으로 좁혀 다시 읽고, `partial`과 출처를 붙임
- 네트워크 없이 도는 사실 추출 fixture 3건과 릴리스 게이트를 넣었음
- 동적 UI 6/7 실패와 캔버스처럼 화면을 봐야 했던 경우도 측정 기록에 남겼음

## What changed in 1.0

- Small-fact default output: 260-byte JSON → 5-byte evidence
- Regression tests: 4 → 11, including BOM, whitespace, duplicates, ambiguity, and UTF-8 byte ceilings (15 today)
- Routine Chrome pre-read: 25,305 → 11,780 bytes, a 53.45% reduction
- CDP setup, Windows launch, versions, and dependencies moved to conditional `chrome-setup.md`
- Bounded text→alt/aria/table fallback with provenance and explicit `partial` status
- Three deterministic offline extraction fixtures and executable release gates
- Failure evidence is retained: the dynamic UI trial finished only 6/7, while one cropped screenshot found canvas clipping that structure queries missed

## 저장소 구성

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

## 배포 ZIP SHA-256

`dist/gui-token-diet-codex-v1.0.0.zip`

```text
16165EEFE538EFBE2578BC4CAC6205A5A66A13F5894755ED3083236463697326
```

PowerShell에서 확인하기 / Verify in PowerShell:

```powershell
Get-FileHash dist\gui-token-diet-codex-v1.0.0.zip -Algorithm SHA256
```
