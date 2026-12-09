# 문제 기록 (초안) — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

2026-12-09 초안. 무엇을 올릴지는 사람이 고른다.
바탕: notes/request.md(목표와 유지할 기능) · notes/keep.md(지킬 기능 체크리스트) · notes/gap.md(차이 분석, 줄 번호 P·C·T·F·D).

- 올린 기준: gap.md에서 **올리기를 막는 줄**과 **keep.md의 기능을 깨뜨릴 수 있는 줄**만 문제로 올렸다.
- 분량: gap.md 49줄 가운데 37줄을 문제 16개로 묶었고, 나머지 12줄은 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
- 근거 표시: 공식 근거 약호(U, W〈판〉, D〈판〉, PyPI)와 「추측」 표시는 gap.md를 따른다.
- 명령 표기: 확인 방법의 명령은 저장소 폴더(`bakerydemo`)의 PowerShell 기준이다.

---

## 0. 먼저 해 둘 것 — 기준선 저장 (모든 문제의 확인에 씀)

이 저장소에는 자동 테스트가 없다(`def test` 0개). 그래서 **고치기 전에** 지금 동작을 저장해 두고, 올린 뒤에 같은 것을 다시 떠서 비교한다.

1. 서버를 켠다: `.\.venv\Scripts\python.exe manage.py runserver 8040`
2. API 응답을 저장한다 (`notes\baseline\` 아래):
   ```
   mkdir notes\baseline
   curl.exe -s "http://127.0.0.1:8040/api/v2/pages/?limit=20&offset=0"  -o notes\baseline\pages-0.json
   curl.exe -s "http://127.0.0.1:8040/api/v2/pages/?limit=20&offset=20" -o notes\baseline\pages-20.json
   curl.exe -s "http://127.0.0.1:8040/api/v2/pages/60/"                 -o notes\baseline\page-60.json
   curl.exe -s "http://127.0.0.1:8040/api/v2/pages/?limit=21"           -o notes\baseline\limit-21.json
   curl.exe -s -i "http://127.0.0.1:8040/api/v2/pages/find/?html_path=/breads/" -o notes\baseline\find.txt
   curl.exe -s "http://127.0.0.1:8040/api/v2/images/?limit=20"          -o notes\baseline\images-0.json
   curl.exe -s "http://127.0.0.1:8040/api/v2/images/8/"                 -o notes\baseline\image-8.json
   ```
3. 화면 HTML을 저장한다. 주소는 `/`, `/blog/`, `/blog/tags/yeast/`, `/blog/wild-yeast/`, `/breads/`, `/breads/bagel/`, `/locations/`, `/locations/reykjavik/`, `/search/?q=bread`, `/contact-us/`, `/gallery/`, `/about/`, `/sitemap.xml`이다. 예: `curl.exe -s http://127.0.0.1:8040/blog/ -o notes\baseline\blog.html`
4. 화면을 캡처한다. 넓은 화면과 좁은 화면(☰ 메뉴를 연 상태)에서 위 화면들을 찍어 둔다.
5. DB 건수를 적어 둔다. `.\.venv\Scripts\python.exe manage.py shell`에 붙여 넣는다:
   ```python
   from wagtail.core.models import Page; from wagtail.images.models import Image
   from wagtail.contrib.forms.models import FormSubmission; from taggit.models import Tag
   from wagtail.search.models import Query
   print(Page.objects.count(), Image.objects.count(), FormSubmission.objects.count(), Tag.objects.count(), Query.objects.count())
   # 지금 값: 31 37 1 13 4  (Page 31 = 루트 1 + 사이트 30)
   ```
   올린 뒤에는 import 경로가 바뀐다: `wagtail.models`, `wagtail.contrib.search_promotions.models`.

※ 매장의 영업 상태 문구는 요일과 시각에 따라 달라진다. 비교할 때는 같은 요일·시각에 뜬 값끼리 견준다.

---

## 함께 풀어야 하는 묶음과 순서

공식 문서(U)는 "한 번에 기능 판 하나씩" 올리라고 권한다. 아래 문제들은 **특정 판을 넘기 전에 풀어야** 하므로 서로 얽혀 있다.

| 언제까지 | 풀어야 할 문제 | 이유 |
|---|---|---|
| Wagtail 3.0 ~ 4.2 사이 (5.0 전) | #2 모듈 경로, #3 Font Awesome, #7 StreamField JSON, #8 태그 데이터 | 5.0에서 옛 경로와 옛 패널이 없어짐. 4.0부터 taggit 3 이상이 필요함 |
| Wagtail 5.0 ~ 5.2 사이 (6.0 전) | #4 modeladmin, #5 검색 기록, #1의 권한 데이터(D2) | 6.0에서 modeladmin, `wagtail.search.Query`, `permission_type`이 없어짐 |
| Django 5.0 / 5.1로 갈 때 (Wagtail 5.2 / 6.3) | #13 설정, #14 debug-toolbar | `USE_L10N`이 5.0에서, `STORAGES` 이전의 옛 설정이 5.1에서 없어짐 |
| Wagtail 7.3 전 | #16 픽스처 | 7.3부터 Page 픽스처에 `locale_id`가 꼭 있어야 함 |
| Wagtail 7.2 ~ 8.0 | #6 검색 색인 | 7.2에 modelsearch로 바뀌고, 8.0에 `INDEX`가 없어짐 |
| 7.3 이후 | #12 썸네일 | 7.3에서 JPEG 기본 화질이 바뀜 |
| 어느 단계에서든 | #9 블로그 태그 화면, #10 문의, #11 API | 단계마다 기준선과 견줌 |
| 운영에 내기 전 | #15 운영 의존성 | 개발 환경에는 설치되어 있지 않음 |

#1은 모든 문제의 바탕이다. 판을 한 단계 올릴 때마다 그 단계에 걸린 문제를 함께 푼다.

---

## 문제 목록

### #1 판 고정과 올리는 경로 — 막음
- **gap 줄**: P0, P1, P2, P3, P4(modelcluster·treebeard·django-filter·bs4·draftjs_exporter), D2
- **근거**
  - `requirements/base.txt:1`(`Django>=4.0,<4.1`), `requirements/base.txt:3`(`wagtail>=2.16,<2.17`), `runtime.txt:1`(python-3.10.2), `Dockerfile:1`, `Dockerfile:33`(python 3.9), 그리고 .venv의 Python 3.10.22
  - Wagtail 8.1.1은 Python `>=3.11`, `Django>=5.2`를 요구함 (PyPI). Django 6.0은 Python `>=3.12`를 요구함 (D6.0). 공식 권고는 "한 번에 기능 판 하나씩"이고, Django 6.0은 Wagtail 7.2부터, Python 3.12는 Wagtail 5.2부터 쓸 수 있음 (U)
  - 권한 데이터: `GroupPagePermission.permission_type`은 5.1에서 `permission` FK로 바뀌고 시스템 체크가 값을 채움. 6.0에서 필드가 제거됨 (W5.1, W6.0) — `bakerydemo/base/fixtures/bakerydemo.json:1451-1458`
- **깨질 수 있는 기능**: 전부. 설치와 기동이 안 됨
- **완료 상태**
  - requirements와 runtime.txt, Dockerfile이 Python 3.12 · Django 6.0 · Wagtail 8.1을 가리킨다
  - `kituv.py pip check`에서 충돌이 0건이다
  - 중간 판을 하나씩 거쳤고, 판마다 아래 확인을 통과한 기록이 있다
  - 권한 행의 `permission` FK가 모두 채워져 있다
- **확인 방법**
  - `py -3.12 ..\setup\kituv.py pip list -p .venv` → wagtail 8.1.x, django 6.0.x를 본다. 같은 스크립트로 `pip check -p .venv`를 돌리면 문제가 없다고 나와야 한다
  - `.\.venv\Scripts\python.exe --version` → 3.12.x
  - `.\.venv\Scripts\python.exe manage.py check`, `showmigrations`(`[ ]` 없음), `makemigrations --check --dry-run`(변경 없음)
  - 관리자 화면 › 설정 › 그룹에서 Editors와 Moderators의 페이지 권한이 올리기 전과 같은지 본다
- **얽힘**: 다른 모든 문제의 바탕이다. 특히 D2는 Wagtail 5.1~5.2를 거쳐야 데이터가 옮겨진다

### #2 옛 모듈 경로·옛 패널·옛 마이그레이션 — 막음
- **gap 줄**: C1, C2, C3, C6
- **근거**
  - `wagtail.core`를 쓰는 곳: `bakerydemo/urls.py:9`, `bakerydemo/settings/base.py:60`, `bakerydemo/base/models.py:16-17`, `bakerydemo/base/blocks.py:3`, `bakerydemo/base/templatetags/navigation_tags.py:3`, `bakerydemo/blog/models.py:14-15`, `bakerydemo/breads/models.py:10-11`, `bakerydemo/locations/models.py:9`, `bakerydemo/locations/models.py:11`, `bakerydemo/search/views.py:5`, `bakerydemo/base/management/commands/load_initial_data.py:8`
  - 옛 패널: `bakerydemo/base/models.py:8-19`, `bakerydemo/blog/models.py:13`, `bakerydemo/blog/models.py:16`, `bakerydemo/blog/models.py:18`, `bakerydemo/breads/models.py:7`, `bakerydemo/breads/models.py:14`, `bakerydemo/locations/models.py:10`, `bakerydemo/locations/models.py:13`
  - 마이그레이션 8개: `bakerydemo/base/migrations/0001_initial.py:8-9`, `bakerydemo/blog/migrations/0001_initial.py:10-11`, `bakerydemo/breads/migrations/0001_initial.py:8-9` 외
  - 3.0에 옮겨지고 4.2부터 경고, **5.0에서 제거**. `wagtail updatemodulepaths` 명령이 있음 (W3.0, W4.2, W5.0). `INSTALLED_APPS` 줄은 노트에 따로 나오지 않음 (추측)
- **깨질 수 있는 기능**: 전부. urls.py에서 실패하면 사이트 전체가 뜨지 않음
- **완료 상태**
  - 저장소에 `wagtail.core`, `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 한 곳도 없다
  - 경고(DeprecationWarning) 없이 기동한다
  - 빈 DB에서 `migrate`가 끝까지 돈다
- **확인 방법**
  - `git grep -nE "wagtail\.core|edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel"` → 0줄
  - `.\.venv\Scripts\python.exe -W error::DeprecationWarning manage.py check`
  - 빈 DB로 마이그레이션을 끝까지 돌려 본다: `$env:DATABASE_URL`을 쓰지 않는 개발 설정이면 `bakerydemodb`를 복사해 두고, 새 이름으로 `migrate`를 돌린다
  - 관리자 화면에서 페이지 종류마다 편집 화면을 열어 본다. 이미지 선택, 저자 선택, 본문 블록이 보여야 한다
- **얽힘**: #7(마이그레이션과 StreamField를 같은 창에서 다룸), #3, #1. 반드시 Wagtail 5.0 전에 끝내야 한다

### #3 wagtailfontawesome과 화면 아이콘 — 막음
- **gap 줄**: P6, P7, T1, F1
- **근거**
  - `requirements/base.txt:4`, `bakerydemo/settings/base.py:65`, `bakerydemo/templates/includes/head.html:30-31`
  - 패키지 코드가 `.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:2`에서 `pkg_resources`를, `:11`에서 `wagtail.core`를 import함
  - 최신 1.2.1(2020)도 판 범위를 밝히지 않음 (PyPI). 1.2.1의 코드는 보지 않았음 (추측)
  - 아이콘을 쓰는 곳: `bakerydemo/templates/includes/footer.html:9-27`, `bakerydemo/templates/tags/breadcrumbs.html:11`
- **깨질 수 있는 기능**
  - 1 메뉴·공통: 푸터 아이콘 3개, 경로 표시의 집 아이콘
  - 전부: 이 패키지를 빼기만 하면 head.html의 `{% load %}`가 실패해서 모든 화면이 오류남
- **완료 상태**
  - 이 패키지 없이(또는 Wagtail 8.1과 맞는 다른 방법으로) 기동한다
  - 모든 화면이 200으로 응답한다
  - 푸터의 GitHub·Twitter·링크 아이콘과 경로 표시의 집 아이콘이 기준선 캡처와 같게 보인다
  - `pkg_resources` 경고가 사라진다
- **확인 방법**
  - runserver 로그에 `pkg_resources is deprecated`가 없는지 본다
  - `/about/`, `/blog/wild-yeast/`를 열어 푸터 아이콘 3개와 경로 표시의 집 아이콘을 기준선 캡처와 견준다
  - 브라우저 개발자 도구의 Network 탭에서 CSS·폰트 파일이 404가 아닌지 본다
- **얽힘**: #2와 같은 창에서 풀어야 한다. 패키지가 `wagtail.core`를 import하므로 Wagtail 5.0에서 깨진다. Python 3.12 venv에는 setuptools가 기본으로 없을 수 있다(추측)

### #4 modeladmin — 막음
- **gap 줄**: C4
- **근거**: `bakerydemo/settings/base.py:57`, `bakerydemo/base/wagtail_hooks.py:1-2`, `bakerydemo/base/wagtail_hooks.py:71-72`. 5.1에서 deprecated, **6.0에서 제거**. `wagtail-modeladmin` 패키지나 snippets ViewSet으로 바꾸라고 함 (W5.1, W6.0)
- **깨질 수 있는 기능**: 화면 기능은 없음. 관리자 메뉴만이라 keep 범위 밖이지만 **기동이 막힘**
- **완료 상태**: Wagtail 6.0 이상에서 기동한다. 관리자에서 빵 분류(재료·종류·원산지)와 사람·푸터 문구를 계속 편집할 수 있다
- **확인 방법**
  - `.\.venv\Scripts\python.exe manage.py check`
  - 관리자 메뉴에서 BreadIngredient, BreadType, Country, People, FooterText 목록이 열리는지 본다
  - 푸터 문구를 고치면 화면 푸터에 반영되는지 본다 (keep 1의 푸터)
- **얽힘**: #1. Wagtail 6.0 전에 끝내야 한다

### #5 검색어 기록의 이전 — 막음
- **gap 줄**: C5, D3
- **근거**
  - `bakerydemo/search/views.py:6`, `bakerydemo/search/views.py:38-41`, `bakerydemo/urls.py:11`, `bakerydemo/settings/base.py:44`
  - 5.0에 `wagtail.contrib.search_promotions`로 옮겨짐. 일별 조회수는 `copy_daily_hits_from_wagtailsearch`를 손으로 돌려야 옮겨짐. 6.0에 `wagtail.search`에서 없어짐 (W5.0, W6.0)
  - 옮긴 뒤의 `Query.get()`·`add_hit()`이 지금과 같은지는 추측
  - 지금 DB의 Query는 4건
- **깨질 수 있는 기능**
  - 5 검색: 검색할 때마다 검색어와 조회수가 기록된다
  - 전부: urls.py가 검색 뷰를 import하므로 사이트 전체가 안 뜸
- **완료 상태**
  - 검색 뷰가 search_promotions의 Query를 쓴다
  - 기존 4건과 일별 조회수가 새 표로 옮겨져 있다
  - 검색 한 번에 기록이 1 늘어난다
- **확인 방법**
  - shell에서 `from wagtail.contrib.search_promotions.models import Query, QueryDailyHits; print(Query.objects.count(), QueryDailyHits.objects.count())` → 기준선 이상
  - `/search/?q=bread`를 한 번 연 뒤 다시 세면 `bread`의 조회수가 1 늘어 있다
  - 관리자 › 검색 프로모션에서 검색어 목록이 보이는지 본다
- **얽힘**: #1(5.0~5.2 사이에 옮겨야 함), #16(픽스처에도 같은 모델이 있음)

### #6 검색 결과와 색인 — 위험
- **gap 줄**: C9, C10
- **근거**
  - `bakerydemo/settings/base.py:179-184`(`'INDEX'`는 182줄), `bakerydemo/search/views.py:24-34`
  - 7.2부터 외부 라이브러리 modelsearch를 쓰고, `INDEX`가 `INDEX_PREFIX`로 바뀌며, 8.0에 옛 이름이 없어짐 (W7.2, W8.0). 6.4부터 색인 갱신이 커밋 뒤의 작업으로 바뀜 (W6.4)
  - DB 백엔드에서 `update_index`를 다시 돌려야 하는지는 노트에 없음 (추측)
- **깨질 수 있는 기능**: 5 검색 — 맞는 글·빵·매장이 나온다, 한 쪽 10개, 종류 표시
- **완료 상태**
  - `/search/?q=bread`의 결과 목록(종류, 제목, 순서)이 기준선과 같다
  - 새로 발행한 페이지가 검색에 잡힌다
  - 설정에 경고가 없다
- **확인 방법**
  - `curl.exe -s "http://127.0.0.1:8040/search/?q=bread"`의 결과를 기준선 HTML과 견준다. 지금은 Bagel, Black bread, 블로그 4건
  - 검색어 `yeast`, `Reykjavik`, `없는말`로도 기준선과 견준다
  - 결과가 0건이면 `manage.py update_index`를 돌린 뒤 다시 본다. 이때 돌린 사실을 기록에 남긴다
  - 관리자에서 빵 하나의 제목을 바꿔 발행한 뒤 그 제목으로 검색해 본다
- **얽힘**: #5(같은 뷰), #15(운영은 Elasticsearch 백엔드를 씀)

### #7 StreamField 본문을 JSON으로 — 위험 (높음)
- **gap 줄**: D1
- **근거**
  - `bakerydemo/base/models.py:124`, `bakerydemo/base/models.py:174`, `bakerydemo/base/models.py:306`, `bakerydemo/base/models.py:350`, `bakerydemo/blog/models.py:70`, `bakerydemo/breads/models.py:101`, `bakerydemo/locations/models.py:142`
  - 3.0: `use_json_field=True`를 붙이고 마이그레이션하라고 함. SQLite JSON1이 필요함 (Python 3.12의 SQLite는 3.49.1). 5.0부터 필수, 6.0부터 인자가 의미 없음 (W3.0, W5.0, W6.0)
  - 변환한 본문이 그대로인지는 추측
- **깨질 수 있는 기능**: 8 데이터. 모든 화면의 본문(제목·문단·이미지·인용·임베드 블록) — 홈, 블로그 글, 빵, 매장, 갤러리, About, 문의
- **완료 상태**
  - 본문 열 7개가 JSON 형식이다
  - 모든 페이지의 본문 HTML이 기준선과 같다 (블록 종류, 순서, 글자)
  - 관리자에서 본문을 고치고 저장할 수 있다
- **확인 방법**
  - 기준선을 저장한 화면(`/`, `/blog/wild-yeast/`, `/breads/bagel/`, `/locations/reykjavik/`, `/about/`, `/contact-us/`)의 `<main>` 부분을 비교 도구로 견준다
  - shell에서 `BlogPage.objects.get(slug='wild-yeast').body.raw_data[:2]`를 찍어 블록 종류와 값이 남아 있는지 본다
  - 관리자에서 블로그 글 하나의 본문에 문단을 넣고 저장하고, 다시 지운다
- **얽힘**: #2(같은 마이그레이션 파일을 다룸), #1. Wagtail 5.0 전에 끝내야 한다

### #8 블로그 태그 데이터 (taggit) — 위험
- **gap 줄**: P4(taggit), C7, D7
- **근거**
  - `bakerydemo/blog/models.py:44-50`, `bakerydemo/blog/models.py:213-218`
  - 지금 `makemigrations --check`를 돌리면 `blog/0004_alter_blogpagetag_tag`가 나옴. 모델과 마이그레이션이 이미 어긋나 있음
  - taggit은 Wagtail 4.0부터 3.0 이상 (W4.0), 8.1부터 `>=5.0,<7`이 필요함 (PyPI). 지금 2.1.0
  - taggit 쪽 마이그레이션이 태그 데이터를 그대로 두는지는 추측
- **깨질 수 있는 기능**: 2 블로그 — 목록 위의 태그 8개(알파벳순), 태그를 누르면 그 태그의 글만, 글 상세의 태그 링크
- **완료 상태**
  - 올리기 전에 어긋난 마이그레이션이 정리되어 있다
  - 올린 뒤 `makemigrations --check`에 변경이 없다
  - 태그 13개와 글-태그 연결 12건이 그대로다
  - 태그 목록과 태그 필터 결과가 기준선과 같다
- **확인 방법**
  - `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` → "No changes detected"
  - shell에서 `from taggit.models import Tag; from bakerydemo.blog.models import BlogPageTag; print(Tag.objects.count(), BlogPageTag.objects.count())` → 13 12
  - `/blog/`의 태그 8개를 기준선과 견주고, `/blog/tags/yeast/`(3건)와 `/blog/tags/fermentation/`(2건)의 글 목록과 순서를 기준선과 견준다
- **얽힘**: #1(Wagtail 4.0 전에 taggit 3 이상), #9(같은 화면)

### #9 블로그 태그 화면 (RoutablePageMixin) — 위험
- **gap 줄**: C14
- **근거**
  - `bakerydemo/blog/models.py:181-202`
  - 4.0에서 `serve_preview`가 `serve`에서 떨어져 `PreviewableMixin`으로 옮겨짐. `route`는 남고 `re_path`/`path`가 새로 생김 (W4.0). 6.2에 `routable_resolver_match`가 추가됨 (W6.2)
  - 태그 화면에서 `render()`로 바로 응답하는 방식은 노트에 없음 (추측)
- **깨질 수 있는 기능**: 2 블로그 — 태그를 누르면 그 태그의 글만 남는다. 없는 태그로 가면 302로 `/blog/`에 돌아가고 안내 메시지가 뜬다
- **완료 상태**
  - `/blog/tags/<slug>/`의 HTML이 기준선과 같다 ("Viewing all blog posts by …" 문구, 글 목록과 순서)
  - `/blog/tags/nope/`는 302로 `/blog/`에 가고 안내 메시지가 뜬다
  - `/blog/tags/baking`(끝에 `/` 없음)은 301로 넘어간다
  - 관리자에서 블로그 목록 페이지의 미리보기가 열린다
- **확인 방법**
  - `curl.exe -s -o NUL -w "%{http_code} %{redirect_url}" http://127.0.0.1:8040/blog/tags/nope/` → `302 …/blog/`
  - 같은 방법으로 `/blog/tags/baking` → `301 …/blog/tags/baking/`
  - `/blog/tags/yeast/`의 HTML을 기준선과 견준다
  - 관리자에서 Blog 페이지 › 미리보기를 눌러 본다
- **얽힘**: #8

### #10 문의 폼과 제출 기록 — 위험
- **gap 줄**: C15, D5
- **근거**
  - `bakerydemo/base/models.py:330-366`
  - 3.0: `form_data`가 JSONField로 바뀌고 받는·보내는 주소를 검증함. 4.1: `EmailFormMixin`으로 분리됨. 6.4: related_name 검증. 8.0: `submissions_list_view_class` 제거 (W3.0, W4.1, W6.4, W8.0)
  - Django 6.0은 메일을 파이썬의 새 email API로 만듦 (D6.0)
  - 메일 본문이 지금과 같을지와 기존 제출 1건이 잘 변환될지는 추측
- **깨질 수 있는 기능**: 6 문의 — 입력 칸 5개, 필수 칸 오류, 감사 화면, 제출 저장, 메일 발송. 8 데이터 — 문의 제출 기록
- **완료 상태**
  - 문의를 보내면 감사 화면이 뜬다
  - 제출이 1건 늘고, `form_data`의 키 5개(`subject`, `your_name`, `your_email`, `purpose`, `body`)가 그대로다
  - 메일이 `you@example.com`에서 `us@example.com`으로, 제목 "Contact message from Wagtail Demo site"로 콘솔에 찍힌다
  - 2019년의 기존 제출 1건이 그대로 읽힌다
- **확인 방법**
  - `/contact-us/`에서 칸을 모두 채워 보낸다 → 감사 화면. runserver 콘솔에서 메일의 From, To, Subject와 본문을 기준선(올리기 전에 한 번 보내 둔 것)과 견준다
  - `subject`를 비우고 보내서 오류가 표시되는지 본다
  - shell에서 `from wagtail.contrib.forms.models import FormSubmission; [ (s.form_data, s.submit_time) for s in FormSubmission.objects.all() ]`
  - 관리자 › 폼에서 제출 목록이 열리는지 본다
- **얽힘**: #1(3.0의 JSONField 이전)

### #11 외부 연동 API v2 — 위험
- **gap 줄**: C16, P4(DRF)
- **근거**
  - `bakerydemo/api.py:13-15`, `bakerydemo/urls.py:23`
  - 4.0: 사이트별 필터. 5.2: 여러 필드로 정렬. 7.1: `find`가 쿼리를 유지함. 8.0: v2에서 리치텍스트를 HTML로 내보냄 — `api_fields`가 없어 영향 없음 (코드 확인)
  - **8.1: v2는 그대로지만 8.2부터 deprecated, 9.0에서 제거됨** (W8.1)
  - DRF가 3.15.1에서 `>=3.18`로 오름 (PyPI). meta 항목, limit 오류 문구, `detail_url`이 바뀌는지는 노트에 없음 (추측)
- **깨질 수 있는 기능**: 7 외부 연동 API — `/api/v2/pages/` 응답의 항목 이름과 값
- **완료 상태**: 기준선 0.의 API 파일 7개와 새로 뜬 응답의 차이가 없다. 키 이름, `type` 값, `id`, `total_count`(pages 30, images 37), `detail_url`/`html_url`, limit 오류 문구, `find`의 302가 모두 같다
- **확인 방법**
  - 0.의 명령을 그대로 다시 돌려 `notes\after\`에 저장한다
  - `git diff --no-index notes\baseline notes\after`로 견준다. 차이가 나면 줄마다 의도한 것인지 적는다
- **얽힘**: #1. 8.2 이후로 갈 일이 생기면 v3 이전이 새 문제가 된다

### #12 이미지 썸네일 — 위험
- **gap 줄**: D6, P4(Willow)
- **근거**
  - `bakerydemo/media/original_images/`(jpg/jpeg 38개, png 1개), `bakerydemo/templates/base/home_page.html:7`, `bakerydemo/templates/tags/gallery.html:4` 등
  - 4.2에 Willow로 전환 (W4.2). 7.3에 새 썸네일의 JPEG 기본 화질이 85에서 76으로 낮아짐 (W7.3). 6.3에 이미지 description 필드가 생김 (W6.3). Willow는 1.4.1에서 `>=1.11`로 오름 (PyPI)
- **깨질 수 있는 기능**: 8 데이터 — 이미지 원본과 썸네일 크기가 그대로 나온다. 모든 화면의 이미지(배경, 카드, 갤러리, 아바타)
- **완료 상태**
  - 모든 화면의 이미지가 뜨고 404가 없다
  - 썸네일의 가로·세로 크기가 기준선과 같다
  - 화질 차이를 받아들일지 정했다. 지금 화질을 지키려면 `WAGTAILIMAGES_JPEG_QUALITY = 85`로 둔다
- **확인 방법**
  - 기준선 HTML과 새 HTML에서 `<img ... width= height=>` 값을 견준다 (`/blog/`, `/breads/`, `/locations/`, `/gallery/`)
  - 브라우저 Network 탭에서 이미지가 404인 것이 없는지 본다
  - 홈 배경 이미지를 기준선 캡처와 나란히 놓고 본다
  - `/api/v2/images/8/`의 `width`, `height`가 같은지 본다 (#11과 함께)
- **얽힘**: #11

### #13 Django 5에서 없어진 설정 — 위험
- **gap 줄**: C11, C12
- **근거**
  - `bakerydemo/settings/production.py:92`, `bakerydemo/settings/production.py:101`, `bakerydemo/settings/production.py:110`: `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE`는 4.2에서 deprecated, 5.1에서 제거되고 `STORAGES`로 바뀜 (D4.2, D5.1)
  - `bakerydemo/settings/base.py:152`: `USE_L10N`은 5.0에서 제거됨 (D5.0)
  - 오류가 나는지 무시되는지는 노트에 없음 (추측)
- **깨질 수 있는 기능**
  - 8 데이터: 운영의 이미지(S3/GCS), 운영의 모든 화면 모양(whitenoise)
  - 2 블로그 날짜 "March 21, 2019", 4 영업시간 "8 a.m."(추측)
- **완료 상태**
  - 설정에 옛 이름이 없고, 운영 설정에 `STORAGES`가 있다
  - 날짜와 시각 형식이 기준선과 같다
  - 운영 설정으로 `collectstatic`이 돌고, 정적 파일과 미디어 주소가 지금과 같다
- **확인 방법**
  - `git grep -nE "USE_L10N|STATICFILES_STORAGE|DEFAULT_FILE_STORAGE" bakerydemo/settings` → 0줄
  - `/blog/`의 날짜 문자열과 `/locations/reykjavik/`의 "9 a.m. - 6 p.m." 꼴이 기준선과 같은지 본다
  - `$env:DJANGO_SETTINGS_MODULE='bakerydemo.settings.production'; .\.venv\Scripts\python.exe manage.py collectstatic --noinput --dry-run`
- **얽힘**: #15(운영 패키지와 함께), #1(Django 5.0·5.1로 넘어가는 단계)

### #14 Wagtail 밖의 기본 의존성 (debug-toolbar, django-dotenv) — 막음
- **gap 줄**: P5, P8
- **근거**
  - `requirements/base.txt:5`(`<4`). 최신 9.0.0은 `django>=5.2`를 요구함 (PyPI). 쓰는 곳: `bakerydemo/settings/base.py:66`, `bakerydemo/settings/base.py:78`, `bakerydemo/urls.py:5`, `bakerydemo/urls.py:24`
  - `requirements/base.txt:2`: django-dotenv 1.4.1. 최신 1.4.2(2017)도 classifier가 Python 3.4까지임. 쓰는 곳: `manage.py:5`, `manage.py:9`, `bakerydemo/wsgi.py:27`, `bakerydemo/wsgi.py:31`. 3.12에서 동작하는지는 추측
- **깨질 수 있는 기능**: 전부 (기동). dotenv는 manage.py와 wsgi.py가 맨 먼저 부름
- **완료 상태**
  - Python 3.12 · Django 6에서 두 패키지(또는 대체품)를 설치할 수 있다
  - `manage.py`와 `wsgi.py`가 기동한다
  - `.env`가 있으면 값을 읽는다
  - 개발 모드에서 `/__debug__/`가 동작한다
- **확인 방법**
  - `kituv.py pip check -p .venv`
  - `.env`에 `DJANGO_DEBUG=on` 같은 값을 하나 넣고, shell에서 `import os; os.environ.get(...)`으로 읽히는지 본다
  - runserver 로그의 "Not reading … .env" 경고는 지금과 같게 나오면 정상이다
- **얽힘**: #1(Django 판에 맞춰 함께 올림)

### #15 운영 의존성 — 막음 (운영)
- **gap 줄**: P9, P10, P11, P12, P13
- **근거**
  - `requirements/production.txt:2`(elasticsearch 5.5.3), `:4`, `:7`(whitenoise<5.1), `:8-10`, `:12-15`
  - 설정: `bakerydemo/settings/production.py:36-45`, `bakerydemo/settings/production.py:51-54`(`elasticsearch5`), `bakerydemo/settings/production.py:91-110`
  - ES5·6 백엔드는 6.0에서 제거됨 (W6.0). whitenoise 최신 6.12는 Django 6.0을 지원함. 나머지(storages, dj-database-url, django-redis, cache-url, boto3·botocore·google-cloud-storage·aws-requests-auth)는 옛 판의 Python 3.12·Django 6 호환이 추측 (PyPI)
  - 개발 .venv에는 설치되어 있지 않음
- **깨질 수 있는 기능**: 운영 환경에서 5 검색(Elasticsearch), 8 이미지(S3/GCS), 모든 화면의 정적 파일, DB와 캐시 연결
- **완료 상태**
  - `requirements.txt`(= production)가 Python 3.12 venv에 충돌 없이 설치된다
  - 운영 설정으로 `check --deploy`가 오류 없이 돈다
  - 검색 백엔드가 Elasticsearch 7 이상이나 OpenSearch, 또는 DB 백엔드로 정해져 있다
- **확인 방법**
  - 버리는 venv를 따로 만들어 `requirements.txt`를 설치한다. 개발 .venv는 건드리지 않는다
  - 그 venv에서 `$env:DJANGO_SETTINGS_MODULE='bakerydemo.settings.production'; python manage.py check --deploy`
  - `ELASTICSEARCH_ENDPOINT`를 쓰는 경우 스테이징에서 `/search/?q=bread`를 #6과 같은 방법으로 견준다
- **얽힘**: #13, #6

### #16 초기 데이터 픽스처 — 막음 (새 환경)
- **gap 줄**: D4
- **근거**
  - `bakerydemo/base/fixtures/bakerydemo.json:1142`(`wagtailsearch.query`), `bakerydemo/base/fixtures/bakerydemo.json:1163`(`querydailyhits`), `bakerydemo/base/fixtures/bakerydemo.json:1451-1458`(`permission_type`)
  - Page 항목에 `locale` 키가 0개임
  - 이 픽스처를 부르는 곳: `app.json:12`, `docker-entrypoint.sh:17-18`, `bakerydemo/base/management/commands/load_initial_data.py:41`
  - 5.0·6.0에 Query가 옮겨지고 `permission_type`이 제거됨. 7.3부터 Page 픽스처에 `locale_id`가 꼭 있어야 함 (W5.0, W6.0, W7.3)
- **깨질 수 있는 기능**: 8 데이터 — 새로 띄우는 환경(배포 후 postdeploy, Docker)에서 페이지 30개와 이미지 37개가 들어가지 않음
- **완료 상태**: 빈 DB에서 `migrate` 다음 `load_initial_data`가 끝까지 돈다. 결과 화면과 API가 기준선과 같다 (페이지 30, 이미지 37)
- **확인 방법**
  - 새 SQLite 파일로 `migrate`와 `load_initial_data`를 돌린다. 기존 `bakerydemodb`는 복사해 두고 건드리지 않는다
  - 그 DB로 서버를 띄워 #11의 API 비교를 한 번 더 한다
- **얽힘**: #5(Query 모델), #1(권한 D2, 7.3의 locale), #7(픽스처의 본문이 문자열이라 JSON 본문으로 잘 읽히는지 함께 봄)

---

## 올리지 않은 줄 (12줄)

| gap 줄 | 무엇 | 올리지 않은 이유 |
|---|---|---|
| P14 | psycopg2, uwsgi | 고정 범위 안에 Python 3.12와 맞는 판이 있다 (gap: 문제 없음) |
| C8 | `BASE_URL` | 관리자 알림 메일의 링크에만 쓰여 keep 기능과 무관하고, 기동도 막지 않는다 |
| C13 | `DEFAULT_AUTO_FIELD` | 직접 정해 두어서 Django 6.0의 기본값 변경과 상관없다 (gap: 문제 없음) |
| C17 | 관리자의 `classname="full"`, `fa-*` 아이콘 | 관리자 화면의 모양만 바뀌고, keep 기능과 기동에 영향이 없다 |
| C18 | Python 3.12에서 빠진 모듈, 인자 없는 `format_html()` | 저장소 코드와 패키지에서 쓰는 곳이 없다 (gap: 문제 없음) |
| T2 | `{% wagtailuserbar %}` | 로그인한 편집자에게만 보이고, 문제 되는 인자 2개짜리 훅이 이 저장소에는 없다 |
| T3 | 문의 폼에 aria 속성이 붙음 | 속성이 늘 뿐 칸, 오류, 감사 화면의 동작은 그대로다. 확인은 #10에서 함께 한다 |
| T4 | `pageurl`, `image`, `richtext` 등 템플릿 태그·필터 | 공식 노트에 바뀐다는 근거가 없다. 결과는 #7과 #12의 HTML 비교에서 함께 드러난다 |
| T5 | sitemap의 alternate 링크 | keep의 요구는 "200으로 응답"이고, 로케일이 en 하나라 항목 수도 같다 |
| F2 | ☰ 메뉴 (jQuery·Bootstrap 정적 파일) | 업그레이드 대상 밖의 정적 파일이다. 확인은 0.의 좁은 화면 캡처 비교로 한다 |
| F3 | 편집 막대가 넣는 JS·CSS | 편집자에게만 보이고, 부딪힌다는 근거가 없다 (추측) |
| D8 | Site 레코드, 리디렉트 0건 | Site는 바뀐다는 근거가 없고, 리디렉트는 데이터가 0건이다. API의 `detail_url`은 #11에서 함께 확인한다 |
