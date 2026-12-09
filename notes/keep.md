# 지킬 기능 체크리스트

요청(notes/request.md)의 「유지할 기능」을 큰 항목으로 두고, 코드와 실행 화면(2026-12-09, runserver 8040)에서 확인한 세부를 아래에 붙였다.
관리자 화면(/admin/, /django-admin/)은 다루지 않는다.

## 1. 메뉴 — 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
- [ ] 위쪽 로고("The Wagtail Bakery")를 누르면 홈 `/`로 간다
- [ ] 위 메뉴에 Breads · Locations · Blog · Gallery · Contact Us · About 6개가 있고, 하위 메뉴가 있으면 펼쳐진다
- [ ] 지금 보고 있는 페이지의 메뉴 항목이 강조된다
- [ ] 좁은 화면에서 ☰ 단추(Mobile menu)로 메뉴를 열고 닫는다 (jQuery 1.12 + Bootstrap 3 `data-toggle="collapse"`)
- [ ] 위쪽 검색창에서 검색하면 `/search/?q=…`로 간다
- [ ] 홈이 아닌 화면에는 경로 표시(Home › …)가 있다
- [ ] 아래쪽 푸터에 FooterText 스니펫 내용이 보인다
- [ ] 브라우저 탭 제목은 SEO 제목이 있으면 그것을, 없으면 페이지 제목을 쓴다. 메타 description도 들어간다
- [ ] 안내 메시지가 보인다 (예: 없는 태그로 들어가면 "There are no blog posts tagged with …")
- [ ] 없는 주소로 가면 404 화면이 뜬다

### 홈 `/`
- [ ] 큰 배경 이미지 위에 제목, hero 문구, CTA 단추가 있다. CTA를 누르면 `/about/`으로 간다
- [ ] 프로모션 영역에 이미지, 제목, 본문이 보인다
- [ ] 추천 영역 1은 자식 페이지 최대 4개(이미지·제목), 2는 최대 3개(이미지·제목·소개 15단어), 3은 최대 6개를 보여 준다 (지금은 빵·매장·블로그가 연결됨)
- [ ] 본문(StreamField)이 보인다

### 그 밖의 화면
- [ ] 갤러리 `/gallery/`: 배경 이미지, 소개, 지정한 컬렉션의 이미지를 썸네일과 제목으로 보여 준다
- [ ] About `/about/`(StandardPage): 배경 이미지, 소개, 본문이 보인다
- [ ] `/sitemap.xml`이 200으로 응답한다
- [ ] 개발 모드에서 `/favicon.ico`가 빵 아이콘으로 넘어간다

## 2. 블로그 — 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
- [ ] 목록 `/blog/`: 글 6개가 발행일 최신순(`-date_published`)으로 나온다
- [ ] 글마다 이미지, 제목, 소개(15단어), 발행일, 저자가 보인다
- [ ] 목록 위쪽에 하위 글들의 태그가 알파벳순으로 모두 나온다 (baking, dessert, fermentation, fire, grain, sandwich, soda, yeast)
- [ ] 태그 필터 `/blog/tags/<slug>/`: 그 태그가 붙은 글만 남고, 어떤 태그로 걸렀는지 보여 준다
  - 태그 링크는 끝에 `/`가 없고(`/blog/tags/baking`), 301로 `/blog/tags/baking/`에 넘어간다
  - 없는 태그로 가면 302로 `/blog/`에 돌아가고 안내 메시지가 뜬다
- [ ] 글 `/blog/<slug>/`: 배경 이미지와 제목, 소개, 저자(50px 아바타와 이름), 발행일, 본문(제목·문단·이미지·인용·임베드 블록), 태그 링크가 보인다

## 3. 빵 — 빵마다 원산지와 종류가 보인다
- [ ] 목록 `/breads/`: 빵 11개가 처음 발행된 시각 최신순(`-first_published_at`)으로, 한 쪽에 12개씩 나온다
  - 쪽 넘김은 `?page=`. 잘못된 값이면 1쪽, 범위를 넘으면 마지막 쪽
- [ ] 목록의 빵마다 이미지, 이름, 원산지, 종류가 보인다
- [ ] 상세 `/breads/<slug>/`: 이름, 이미지, 소개, 본문, 원산지(Origin), 종류(Bread type), 재료 목록이 보인다

## 4. 매장 — 영업시간과 영업 상태 문구가 보인다
- [ ] 목록 `/locations/`: 매장 6개가 이름순으로 나오고, 매장마다 이미지, 이름, 주소, 위경도가 보인다
- [ ] 상세 `/locations/<slug>/` 영업 상태 문구: 지금 요일·시각이 영업시간 안이면 "This location is currently open", 아니면 "Sorry, this location is currently closed"
- [ ] 상세 영업시간: 요일마다 열고 닫는 시각, 휴무일이면 휴무 표시
- [ ] 상세 주소(줄바꿈 유지), 본문, Google 지도(위경도에 마커)

## 5. 검색 — 검색하면 맞는 글 · 빵 · 매장이 나온다
- [ ] `/search/?q=`로 검색하면 맞는 블로그 글, 빵, 매장이 나온다 (지금은 DB 검색 백엔드)
- [ ] 결과는 한 쪽에 10개, `?page=`로 넘긴다 (잘못된 값·범위 밖은 빵 목록과 같은 규칙)
- [ ] 결과마다 종류(블로그/매장 등), 제목 링크, 설명이 보인다
- [ ] 검색어가 없거나 결과가 없으면 "없음" 안내가 나온다
- [ ] 검색할 때마다 검색어와 조회수가 기록된다 (`Query.add_hit()`)

## 6. 문의 — 문의를 보내면 감사 화면이 뜬다
- [ ] `/contact-us/` 입력 칸: `subject`, `your_name`, `your_email`(이메일 형식), `purpose`(선택형), `body`. 필수 칸에 표시가 있다
- [ ] 필수 칸이 비었거나 형식이 틀리면 오류를 보여 준다
- [ ] 보내면 감사 화면(thank_you_text)이 뜨고, 보낸 내용이 저장되며 메일이 발송된다 (개발 환경에서는 콘솔 출력)

## 7. 외부 연동 API — /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
- [ ] 엔드포인트 3개: `pages/`, `images/`, `documents/`
- [ ] pages 목록 응답 모양 `{"meta":{"total_count":30},"items":[…]}`
  - 항목마다 `id`, `title`, `meta`(`type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `locale`)
  - `type` 값이 그대로다: `base.HomePage`, `breads.BreadPage`, `blog.BlogPage`, `locations.LocationPage` 등
- [ ] pages 상세 `/pages/<id>/`의 `meta`에는 목록 항목에 더해 `show_in_menus`, `seo_title`, `search_description`, `alias_of`, `parent`가 있다
- [ ] 모델에 `api_fields`가 없어 `fields=*`를 줘도 본문 필드는 나오지 않는다 (새 필드가 생겨도 응답이 바뀐다)
- [ ] `?type=`, `?offset=`, `?limit=`가 동작하고, `limit`이 20을 넘으면 `"limit cannot be higher than 20"` 오류가 난다
- [ ] images는 37건, `meta`에 `type`, `detail_url`, `tags`, `download_url`. documents는 0건
- [ ] `/api/v2/` 자체는 404다
- [ ] 페이지 id가 그대로다 (홈=60, 블로그 목록=61 …). id·slug·URL이 바뀌면 외부 연동이 깨진다
- [ ] `detail_url`/`html_url`이 DB의 Site 설정(지금 `127.0.0.1:8000`)으로 만들어진다

## 8. 데이터 — DB의 페이지와 이미지가 그대로다
- [ ] 페이지 30개, 이미지 37개, 스니펫(People, FooterText, Country, BreadType, BreadIngredient), 블로그 태그, 매장 영업시간, 문의 제출 기록이 마이그레이션 뒤에도 그대로다
- [ ] 이미지 원본(media)과 이미 만든 썸네일 크기가 그대로 나온다
