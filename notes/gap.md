# 올리기를 막는 것과 깨질 위험 — Wagtail 8.1 · Django 6 · Python 3.12

2026-12-09 조사. 고치거나 설치하지 않고 읽기만 했다.
근거: `py -3.12 ..\setup\kituv.py pip list -p .venv` 출력, 코드와 픽스처, Wagtail 「Upgrading Wagtail」 지원 표와 3.0~8.1 릴리스 노트, Django 4.1~6.0 릴리스 노트, PyPI 메타데이터.
공식 문서와 PyPI는 하위 에이전트가 읽고 요약해 온 내용이다. 공식 문서에 없거나 직접 확인하지 못한 것은 「추측」이라고 적었다.

**지금 설치된 판**: Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3 · taggit 2.1.0 · modelcluster 5.3 · treebeard 4.7.1 · DRF 3.15.1 · Willow 1.4.1 · Pillow 9.5.0 · wagtailfontawesome 1.1.4 · debug-toolbar 3.8.1 · setuptools 81.0.0. 운영용 패키지(production.txt)는 설치되어 있지 않다.

종류: **막음** = 설치·기동·마이그레이션이 실패함. **위험** = 돌기는 하지만 기능이 바뀌거나 깨질 수 있음.

| # | 구분 | 무엇 | 종류 | 요구 범위 · 공식 근거 | 코드 근거 (파일:줄) | keep.md 기능 | 확인 |
|---|---|---|---|---|---|---|---|
| P0 | 패키지 | 올리는 경로 | 막음 | U: "한 번에 기능 판 하나씩"이라고 권함 → 2.16 → 3.0 → … → 8.1, 약 20단계. 지원 표 기준으로 Python 3.12는 Wagtail 5.2부터, Django 6.0은 7.2부터 쓸 수 있고, 8.1은 Django 5.2·6.0·6.1과 Python 3.11~3.15를 지원함 | `requirements/base.txt:3` | 전부 | 확인 |
| P1 | 패키지 | Python 판 고정 | 막음 | Wagtail 8.1.1은 `requires_python >=3.11`, Django 6.0은 `>=3.12`를 요구함 (PyPI, D6.0) | `runtime.txt:1`, `Dockerfile:1`, `Dockerfile:33`, .venv의 3.10.22 | 전부 | 확인 |
| P2 | 패키지 | `Django>=4.0,<4.1` | 막음 | Wagtail 8.1.1은 `Django>=5.2`를 요구함 (PyPI). Wagtail 2.16은 Django 3.2·4.0만 지원함 (U) | `requirements/base.txt:1` | 전부 | 확인 |
| P3 | 패키지 | `wagtail>=2.16,<2.17` | 막음 | 목표는 8.1 (8.1.1이 2026-12-07에 올라옴, PyPI) | `requirements/base.txt:3` | 전부 | 확인 |
| P4 | 패키지 | Wagtail이 함께 끌어올리는 패키지 (requirements에는 고정되어 있지 않음) | 위험 | Wagtail 8.1.1이 요구하는 범위: taggit `>=5.0,<7` (지금 2.1.0), modelcluster `>=6.5,<7` (5.3), treebeard `>=4.8,<6` (4.7.1), DRF `>=3.18` (3.15.1), django-filter `>=23.3` (21.1), Willow `>=1.11,<2` (1.4.1), bs4 `>=4.13.3`, draftjs_exporter `>=7.3`. 새로 들어오는 것: laces, django-tasks, modelsearch, django-ninja, pydantic (PyPI) | — | 2 블로그 태그, 7 API (DRF) | 확인 |
| P5 | 패키지 | `django-debug-toolbar>=3.2,<4` | 막음 | 최신 9.0.0은 `django>=5.2`를 요구함 (PyPI). 3.x가 Django 6에서 동작하는지는 추측 (안 될 것으로 봄) | `requirements/base.txt:5`, `bakerydemo/settings/base.py:66`, `bakerydemo/settings/base.py:78`, `bakerydemo/urls.py:5`, `bakerydemo/urls.py:24` | 없음 (개발 도구) | 확인 / 추측 |
| P6 | 패키지 | `wagtailfontawesome>=1.1.3,<1.2` | 막음 | 최신 1.2.1(2020-01-20)도 Django·Wagtail 판 범위를 밝히지 않음 (PyPI). 설치된 1.1.4는 `pkg_resources`와 `wagtail.core.hooks`를 import하는데, `wagtail.core`는 5.0에서 없어짐 (W5.0). 1.2.1의 코드는 보지 않았음 (추측) | `requirements/base.txt:4`, `bakerydemo/settings/base.py:65`, `.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:2`, `.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:11` | 1 메뉴 (아이콘, T1·F1 참고) | 확인 (1.1.4) / 추측 (1.2.1) |
| P7 | 패키지 | `pkg_resources` | 위험 | setuptools 81.0.0이 이미 deprecated 경고를 냄 (runserver 로그에서 봄). 3.12 venv에 setuptools가 기본으로 없어서 P6이 ImportError를 낼 수 있음 (추측) | 위와 같음 | 1 | 확인 (경고) / 추측 |
| P8 | 패키지 | `django-dotenv==1.4.1` | 위험 | 최신 1.4.2(2017)의 classifier가 Python 3.4까지임. 3.12에서 동작하는지는 추측 | `requirements/base.txt:2`, `manage.py:5`, `manage.py:9`, `bakerydemo/wsgi.py:27`, `bakerydemo/wsgi.py:31` | 전부 (기동) | 추측 |
| P9 | 패키지 | `elasticsearch==5.5.3`과 `elasticsearch5` 백엔드 | 막음 (운영) | ES5·6 백엔드는 5.1에서 deprecated, 6.0에서 제거됨 (W5.1, W6.0). 클라이언트 5.5.3의 classifier는 Python 3.6까지 (PyPI) | `requirements/production.txt:2`, `bakerydemo/settings/production.py:51-54` | 5 검색 (운영) | 확인 |
| P10 | 패키지 | `whitenoise>=5.0,<5.1` | 막음 (운영) | 최신 6.12는 Django 4.2~6.0과 Python 3.10 이상을 지원함 (PyPI). 5.0이 Django 6에서 도는지는 추측 | `requirements/production.txt:7`, `bakerydemo/settings/production.py:91-92` | 운영의 정적 파일 (모든 화면의 모양) | 확인 / 추측 |
| P11 | 패키지 | `django-storages>=1.8,<1.9` | 위험 (운영) | 최신 1.14.6도 classifier가 Django 5.1, Python 3.12까지라서 Django 6 지원은 표시되지 않음 (PyPI) | `requirements/production.txt:10`, `bakerydemo/settings/production.py:94-110` | 8 운영의 이미지 | 추측 |
| P12 | 패키지 | `dj-database-url==0.4.1`, `django-redis==5.2.0`, `django_cache_url==2.0.0` | 위험 (운영) | 최신 판 기준: dj-database-url 3.1.2는 `django>=4.2`, django-redis 7.0.0은 `Django>=5.2,<7`, django-cache-url 3.4.6은 classifier가 Django 6.0까지 (PyPI). 고정된 옛 판의 호환성은 추측 | `requirements/production.txt:4`, `requirements/production.txt:14-15`, `bakerydemo/settings/production.py:36-45` | 운영 기동 | 추측 |
| P13 | 패키지 | `boto3==1.9.189`, `botocore<1.13`, `google-cloud-storage==1.20.0`, `aws-requests-auth==0.4.0` | 위험 (운영) | 모두 2017~2019년 판이고 classifier가 Python 3.7까지임 (PyPI). 3.12에서는 안 될 것으로 봄 (추측) | `requirements/production.txt:8-9`, `requirements/production.txt:12-13` | 8 운영의 이미지, 5 운영 검색 | 추측 |
| P14 | 패키지 | `psycopg2>=2.7,<3.0`, `uwsgi>=2.0.17,<2.1` | 문제 없음 | 범위 안에서 psycopg2 2.9.13(`>=3.10`)을 쓸 수 있고, D6.0은 2.9.9가 Python 3.12와 맞는 첫 판이라고 적음. uWSGI 2.0.31은 메타데이터가 없음 (추측) | `requirements/production.txt:5-6` | — | 확인 / 추측 |
| C1 | 코드 | 옛 모듈 경로 `wagtail.core` | 막음 | 3.0에 옮겨짐, 4.2부터 경고, **5.0에서 제거**. 3.0에 `wagtail updatemodulepaths` 명령이 생김 (W3.0, W4.2, W5.0). urls.py에서 실패하므로 **사이트 전체**가 안 뜸 | `bakerydemo/urls.py:9`, `bakerydemo/base/models.py:16-17`, `bakerydemo/base/blocks.py:3`, `bakerydemo/base/templatetags/navigation_tags.py:3`, `bakerydemo/blog/models.py:14-15`, `bakerydemo/breads/models.py:10-11`, `bakerydemo/locations/models.py:9`, `bakerydemo/locations/models.py:11`, `bakerydemo/search/views.py:5`, `bakerydemo/base/management/commands/load_initial_data.py:8` | 전부 | 확인 |
| C2 | 코드 | `INSTALLED_APPS`의 `'wagtail.core'` | 막음 | 릴리스 노트는 이 줄을 따로 언급하지 않음. C1과 함께 깨질 것으로 봄 | `bakerydemo/settings/base.py:60` | 전부 | 추측 |
| C3 | 코드 | `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel` | 막음 | 3.0에서 `FieldPanel`로 바꾸라고 함, **5.0에서 제거**. `PageChooserPanel`은 제거 목록에 없음 (W3.0, W5.0) | `bakerydemo/base/models.py:8-19`, `bakerydemo/blog/models.py:13`, `bakerydemo/blog/models.py:16`, `bakerydemo/blog/models.py:18`, `bakerydemo/breads/models.py:7`, `bakerydemo/breads/models.py:14`, `bakerydemo/locations/models.py:10`, `bakerydemo/locations/models.py:13` | 전부 (기동) | 확인 |
| C4 | 코드 | `wagtail.contrib.modeladmin` | 막음 | 5.1에서 deprecated, **6.0에서 제거**. 외부 패키지 `wagtail-modeladmin`이나 snippets ViewSet으로 바꾸라고 함 (W5.1, W6.0) | `bakerydemo/settings/base.py:57`, `bakerydemo/base/wagtail_hooks.py:1-2`, `bakerydemo/base/wagtail_hooks.py:71-72` | 관리자 메뉴만 (keep 범위 밖). 그러나 기동이 막힘 | 확인 |
| C5 | 코드 | `wagtail.search.models.Query` | 막음 | 5.0에 `wagtail.contrib.search_promotions`로 옮겨짐, **6.0에 `wagtail.search`에서 없어짐** (W5.0, W6.0). urls.py가 이 뷰를 import하므로 사이트 전체가 안 뜸. 옮긴 뒤 `Query.get()`·`add_hit()`이 같은지는 추측 | `bakerydemo/search/views.py:6`, `bakerydemo/search/views.py:38-41`, `bakerydemo/urls.py:11` | 5 검색 기록, 전부 (기동) | 확인 / 추측 |
| C6 | 코드 | 마이그레이션 8개가 `wagtail.core.blocks/fields`를 import함 | 막음 | 5.0에서 제거됨. StreamField의 `use_json_field`는 "5.0 전에 만든 마이그레이션"이면 없어도 됨 (W5.0) | `bakerydemo/base/migrations/0001_initial.py:8-9`, `bakerydemo/blog/migrations/0001_initial.py:10-11`, `bakerydemo/breads/migrations/0001_initial.py:8-9`, 그리고 각 앱의 `0002`/`0003_auto_20170329_0055.py`와 `bakerydemo/locations/migrations/0001_initial.py` | 8 데이터 (`migrate`) | 확인 |
| C7 | 코드 | 모델과 마이그레이션이 어긋나 있음 (`blog/0004_alter_blogpagetag_tag`) | 위험 | taggit은 4.0부터 3.0 이상, 8.1부터 5.0 이상이 필요함 (W4.0, PyPI). 지금 `makemigrations --check`를 돌리면 이 마이그레이션이 나옴 | `bakerydemo/blog/models.py:44-50` | 2 블로그 태그, 8 | 확인 |
| C8 | 코드 | `BASE_URL` | 위험 (관리자) | 3.0에 `WAGTAILADMIN_BASE_URL`로 이름이 바뀜, 5.0부터 "no longer recognized" (W3.0, W5.0). 관리자 알림 메일의 링크에만 영향 | `bakerydemo/settings/dev.py:8`, `bakerydemo/settings/production.py:34` | 범위 밖 | 확인 |
| C9 | 코드 | `WAGTAILSEARCH_BACKENDS`의 `'INDEX'` | 위험 | 7.2에 `INDEX_PREFIX`로 바뀌고 8.0에서 옛 이름이 없어짐 (W7.2, W8.0). DB 백엔드에 어떤 영향이 있는지는 추측 | `bakerydemo/settings/base.py:182` | 5 검색 | 확인 / 추측 |
| C10 | 코드 | 검색 엔진 내부 | 위험 | 7.2부터 외부 라이브러리 modelsearch를 씀. 6.4부터 색인 갱신이 django-tasks 작업으로 바뀌어 커밋 뒤에 돔 (W6.4, W7.2). DB 백엔드에서 `update_index`를 다시 돌려야 하는지는 노트에 없음 → 다시 돌리기 전에는 결과가 0건일 수 있음 (추측) | `bakerydemo/settings/base.py:179-184`, `bakerydemo/search/views.py:24-34` | 5 검색: 결과가 나온다 | 추측 |
| C11 | 코드 | 운영의 `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE` | 위험 (운영) | 4.2에서 deprecated, **5.1에서 제거**되고 `STORAGES`로 바뀜 (D4.2, D5.1). 오류가 나는지 조용히 무시되는지는 노트에 없음. 무시되면 운영에서 whitenoise와 S3/GCS 미디어가 꺼짐 (추측) | `bakerydemo/settings/production.py:92`, `bakerydemo/settings/production.py:101`, `bakerydemo/settings/production.py:110` | 8 운영의 이미지, 운영의 모든 화면 모양 | 확인 / 추측 |
| C12 | 코드 | `USE_L10N` | 위험 낮음 | 5.0에서 제거됨. 노트는 오류가 나는지 무시되는지 밝히지 않음 (D5.0). 날짜·시각 기본 형식이 바뀐다는 말도 없음 | `bakerydemo/settings/base.py:152` | 2 블로그 날짜 "March 21, 2019", 4 영업시간 "8 a.m." | 추측 |
| C13 | 코드 | `DEFAULT_AUTO_FIELD` | 문제 없음 | 6.0에서 기본값이 BigAutoField로 바뀌지만, 직접 정해 둔 프로젝트는 영향이 없음 (D6.0) | `bakerydemo/settings/base.py:91` | 8 | 확인 |
| C14 | 코드 | `RoutablePageMixin`, 그리고 `serve_preview` 재정의 | 위험 | 4.0에서 `serve_preview`가 `serve`에서 떨어져 `PreviewableMixin`으로 옮겨짐. `route`는 남고 `re_path`/`path`가 새로 생김 (W4.0). 6.2에 `routable_resolver_match`가 추가됨. 태그 화면에서 `render()`로 바로 응답하는 방식은 노트에 없음 | `bakerydemo/blog/models.py:181-202` | 2 블로그: 태그를 누르면 그 태그의 글만 | 확인 / 추측 |
| C15 | 코드 | 문의 폼 (`AbstractEmailForm`) | 위험 | 3.0: `form_data`가 JSONField로 바뀌고 받는·보내는 주소를 검증함. 4.1: `EmailFormMixin`으로 분리됨. 6.4: related_name 검증. 8.0: `submissions_list_view_class` 제거 (W3.0, W4.1, W6.4, W8.0). Django 6.0은 메일을 파이썬의 새 email API로 만듦 (D6.0). 메일 본문이 지금과 같을지는 추측 | `bakerydemo/base/models.py:330-366` | 6 문의: 감사 화면, 저장, 메일 | 확인 / 추측 |
| C16 | 코드 | API v2 | 위험 | 4.0: 사이트별 필터가 생김. 5.2: 여러 필드로 정렬. 7.1: `find`가 상세로 넘길 때 쿼리를 유지함. 8.0: v2에서 리치텍스트를 HTML로 내보냄. 이 저장소에는 `api_fields`가 없어 영향 없음 (코드 확인). **8.1: v2는 그대로지만 8.2부터 deprecated, 9.0에서 제거됨** (W8.1). meta 항목, limit, `detail_url`이 바뀐다는 말은 노트에 없음. DRF가 3.15에서 3.18 이상으로 오를 때 오류 문구가 바뀌는지는 추측 | `bakerydemo/api.py:13-15`, `bakerydemo/urls.py:23` | 7 API: 항목 이름과 값 | 확인 / 추측 |
| C17 | 코드 | 관리자 화면 전용: `classname="full"`과 `fa-*` 아이콘 | 위험 (관리자) | 4.0에서 `classname="full"` 지원이 없어짐. 6.0에서 Wagtail 아이콘 폰트가 없어져 SVG만 씀 (W4.0, W6.0). `fa-` 이름을 직접 언급한 노트는 없음 | `bakerydemo/base/blocks.py:48`, `bakerydemo/base/blocks.py:59`, `bakerydemo/base/blocks.py:66`, `bakerydemo/base/wagtail_hooks.py:43`, `bakerydemo/base/wagtail_hooks.py:51`, `bakerydemo/base/wagtail_hooks.py:64`, 그리고 모델의 `classname="full"` 여러 줄 | 범위 밖 | 확인 / 추측 |
| C18 | 코드 | Python 3.12에서 빠진 모듈(distutils, imp 등)과 인자 없는 `format_html()` | 문제 없음 | 저장소 코드에는 쓰는 곳이 없음 (grep). wagtailfontawesome은 `format_html`에 인자를 넘김. 인자 없는 호출은 D6.0에서 제거됨 | `.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:18-19` | — | 확인 |
| T1 | 템플릿 | `{% load wagtailfontawesome %}{% fontawesome_css %}` | 막음 | P6 때문에 이 패키지를 빼면 **모든 화면**이 템플릿 오류로 실패함. 모든 화면이 base.html을 거쳐 head.html을 씀 | `bakerydemo/templates/includes/head.html:30-31`, `bakerydemo/templates/base.html:4` | 전부 | 확인 (코드) |
| T2 | 템플릿 | `{% wagtailuserbar %}` | 위험 낮음 | 4.2부터 `wagtail-userbar` 웹 컴포넌트(shadow DOM)와 접근성 검사기를 그림. 8.0부터 인자 2개짜리 훅이 실패하는데, 이 저장소에는 그런 훅이 없음 (W4.2, W8.0). 로그인한 편집자에게만 보임 | `bakerydemo/templates/base.html:8` | 범위 밖 (편집자) | 확인 |
| T3 | 템플릿 | 문의 폼을 손으로 그리는 부분 (`{{ field }}`, `label_tag`) | 위험 낮음 | 5.0부터 위젯에 `aria-describedby`와 `aria-invalid`가 붙음 (D5.0). `label_tag`는 4.1에 인자가 하나 늘었을 뿐임 (D4.1) | `bakerydemo/templates/base/form_page.html:37-48` | 6 문의 | 확인 |
| T4 | 템플릿 | `{% pageurl %}`, `{% image %}`, `richtext`, `truncatewords`, `linebreaks` | 위험 낮음 | 업그레이드 항목에 나오지 않음 (W6.x~8.1, D4.1~6.0) | `bakerydemo/templates/blog/blog_index_page.html:28-35`, `bakerydemo/templates/locations/location_page.html:70` 등 | 2·3·4 | 추측 (그대로일 것) |
| T5 | 템플릿 | sitemap | 위험 낮음 | 8.1: `WAGTAIL_I18N_ENABLED`가 True면 모든 로케일의 트리와 alternate 링크가 들어감 (W8.1). DB의 로케일은 en 하나뿐이라 항목 수는 같고, alternate 링크가 붙는지는 추측. Django 5.0의 https 기본값은 요청 밖에서 만들 때만 적용됨 (D5.0) | `bakerydemo/urls.py:22`, `bakerydemo/settings/base.py:189-195` | 1 `/sitemap.xml` | 확인 / 추측 |
| F1 | 프런트 | Font Awesome CSS | 위험 높음 | Font Awesome CSS를 P6 패키지가 공급하므로, 빼면 푸터 아이콘 3개와 경로 표시의 집 아이콘이 사라짐 | `bakerydemo/templates/includes/footer.html:9-27`, `bakerydemo/templates/tags/breadcrumbs.html:11` | 1 메뉴·공통 | 확인 (코드) |
| F2 | 프런트 | ☰ 메뉴 (jQuery 1.12.4, Bootstrap 3 정적 파일) | 위험 낮음 | Python 패키지가 아니라 업그레이드 대상이 아님 | `bakerydemo/templates/base.html:42-43`, `bakerydemo/templates/includes/header.html:8` | 1 ☰ 단추 | 추측 (그대로일 것) |
| F3 | 프런트 | 편집 막대가 넣는 JS·CSS | 위험 낮음 | 4.2부터 웹 컴포넌트로 바뀜 (W4.2). 사이트의 jQuery·Bootstrap과 부딪히는지는 확인하지 않음 | `bakerydemo/templates/base.html:8` | 범위 밖 | 추측 |
| D1 | 데이터 | StreamField 7개를 텍스트에서 JSON으로 | 위험 높음 | 3.0: `use_json_field=True`를 붙이고 마이그레이션하라고 함. SQLite에 JSON1이 필요함 (Python 3.12의 SQLite는 3.49.1이라 충족). 5.0부터 필수, 6.0부터 인자가 의미 없음 (W3.0, W5.0, W6.0). 변환한 본문이 그대로인지는 추측 | `bakerydemo/base/models.py:124`, `bakerydemo/base/models.py:174`, `bakerydemo/base/models.py:306`, `bakerydemo/base/models.py:350`, `bakerydemo/blog/models.py:70`, `bakerydemo/breads/models.py:101`, `bakerydemo/locations/models.py:142` | 8 데이터, 모든 화면의 본문 | 확인 / 추측 |
| D2 | 데이터 | `GroupPagePermission.permission_type` | 막음 (건너뛰면) | 5.1: `permission` FK로 바뀌고 시스템 체크가 값을 자동으로 채움. **6.0: 필드 제거** (W5.1, W6.0). 5.1~5.2를 거치지 않고 6.0으로 가면 권한 데이터가 옮겨지지 않음 | `bakerydemo/base/fixtures/bakerydemo.json:1451-1458` (DB에도 있을 것으로 봄) | 범위 밖 (편집 권한) | 확인 / 추측 (DB 건수) |
| D3 | 데이터 | 검색어 기록 4건 (Query, QueryDailyHits) | 위험 | 5.0에 search_promotions로 옮겨짐. 일별 조회수는 `copy_daily_hits_from_wagtailsearch`를 **손으로** 돌려야 옮겨짐 (W5.0) | `bakerydemo/search/views.py:38-41`, `bakerydemo/settings/base.py:44` | 5 검색: 검색어와 조회수 기록 | 확인 |
| D4 | 데이터 | 초기 데이터 픽스처 | 막음 (새 환경) | 5.0·6.0: `wagtailsearch.query`가 옮겨짐. 6.0: `permission_type` 제거. **7.3: Page 픽스처에 `locale_id`가 꼭 있어야 함** (W7.3). 이 픽스처에는 `locale` 키가 0개임 | `bakerydemo/base/fixtures/bakerydemo.json:1142`, `bakerydemo/base/fixtures/bakerydemo.json:1163`, `bakerydemo/base/fixtures/bakerydemo.json:1451-1458`, `app.json:12`, `docker-entrypoint.sh:17-18` | 8 (새로 띄우는 환경의 데이터) | 확인 |
| D5 | 데이터 | 문의 제출 기록 1건 (2019) | 위험 | 3.0에서 `form_data`가 JSONField로 바뀜 (W3.0). 기존 행이 제대로 변환되는지는 추측 | `bakerydemo/base/models.py:330-342` | 6 문의 저장, 8 | 확인 / 추측 |
| D6 | 데이터 | 이미지 원본 39개 (jpg/jpeg 38개, png 1개)와 썸네일 | 위험 | 4.2에 Willow로 전환. 7.3에 **새로 만드는 썸네일의 JPEG 기본 화질이 85에서 76으로 낮아짐**. 8.0에 AVIF·WebP를 PNG로 바꾸지 않게 됨 → 그런 파일이 없어 영향 없음. 6.3에 이미지 description 필드가 생김 (W4.2, W6.3, W7.3, W8.0) | `bakerydemo/media/original_images/`, `bakerydemo/templates/base/home_page.html:7`, `bakerydemo/templates/tags/gallery.html:4` 등 | 8 썸네일 크기·모양, 화면의 모든 이미지 | 확인 |
| D7 | 데이터 | 블로그 태그 (taggit 2.1에서 5 이상으로) | 위험 | P4·C7과 같은 원인. taggit 쪽 마이그레이션이 태그 데이터를 그대로 두는지는 추측 | `bakerydemo/blog/models.py:44-50`, `bakerydemo/blog/models.py:213-218` | 2 태그 목록과 필터 | 추측 |
| D8 | 데이터 | Site 레코드 (`127.0.0.1:8000`)와 리디렉트(0건) | 위험 낮음 | Site는 업그레이드 항목에 없음. 7.3에서 리디렉트 경로를 저장·비교하는 방식이 바뀌었지만 지금 리디렉트가 0건이라 영향 없음 (W7.3) | `bakerydemo/base/templatetags/navigation_tags.py:17`, `bakerydemo/settings/base.py:87` | 7 API의 `detail_url`, 1 sitemap | 추측 (Site) / 확인 (리디렉트) |

## keep.md 기능별로 본 위험 (위 표의 줄 번호)
- **1 메뉴**: 높음 — C1~C5, T1 때문에 사이트가 아예 안 뜨고, F1 때문에 아이콘이 사라진다. ☰ 메뉴(F2)는 낮음.
- **2 블로그**: 중간 — C14(태그 화면), C7·D7(태그 데이터), C12(날짜 형식, 추측).
- **3 빵**: 빵에만 있는 위험은 찾지 못했다. 본문(D1)과 썸네일(D6)은 공통 위험.
- **4 매장**: 낮음 — C12(영업시간 "8 a.m." 형식, 추측). 영업 상태 판정 코드는 바뀌는 API를 쓰지 않는다.
- **5 검색**: 높음 — C5(기동), C10(색인, 추측), C9, D3(기록), P9(운영).
- **6 문의**: 중간 — C15, T3, D5.
- **7 외부 연동 API**: 중간 — C16. 8.1에서는 v2가 그대로지만 **8.2에서 deprecated, 9.0에서 제거**된다. P4의 DRF도 영향을 준다.
- **8 데이터**: 높음 — C6, D1, D2, D4, D6, 운영은 C11.

## 공식 근거 약호
- **U**: https://docs.wagtail.org/en/stable/releases/upgrading.html
- **W3.0~W8.1**: https://docs.wagtail.org/en/stable/releases/〈판〉.html (W3.0, W4.0, W4.1, W4.2, W5.0, W5.1, W5.2, W6.0, W6.2, W6.3, W6.4, W7.2, W7.3, W8.0, W8.1)
- **D4.1~D6.0**: https://docs.djangoproject.com/en/dev/releases/〈판〉/
- **PyPI**: https://pypi.org/pypi/〈패키지〉/json (wagtail은 8.1.1, Django는 6.0)

## 문서끼리 어긋나는 곳
- W7.2는 업그레이드 절에 "Python 3.9 제거", 유지보수 목록에 "3.8 제거"라고 서로 다르게 적었다.
- modeladmin 제거 시점을 W5.0은 "6.0", W5.1은 "앞으로"라고 적었다. W6.0에서 실제로 제거되었으므로 표에는 6.0으로 적었다.
