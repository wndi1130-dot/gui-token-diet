# 한컴 부록 — 라우팅과 화면 절약

첫 경로: 일반 `.hwpx` 읽기·편집·양식 작업은 설치된 `$hwpx` 스킬로, 레거시 `.hwp`·한컴 실제 열기·변환·보안 팝업은 `$hancom-documents` 스킬로 라우팅한다.

이 파일은 두 스킬의 상세 절차를 복제하지 않는다. CORE의 등급을 이 PC의 실제 한컴 경로에 연결하고, GUI를 열어야 하는 경계와 현재 로컬 상태만 기록한다.

## 확장자·요청별 첫 경로

| 입력·요청 | 첫 경로 | GUI 사용 |
|---|---|---:|
| `.hwpx` 텍스트·표 읽기 | `$hwpx` 문서 맵/추출 | 0회 |
| `.hwpx` 양식 채우기·치환·구조 편집 | 원본 사본 → `$hwpx`/`python-hwpx` form-fit·`apply_edits` → `openSafety` | 편집 중 0회 |
| 새 `.hwpx` 작성 | `$hwpx`의 `python-hwpx` builder/document-plan | 최종 레이아웃 검수 때만 |
| `.hwp` 레거시 편집 | `$hancom-documents` → 한컴 네이티브 사본 수정 또는 HWPX/DOCX 변환 | 필요 |
| `.docx` 작성·대규모 재조판 | `documents:documents`로 작성·렌더 검수 → 필요 시 한컴에서 HWPX로 다른 이름 저장 | 변환·재열기 때만 |
| PDF 변환·실제 한컴 열림 확인 | `$hancom-documents`의 한컴 GUI/COM 경로 | 필요 |
| 보안 승인 팝업·`RegisterModule` 오류 | `$hancom-documents` 보안 진단 경로 | 팝업 자동 클릭 금지 |

`.hwpx`가 ZIP/OPC+XML 패키지라는 사실은 **raw ZIP/XML 재조립 허가가 아니다**. 이 PC에는 수작업 재조립본이 한컴 손상·변조 경고를 일으킨 기록이 있으므로, 검증된 `python-hwpx` 저장 API를 쓴다.

## Codex 도구 등급 매핑

| CORE 등급 | 이 환경의 실제 경로 | 확인 대상 |
|---|---|---|
| L0 비GUI | `$hwpx`, `python-hwpx`, `documents:documents`, `exec_command`의 해시·파일 검사 | 추출·사본·구조 편집·패키지 저장 |
| L1 질의 | SHA-256, `validate_editor_open_safety(...).ok`, 치환 수, 잔여 키 수, 페이지/표/텍스트 개수 | 값 하나·성공 불변식 |
| L2 구조 | `$hwpx` 문서 맵, 표/양식 필드/앵커, OWPML 구조, DOCX 렌더·문서 구조 | 편집 위치·문서 전체 구조 |
| L3 지목 | form-fit, `apply_edits`, 안정 앵커 편집; 보안 게이트 통과 뒤 HwpObject `Open`·`SaveAs` | 특정 필드·셀·파일 조작 |
| L4 픽셀 | `computer-use:computer-use`로 별도 한컴 창 조작, 페이지 렌더/화면 촬영 | 실제 열림, 잘림·겹침·쪽 나눔·폰트 깨짐 |

GUI를 켜기 전에 L0~L2로 편집과 구조 검증을 끝낸다. 한컴 창을 열어 확인할 항목을 페이지·표·개체 단위로 먼저 정하고, 화면은 그 판정에만 쓴다.

## HWPX 무화면 기본 루프

1. 원본 절대 경로·크기·SHA-256을 기록한다.
2. 원본과 다른 `_작업본.hwpx` 또는 `_완성본.hwpx` 사본을 만든다.
3. 문서 맵과 안정 앵커로 대상 위치를 확인한다. 셀 인덱스를 추측하지 않는다.
4. dry-run·의미 diff 뒤 여러 수정을 한 번에 적용한다.
5. 출력 파일·ZIP/OPC 구조, `openSafety.ok`, 요청 텍스트·표 값, 원본 해시 불변을 한 번에 검사한다.
6. 레이아웃이 바뀌었거나 제출용이면 한컴 재열기·시각 검수를 마지막에 1회 수행한다.

구조 검증만 통과하고 한컴 재열기·시각 검수가 안 됐으면 `구조 통과 / 시각 미확인`으로 보고한다. “최종”이나 “제출 준비 완료”라고 쓰지 않는다.

## COM 보안 게이트

COM은 `.hwp`, 실제 한컴 재열기, PDF/다른 이름 저장처럼 라이브러리만으로 끝낼 수 없을 때만 쓴다.

1. `scripts/Test-HwpAutomationSecurityModule.ps1 -Strict`로 레지스트리·DLL 정적 준비를 확인한다.
2. 실패하면 `Open`·`SaveAs`와 팝업 클릭 재시도를 중단한다.
3. HwpObject 생성 직후, 파일을 열기 전에 아래 호출의 반환값을 기록한다.

```text
HwpObject.RegisterModule("FilePathCheckDLL", "FilePathCheckerModuleExample")
```

두 번째 인자는 `HKCU\Software\HNC\HwpAutomation\Modules`에 등록한 **문자열값 이름과 정확히 같아야 한다**. HwpCtrl은 `HKCU\Software\HNC\HwpCtrl\Modules`이므로 서로 섞지 않는다.

정적 사전점검이 통과해도 작은 폐기용 사본에서 `RegisterModule → Open → SaveAs`가 각각 성공해야 런타임을 pass로 기록한다. 보안 팝업 자동 클릭, 보안 수준 낮추기, 출처 불명 DLL 설치는 금지한다. DLL 복사·레지스트리 변경은 사용자 명시 승인 뒤 공식 모듈로만 한다.

## 2026-07-22 현재 PC 상태

| 항목 | 관측 상태 |
|---|---|
| 한컴 한글 2022 | 설치됨 — `hwp.exe` `12.0.0.535` |
| `$hwpx` 스킬 | 존재 |
| `$hancom-documents` 스킬 | 존재 |
| 전용 Python | 존재 — `python-hwpx 2.24.0`, `import hwpx` 성공 |
| `pyhwpx` | 미설치 |
| `pywin32`/`win32com` | 미설치 — Python COM 경로는 즉시 사용 불가 |
| 번들 workspace Python | `hwpx`·`pyhwpx`·`win32com` 모두 없음 |
| 공식 보안 DLL | 파일 존재, SHA-256 `9AC5B97C47AC8AED1E8BCA27A3EEF39411361D8F68C262509F0C40A8F9D21BB6` |
| HwpObject Modules 레지스트리 키 | **현재 없음** |
| Strict 진단 스크립트 | `not_run` — 현재 PowerShell 실행 정책이 스크립트 로드를 차단; 우회하지 않음 |
| 실제 `RegisterModule`·`Open`·`SaveAs` | `not_run` — 이번 작업은 문서 COM 작업이 아님 |

판정: HWPX 비GUI 경로는 사용 가능하다. COM 경로는 DLL만 남고 등록 키가 없으므로 현재 **blocked**다. 과거 2026-07-18 성공 기록을 현재 성공 증거로 재사용하지 않는다.

## 화면예산

| 작업 | 시작 예산 |
|---|---:|
| HWPX 읽기·추출·구조 확인 | 0장 |
| 내용 치환·양식 값 입력 | 편집 중 0장, 최종 제출 검수 1장 |
| 표·글상자·쪽 나눔·변환 결과 | 핵심 페이지 1장 + 최종 1장 |
| 보안 팝업 진단 | 진단 1장만; 이후 화면 반복 대신 보안 게이트 |

같은 한컴 화면에서 진전 없이 두 장을 찍으면 세 번째를 찍지 않는다. 문서 맵·XML/패키지 검사·로그·보안 사전점검으로 전환한다.

## 완료 보고 최소 필드

`출력 경로 / 사용 경로(HWPX·GUI·COM·DOCX 브리지) / 원본 해시 불변 / 구조 검증 / 텍스트 검증 / 시각 검수 / 한컴 재열기 / COM이면 registryPreflight·RegisterModule·Open·SaveAs`

상태는 `pass | fail | not_run`으로 각각 분리한다. 스크린샷 1장이 구조·텍스트·보안모듈 성공을 동시에 증명한다고 취급하지 않는다.
