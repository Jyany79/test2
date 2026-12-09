# bakerydemo — 현행 판으로 올리기

Wagtail 데모 사이트(2022년 판)를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 올린 뒤에도 지킬 기능은 `notes/request.md`의 「유지할 기능」 그대로다.

| 문서 | 내용 |
|---|---|
| `notes/request.md` | 목표 판과 유지할 기능 |
| `notes/problems.md` | 올리기를 막는 것과 깨질 위험 — 문제마다 근거 · 완료 상태 · 확인 방법 |

## 폴더

폴더마다 역할과 Claude의 권한이다.

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 메모: 요청 · 체크리스트 · 차이 분석 · 문제 기록 | 묻지 않고 쓴다 |
| `tests/expected/` | 테스트의 기대값 | 고치지 않는다 |
| `requirements/` | 의존성 판 | 고칠 때마다 사람에게 묻는다 |
| `.claude/` | 스킬 · 권한 설정 | 고칠 때마다 사람에게 묻는다 |

## 실행 환경

가상환경을 활성화하지 않고 앱의 Python을 직접 부른다. 아래 명령은 이 저장소 폴더의 Windows PowerShell 표기다.

- 앱 Python: `.\.venv\Scripts\python.exe`
- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040`
- 테스트: `.\.venv\Scripts\python.exe manage.py test`

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 사람이 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 공통 규칙

- 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값(`tests/expected/`)은 그대로 두고 멈춰서 사람에게 알린다.
- 커밋 · 태그 · 푸시는 사람이 요청할 때만 한다. 할 때마다 사람의 승인을 받는다(`.claude/settings.json`의 「물을 것」).
