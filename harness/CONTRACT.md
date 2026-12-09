# bakerydemo 올리기 검증 기준 — 목표 · 유지할 기능 · 완료 기준 · 변경 범위

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능과, 「다 올렸다」고 볼 조건의 목록이다. 유지할 기능 표는 회귀 테스트가 검사한다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md`(#1~#16)
- **기대값**은 업무 규칙으로 계산한 값이 아니라 **2022년 원본이 실제로 낸 출력**이다. 원본은 다음 셋의 조합이다.
  - 코드: git 태그 `legacy-start`(e6ce35a)
  - 가상환경: `.venv` (Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3)
  - DB: `bakerydemodb` (셋업의 data 단계가 만든 DB — 페이지 31 · 이미지 37)
- 원본에 버그처럼 보이는 출력도 기대값이다. 아래 「keep.md와 원본 출력이 다른 곳」을 본다.
- 기대값 파일은 `tests/expected/`에 둔다. CLAUDE.md 「폴더」대로 Claude는 이 폴더를 고치지 않는다.
- 표의 번호(N1 · B2 …)는 「기능 한 줄 → 테스트 → 테스트 출력」을 잇는 고리다. 사람은 기능 이름으로 읽는다. 머리글자는 keep.md의 절을 따른다: N 메뉴·공통 · H 홈 · O 그 밖의 화면 · B 블로그 · R 빵 · L 매장 · S 검색 · C 문의 · A API · D 데이터.

## 목표

| 항목 | 지금 (2022년 원본) | 목표 | 근거 |
|---|---|---|---|
| Python | 3.10.22 | 3.12 (키트의 `python_new` = 3.12.16) | `notes/request.md`, `../setup/kit.json` |
| Django | 4.0.10 | 6.0.x | `notes/request.md` |
| Wagtail | 2.16.3 | 8.1.x | `notes/request.md` |
| 올리는 방법 | — | 목표 판으로 한 번에 올린다 | CLAUDE.md 「공통 규칙」 |
| 지킬 것 | — | 아래 「유지할 기능」이 원본 출력과 같다 | `notes/request.md` 「유지할 기능」 |

## 유지할 기능 (회귀 테스트: 원본에서도, 올린 뒤에도 통과)

「기대값 파일」 칸은 기대값을 원본에서 뜬 뒤 채운다. 지금은 비어 있다.

| 번호 | 지킬 기능 (사람이 읽는 이름) | 원본에서 뜰 기대값 | 기대값 파일 |
|---|---|---|---|
| N1 | 모든 화면의 위 메뉴에 Breads · Locations · Blog · Gallery · Contact Us · About가 보이고, 누르면 그 화면으로 간다 | 각 화면 HTML의 메뉴 링크 목록과, 그 링크의 응답 코드 | |
| N2 | 지금 보는 화면의 메뉴 항목이 강조된다 | `/breads/bagel/`, `/blog/wild-yeast/` 등에서 `active`가 붙은 메뉴 | |
| N3 | 좁은 화면에서 ☰ 단추로 메뉴가 열린다 | 헤더의 단추 HTML(`data-toggle="collapse"`, `data-target="#main-navigation"`)과 jQuery·Bootstrap 정적 파일의 응답 | |
| N4 | 위 검색창으로 검색하면 검색 화면으로 간다 | `/search?q=bread`의 301과 넘어가는 주소 | |
| N5 | 경로 표시와 푸터(아이콘 3개 · 푸터 문구)가 보인다 | 각 화면의 경로 표시와 푸터 HTML | |
| N6 | 탭 제목과 메타 설명이 나온다 | 각 화면의 `<title>`과 `<meta name="description">` | |
| N7 | 없는 주소는 404 화면이 뜬다 | `/nope/`의 응답 코드와 본문 | |
| H1 | 홈에 배경 · hero 문구 · CTA · 프로모션 · 추천 영역 셋 · 본문이 보인다 | `/` HTML의 `<main>` | |
| O1 | 갤러리 · About 화면이 보인다 | `/gallery/`, `/about/` HTML의 `<main>` | |
| O2 | `/sitemap.xml`이 200으로 응답한다 | 응답 코드와 `<loc>` 목록 | |
| B1 | 블로그 목록의 글 순서가 그대로다 | `/blog/`의 글 제목 순서와 각 글의 날짜·저자 | |
| B2 | 블로그 목록 위에 태그가 모두 나온다 | `/blog/`의 태그 링크 목록 | |
| B3 | 태그를 누르면 그 태그의 글만 남는다 | 태그 8개마다 `/blog/tags/<slug>/`의 글 제목 목록과 순서, 없는 태그의 302 | |
| B4 | 블로그 글에 제목 · 소개 · 저자 · 날짜 · 본문 · 태그가 보인다 | 글 6개의 HTML `<main>` | |
| R1 | 빵 목록에 빵마다 원산지와 종류가 보인다 | `/breads/`의 빵 이름 · Origin · Type 목록과 순서, 쪽 넘김 | |
| R2 | 빵 상세에 원산지 · 종류 · 재료가 보인다 | 빵 11개의 HTML `<main>` | |
| L1 | 매장 목록이 이름순으로 나온다 | `/locations/`의 매장 이름 · 주소 목록 | |
| L2 | 매장 상세에 영업시간이 보인다 | 매장 6개의 영업시간 표(요일 · 시각 · Closed) | |
| L3 | 매장 상세에 영업 상태 문구가 보인다 | 매장마다, **정해 둔 요일·시각**에서의 문구(open / closed) | |
| S1 | 검색하면 맞는 글 · 빵 · 매장이 나온다 | 정해 둔 검색어들(예: `bread` · `yeast` · `Reykjavik` · 없는 말 · 빈 검색어)의 결과 목록(종류 · 제목 · 순서)과 안내 문구 | |
| S2 | 검색할 때마다 검색어와 조회수가 기록된다 | 검색 한 번 전후의 검색어 기록 수 | |
| C1 | 문의 화면에 입력 칸 다섯이 보이고, 필수 칸이 비면 오류가 뜬다 | `/contact-us/`의 입력 칸 이름 · 종류와, `subject`를 비운 제출의 응답 | |
| C2 | 문의를 보내면 감사 화면이 뜨고, 제출이 저장되고, 메일이 나간다 | 정해 둔 입력으로 보낸 응답 본문, 늘어난 제출 1건의 `form_data`, 메일의 From · To · Subject · 본문 | |
| A1 | `/api/v2/pages/` 목록 응답의 항목 이름과 값이 그대로다 | `?limit=20&offset=0`, `offset=20`의 JSON 전체 | |
| A2 | 페이지 상세 · 찾기 · 걸러 보기 응답이 그대로다 | `/pages/60/`, `find/?html_path=/breads/`의 302, `?type=` · `?child_of=` · `?search=` · `?order=`의 JSON | |
| A3 | 잘못된 요청의 오류 응답이 그대로다 | `?limit=21`의 응답 코드와 본문, `/api/v2/`의 404 | |
| A4 | 이미지 · 문서 API 응답이 그대로다 | `/images/?limit=20`, `/images/8/`, `/documents/`의 JSON | |
| D1 | DB의 페이지와 이미지가 그대로다 | 페이지 · 이미지 · 스니펫 · 태그 · 영업시간 · 문의 제출 · 검색어 기록의 건수와 id | |
| D2 | 이미지 원본과 썸네일 크기가 그대로다 | 화면 HTML의 `<img>` `width` · `height`, `/images/8/`의 `width` · `height` | |

### keep.md와 원본 출력이 다른 곳 (기대값은 원본 출력을 따른다)

| 번호 | keep.md의 말 | 원본이 실제로 내는 것 | 근거 |
|---|---|---|---|
| B3 | 태그 화면도 목록처럼 발행일 최신순 | 태그로 거른 글은 페이지 트리 순서다. 태그 화면은 제목(h1)이 비어 있고, 태그 목록 · 경로 표시 · 메뉴 강조가 없다 | `bakerydemo/blog/models.py:194-198`, `bakerydemo/blog/models.py:206-210` |
| L3 | 영업시간 안이면 open | 화요일 · 목요일은 언제나 closed로 나온다(요일 코드가 `TUE`/`TUES`, `THU`/`THUR`로 다름). 서버 시각으로 판정하고, Closed 체크는 보지 않는다 | `bakerydemo/locations/models.py:185-193`, `bakerydemo/locations/choices.py:4`, `bakerydemo/locations/choices.py:6` |
| O1 | About에 배경 이미지 · 소개 · 본문 | About은 폭 500px 이미지와 제목, 본문만 보이고 소개는 나오지 않는다 | `bakerydemo/templates/base/standard_page.html:5`, `bakerydemo/templates/base/include/header.html:6-13` |
| C1 | 필수 칸이 비면 오류를 보여 준다 | 화면에 오류 문구가 뜨는 칸은 `subject`뿐이다 | `bakerydemo/templates/base/form_page.html:29-35` |

## 완료 기준 — 아래를 모두 채우면 「다 올렸다」로 본다

| 번호 | 완료 조건 | 확인하는 것 |
|---|---|---|
| E1 | 새 가상환경의 판이 목표와 같다 | `kituv.py pip list -p <새 가상환경>`에서 django 6.0.x · wagtail 8.1.x, 그 가상환경의 `python --version`이 3.12.x |
| E2 | 의존성이 서로 맞는다 | `kituv.py pip check -p <새 가상환경>`에 충돌이 없다 |
| E3 | 설정과 모델 점검을 통과한다 | 새 가상환경에서 `manage.py check`에 오류가 없고, `makemigrations --check --dry-run`이 "No changes detected" |
| E4 | 마이그레이션이 끝까지 돈다 | **DB 복사본**에 `migrate`를 돌려 `showmigrations`에 `[ ]`가 없다. 빈 DB에서 `migrate`와 `load_initial_data`도 끝까지 돈다 (`notes/problems.md` #16) |
| E5 | 유지할 기능 테스트가 **원본에서** 모두 통과한다 | `.venv`와 `legacy-start` 코드에서 테스트를 돌린다. 기대값이 원본 출력이라는 확인이다 |
| E6 | 유지할 기능 테스트가 **올린 뒤에도** 모두 통과한다 | 새 가상환경에서 같은 테스트를 돌린다. 테스트 수가 유지할 기능 표의 테스트 수와 같다(`Ran 0 tests`는 통과로 보지 않는다) |
| E7 | 테스트와 기대값이 바뀌지 않았다 | 사람이 기대값을 커밋한 뒤로 `tests/`와 `tests/expected/`에 `git diff`가 없다 |
| E8 | 올리기를 막던 문제가 풀렸다 | `notes/problems.md`의 막음 문제(#1 · #2 · #3 · #4 · #5 · #14 · #16)마다 「완료 상태」를 채웠다. #15(운영)는 사람이 따로 정한다 |
| E9 | 위험 문제를 처리했다 | 위험 문제(#6~#13)마다 「완료 상태」를 채웠거나, 남긴 차이를 사람이 받아들였다고 적혀 있다 |
| E10 | 원본이 그대로다 | `.venv`의 패키지 목록이 lock-2022와 같고, `bakerydemodb`가 기대값을 뜬 때와 같다(건수와 파일 해시) |
| E11 | 커밋할 변경이 변경 범위 안에 있다 | `git status --short`에 아래 「고칠 파일」과 「새로 만들 것」만 나오고, 셋업이 만든 파일은 나오지 않는다 |

## 변경 범위

### 고칠 파일 (근거: `notes/problems.md`)

| 파일 | 왜 | 문제 |
|---|---|---|
| `requirements/base.txt` · `requirements/production.txt` | 판 고정 — CLAUDE.md 「폴더」대로 **묻고 고친다** | #1 · #3 · #14 · #15 |
| `runtime.txt` · `Dockerfile` | Python 판 | #1 |
| `bakerydemo/settings/base.py` · `dev.py` · `production.py` | 옛 앱 이름 · modeladmin · fontawesome · 검색 설정 · 없어진 Django 설정 | #2 · #3 · #4 · #6 · #13 · #15 |
| `bakerydemo/urls.py` | 옛 모듈 경로 | #2 |
| `bakerydemo/base/models.py` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` | 옛 경로 · 옛 패널 · StreamField | #2 · #7 · #9 |
| `bakerydemo/base/blocks.py` · `bakerydemo/base/templatetags/navigation_tags.py` | 옛 경로 | #2 |
| `bakerydemo/base/wagtail_hooks.py` | modeladmin | #4 |
| `bakerydemo/search/views.py` | 옛 경로 · 검색어 기록 | #2 · #5 |
| `bakerydemo/templates/includes/head.html` | fontawesome 태그 | #3 |
| `bakerydemo/*/migrations/*.py` | 기존 파일의 옛 경로, 새 마이그레이션 | #2 · #7 · #8 |
| `bakerydemo/base/management/commands/load_initial_data.py` · `bakerydemo/base/fixtures/bakerydemo.json` | 옛 경로 · 옮겨진 모델 · locale | #2 · #16 |

### 새로 만들 것

| 무엇 | 조건 |
|---|---|
| `tests/` (테스트 코드) | `tests/expected/`는 빼고 |
| 새 가상환경 | 이름은 `.venv`로 시작한다(`.gitignore`의 `.venv*/`가 무시한다). 원본 `.venv`에 덮어쓰지 않는다 |
| 올릴 때 쓰는 DB 복사본 | git이 무시하는 이름으로 만든다. 원본 `bakerydemodb`에 `migrate`를 돌리지 않는다 |

### 고치지 않을 파일

| 파일 · 폴더 | 이유 |
|---|---|
| `tests/expected/` | 기대값 — CLAUDE.md 「폴더」 |
| `.venv/` | 2022년 원본 가상환경. 기대값을 다시 뜨고 E5를 확인하는 데 쓴다 |
| `bakerydemodb` | 2022년 원본 DB. 같은 이유 |
| `bakerydemo/media/` | 원본 이미지와 썸네일 |
| `bakerydemo/static/` | ☰ 메뉴의 jQuery · Bootstrap, 화면 CSS — 올리기 대상이 아니다 (`notes/gap.md` F2) |
| `bakerydemo/templates/`(head.html 빼고) | 유지할 기능의 화면 — 원본 출력과 같아야 한다 |
| `.gitignore` · `.gitattributes` | 셋업이 만드는 것을 git이 무시하게 하는 규칙 |
| `../setup/` · `../.tools/` | 실습 키트 |
