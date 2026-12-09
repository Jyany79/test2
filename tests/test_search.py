"""keep.md 5절 검색 (52~56줄) — 검색하면 맞는 글 · 빵 · 매장이 나온다."""
from django.apps import apps
from django.conf import settings

from tests import support

# 검색어와 그 뜻
QUERIES = {
    "bread": "빵 · 블로그 글이 함께 나온다",
    "cake": "예제 데이터에서 결과가 가장 많다(8개)",
    "chocolate": "매장 · 블로그 글",
    "Reykjavik": "매장 하나",
    "yeast": "블로그 글 하나",
    "Bolani": "빵",
}


def results(screen):
    """검색 결과: [종류와 제목 줄, 링크 주소, 설명 줄들]."""
    out = []
    links = iter(screen.main_links())
    for heading, lines in support.sections(screen.main_lines())[1:]:
        link = next(links, ["", None])
        out.append([heading, link[1], lines])
    return out


def query_model():
    """검색어 기록 모델 — Wagtail 판에 따라 자리가 다르다."""
    for label in ("wagtailsearchpromotions", "wagtailsearch"):
        try:
            return apps.get_model(label, "Query")
        except LookupError:
            continue
    raise LookupError("Query")


def hits_table():
    Query = query_model()
    out = {}
    for query in Query.objects.order_by("query_string"):
        out[query.query_string] = sorted(
            [str(h.date), h.hits] for h in query.daily_hits.all())
    return out


class SearchTests(support.BakeryTestCase):
    def test_L52_search_finds_posts_breads_locations(self):
        """52: `/search/?q=`로 검색하면 맞는 블로그 글, 빵, 매장이 나온다 (지금은 DB 검색 백엔드)."""
        data = {"queries": QUERIES, "backend": "DB 검색 백엔드 (Elasticsearch가 아니다 — search/views.py:17의 갈림길)"}
        self.assertNotIn("elasticsearch", settings.WAGTAILSEARCH_BACKENDS["default"]["BACKEND"])
        observed = {}
        for query in data["queries"]:
            screen = self.screen("/search/?q=" + query, cache=False)
            observed[query] = [[heading, href] for heading, href, lines in results(screen)]
        kinds = {heading.split(" ")[0] for rows in observed.values() for heading, href in rows}
        self.assertTrue({"Blog", "Bread", "Location:"} <= kinds, kinds)
        self.expect(observed)

    def test_L53_paging(self):
        """53: 결과는 한 쪽에 10개, `?page=`로 넘긴다 (잘못된 값·범위 밖은 빵 목록과 같은 규칙).

        예제 데이터에서 결과가 가장 많은 검색어(cake)도 8개라 한 쪽뿐이다. 검색 결과 화면에는 쪽 링크가 없다.
        그래서 1쪽, 범위 밖(2 · 99), 잘못된 값(abc)이 모두 같은 1쪽을 내는지를 본다.
        """
        data = {"query": "cake", "per_page": 10, "pages": ["1", "2", "99", "abc"]}
        observed = {}
        for page in data["pages"]:
            screen = self.screen("/search/?q={}&page={}".format(data["query"], page), cache=False)
            rows = results(screen)
            observed[page] = {"결과": [[h, href] for h, href, lines in rows],
                              "쪽 링크": [[t, h] for t, h in screen.main_links() if "page=" in h]}
            self.assertLessEqual(len(rows), data["per_page"])
        self.expect(observed)

    def test_L54_result_kind_title_description__legacy_bug(self):
        """[원본 버그] 54: 결과마다 종류(블로그/매장 등), 제목 링크, 설명이 보인다.

        원본 버그: 빵 결과의 종류 글은 "Blog post:" · "Location:"과 달리 쌍점 없이 "Bread"다
        (templates/search/search_results.html). 예제 데이터에는 설명(search_description)이 없어 설명 줄이 비어 있다.
        """
        screen = self.screen("/search/?q=bread", cache=False)
        observed = {"글": screen.main_lines(), "결과": results(screen), "탭 제목": screen.title}
        self.expect(observed)

    def test_L55_empty_and_no_results(self):
        """55: 검색어가 없거나 결과가 없으면 "없음" 안내가 나온다."""
        data = {"no_query": "You didn’t search for anything!", "no_results": "No results found",
                "urls": {"/search/": "no_query", "/search/?q=": "no_query", "/search/?q=zzzqqq": "no_results",
                         "/search/?q=bread+yeast": "no_results"}}
        observed = {}
        for url, kind in data["urls"].items():
            screen = self.screen(url, cache=False)
            observed[url] = [screen.status, screen.main_lines()]
            self.assertIn(data[kind], screen.main_lines(), url)
        self.expect(observed)

    def test_L56_query_hits_recorded(self):
        """56: 검색할 때마다 검색어와 조회수가 기록된다 (`Query.add_hit()`). 오늘 날짜는 FROZEN_NOW(2026-12-09)로 고정."""
        data = {"searches": ["bread", "bread", "Bread ", "chocolate", ""], "recorder": "Query.add_hit()"}
        before = hits_table()
        for query in data["searches"]:
            self.client.get("/search/", {"q": query})
        after = hits_table()
        observed = {"검색 전": before, "검색한 말": data["searches"], "검색 뒤": after}
        self.assertNotEqual(before, after)
        self.expect(observed)
