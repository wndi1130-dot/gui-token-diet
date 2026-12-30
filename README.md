<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/brand/hero-dark.svg">
  <img src=".github/brand/hero-light.svg" alt="GUI Token Diet. 화면을 통째로 읽지 않고 필요한 조각만 꺼냄. 흐린 윤곽만 남은 큰 화면(21,116자)에서 질문에 필요한 호박색 작은 조각(95자) 하나만 떼어 낸 그림." width="100%">
</picture>

# GUI Token Diet

웹이나 데스크톱 화면을 다루는 에이전트는 스크린샷과 DOM(웹 페이지의 문서 구조)을 몇 번이고 통째로 다시 읽어서 토큰을 많이 씀. 그래서 Codex용 스킬을 만들었음. API·CLI·파일로 끝낼 수 있는 일이면 화면을 아예 열지 않고, 화면이 꼭 필요하면 질문에 맞는 근거만 잘라서 읽게 함. 성공했는지 확인하는 단계와 눈으로 봐야만 하는 확인은 줄이지 않았음.

[English](README.en.md) · [측정 기록](references/measurements.md) · [스킬 본문](SKILL.md) · [1.0 릴리스 기록](docs/release-1.0.md)

## 잰 결과

2026-07-22에 실제 사이트와 로컬 fixture로 쟀음. 질문에 답하려고 모델에 넘긴 글자 수와 맞힌 사실 수를 개선 전후로 비교했음.

| 작업 | 개선 전 | 개선 후 | 성공 |
|---|---:|---:|---:|
| 반복 웹 조작 | 화면 6장·호출 12회 | 화면 0장·호출 2회 | 유지 |
| Chrome 문서 3개 사실 | 21,116자 | 95자, -99.55% | 3/3 유지 |
| 창원시 공고 4개 사실 | 23,332자 | 180자, -99.23% | 4/4 유지 |
| 국립수목원 4개 사실 | 2,917자 | 109자, -96.26% | 4/4 유지 |
| 지연 DOM·SPA형 UI | 완주 기준선 없음 | 28,418→2,510자 | **6/7, 미통과** |

마지막 줄은 실패한 결과임. 동적 화면에서 확인 7개 중 하나가 깨졌고, 비교할 기준 경로도 끝까지 못 갔음. 그래서 동적 UI에서도 성공률이 그대로라는 근거로는 쓰지 않음.

실제 과금 토큰은 재지 않았고 글자 수와 UTF-8 바이트로 어림했음. 몇몇 사이트에서 나온 결과라서 어디서나 똑같이 나온다고 볼 수도 없음.

## 시작하기

Windows PowerShell에서 스킬 폴더로 바로 받으면 됨.

```powershell
git clone https://github.com/wndi1130-dot/gui-token-diet.git "$env:USERPROFILE\.codex\skills\gui-token-diet"
```

`dist/gui-token-diet-codex-v1.0.0.zip`을 내려받아 아래 경로가 되게 풀어도 됨. ZIP의 SHA-256은 [릴리스 기록](docs/release-1.0.md#배포-zip-sha-256)에 적어 뒀음.

```text
%USERPROFILE%\.codex\skills\gui-token-diet\SKILL.md
```

필터 스크립트만 따로 써 봐도 됨. Python 3이 있어야 하고, 찾을 사실마다 `--pattern`을 하나씩 주면 맞는 줄만 돌려줌.

```powershell
python scripts/filter_snapshot.py snapshot.txt --pattern "Minimum version" --pattern "Last updated"
```

`--json`을 붙이면 빠진 것, 겹친 것, 여러 군데 걸린 것까지 담긴 자세한 결과가 나옴. PowerShell 5.1에서 `>`로 저장한 BOM 붙은 UTF-16 스냅샷도 읽고, 못 읽는 파일이면 UTF-8로 다시 저장하라고 알려 줌.

## 일하는 방식

- 커넥터·API·CLI·파일만으로 일을 끝낼 수 있으면 GUI는 열지 않음.
- 이미 범위가 좁은 사실 1~2개는 부록도 스크립트도 안 쓰고 바로 확인함.
- DOM이나 접근성 구조가 크면 질문에 필요한 근거만 잘라서 돌려줌.
- 같은 조작을 여러 번 할 때는 한꺼번에 묶어 하고, 마지막에 믿을 만한 상태 하나만 봐서 맞는지 확인함.
- 스크린샷을 막지는 않음. 겹침, 잘림, 캔버스처럼 픽셀을 봐야만 알 수 있을 때는 필요한 부분만 찍어서 봄.
- 근거가 빠졌거나 비었거나, 같은 걸 두 번 요구했거나, 여러 군데 걸렸거나, 출력이 잘렸으면 조용히 성공으로 넘기지 않음.

## 못 하는 것

- 동적 UI에서는 통과하지 못했음(위 표의 6/7).
- 실제 과금 토큰은 재지 않았음. 글자 수와 바이트로 어림한 값만 있음.
- 캔버스가 잘린 것처럼 픽셀로만 보이는 문제는 DOM이나 접근성 구조로는 못 찾음. 그럴 때는 필요한 부분만 화면 한 장으로 봄.
- 공개 웹사이트 측정은 사이트가 바뀌면 결과도 달라져서 자동 검사에 넣지 않았고, 릴리스할 때 손으로 한 번 확인함.

## 검증

```powershell
python -m unittest discover -s scripts -p "test_*.py" -v
python scripts/run_release_evals.py
```

첫 줄은 필터 회귀 테스트 15개를 돌리고, 둘째 줄은 네트워크 없이 도는 릴리스 게이트를 돌림. 게이트에서 무엇을 보는지는 [측정 기록](references/measurements.md#결정형-릴리스-게이트)에 있음.

## 더 보기

- [references/measurements.md](references/measurements.md): 사이트별 측정 조건, 실패와 반례, 잴 때 환경
- [docs/release-1.0.md](docs/release-1.0.md): 1.0에서 바뀐 점, 저장소 구성, 배포 ZIP 지문
- [references/chrome.md](references/chrome.md), [references/chrome-setup.md](references/chrome-setup.md): Chrome 작업과 CDP 준비
- [references/hancom.md](references/hancom.md), [references/site-tools.md](references/site-tools.md): 한컴 한글과 사이트별 도구

## 라이선스

아직 라이선스를 정하지 않았음. 저장소는 공개라서 누구나 읽을 수 있지만, 라이선스를 붙이기 전까지 다시 쓸 권리는 넘기지 않음.

<sub>[귀제비](https://wndi1130-dot.github.io/)가 만들었음</sub>
