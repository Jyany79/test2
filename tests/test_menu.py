"""keep.md 1절 메뉴 (7~16줄) — 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다."""
import re
from urllib.parse import parse_qs, urlsplit

from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders

from tests import support

# 메뉴를 확인할 그 밖의 화면 (페이지가 아닌 화면)
OTHER_URLS = ["/search/?q=bread", "/blog/tags/baking/", "/nope/"]


class MenuTests(support.BakeryTestCase):
    def all_urls(self):
        return support.page_urls() + OTHER_URLS

    def test_L07_logo_goes_home(self):
        """7: 위쪽 로고("The Wagtail Bakery")를 누르면 홈 `/`로 간다."""
        data = {"logo": "The Wagtail Bakery", "home": "/"}
        observed = {}
        for url in self.all_urls():
            screen = self.screen(url)
            hrefs = [href for text, href in support.links(screen.root) if text == data["logo"]]
            observed[url] = hrefs
            self.assertEqual(hrefs, [data["home"]], url)
        home = self.screen(data["home"])
        observed["홈 화면"] = [home.status, home.title]
        self.expect(observed)

    def test_L08_top_menu_items(self):
        """8: 위 메뉴에 Breads · Locations · Blog · Gallery · Contact Us · About 6개가 있고, 하위 메뉴가 있으면 펼쳐진다."""
        data = {"menu": ["Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"]}
        observed = {"화면별 메뉴": {}, "메뉴 링크를 누른 결과": {}}
        for url in self.all_urls():
            items = self.screen(url).menu_items()
            observed["화면별 메뉴"][url] = items
            self.assertEqual([label for depth, label, href in items if depth == 1], data["menu"], url)
        # 하위 메뉴(깊이 2 이상)도 함께 기록된다. 예제 데이터에는 메뉴에 보이는 하위 페이지가 없다.
        for depth, label, href in self.screen("/").menu_items():
            target = self.screen(href)
            observed["메뉴 링크를 누른 결과"][label] = [href, target.status, target.title]
        self.expect(observed)

    def test_L09_current_menu_item_highlighted(self):
        """9: 지금 보고 있는 페이지의 메뉴 항목이 강조된다."""
        observed = {url: self.screen(url).menu_active() for url in self.all_urls()}
        self.assertEqual(observed["/breads/bagel/"], ["Breads"])
        self.expect(observed)

    def test_L10_mobile_menu_button(self):
        """10: 좁은 화면에서 ☰ 단추(Mobile menu)로 메뉴를 열고 닫는다 (jQuery 1.12 + Bootstrap 3 `data-toggle="collapse"`)."""
        data = {"button": "Mobile menu", "jquery": "1.12", "bootstrap": "3", "data-toggle": "collapse"}
        observed = {}
        for url in ["/", "/breads/", "/blog/wild-yeast/", "/contact-us/"]:
            screen = self.screen(url)
            button = screen.root.find(
                lambda n: n.tag == "button"
                and data["button"].lower() in (n.attrs.get("aria-label", "") + " " + support.text_of(n)).lower())
            self.assertIsNotNone(button, url)
            target_id = (button.attrs.get("data-target") or button.attrs.get("aria-controls") or "").lstrip("#")
            target = screen.root.find(lambda n: n.attrs.get("id") == target_id)
            scripts = []
            for node in screen.root.find_all(lambda n: n.tag == "script" and n.attrs.get("src")):
                src = node.attrs["src"]
                path = urlsplit(src).path
                version = None
                if path.startswith(settings.STATIC_URL):
                    found = finders.find(path[len(settings.STATIC_URL):])
                    if found:
                        with open(found, encoding="utf-8", errors="replace") as f:
                            head = f.read(400)
                        m = re.search(r"v(\d+\.\d+\.\d+)", head)
                        version = m.group(1) if m else None
                scripts.append([path.rsplit("/", 1)[-1], version])
            observed[url] = {
                "단추 이름": [button.attrs.get("aria-label"), support.text_of(button)],
                "열고 닫는 방식": button.attrs.get("data-toggle"),
                "단추가 여는 영역의 메뉴": [text for text, href in support.links(target)] if target else None,
                "스크립트": scripts,
            }
            self.assertEqual(button.attrs.get("data-toggle"), data["data-toggle"])
            versions = dict(scripts)
            self.assertTrue(versions.get("jquery-1.12.4.min.js", "").startswith(data["jquery"]), scripts)
            self.assertTrue(versions.get("bootstrap.min.js", "").startswith(data["bootstrap"] + "."), scripts)
        self.expect(observed)

    def test_L11_header_search_box(self):
        """11: 위쪽 검색창에서 검색하면 `/search/?q=…`로 간다."""
        data = {"query": "bread", "goes_to": "/search/"}
        screen = self.screen("/")
        form = screen.root.find(lambda n: n.tag == "form" and n.attrs.get("role") == "search")
        field = form.find(lambda n: n.tag == "input" and n.attrs.get("name"))
        action = form.attrs.get("action")
        first = self.client.get(action, {field.attrs["name"]: data["query"]})
        observed = {
            "검색창": [action, form.attrs.get("method"), field.attrs["name"], field.attrs.get("placeholder")],
            "보낸 뒤 응답": [first.status_code, first.get("Location")],
        }
        final = self.client.get(action, {field.attrs["name"]: data["query"]}, follow=True)
        last_url = final.redirect_chain[-1][0] if final.redirect_chain else action
        parts = urlsplit(last_url)
        observed["도착한 화면"] = [parts.path, parse_qs(parts.query), final.status_code,
                             support.Screen(final).main_lines()[:2]]
        self.assertEqual(parts.path, data["goes_to"])
        self.assertEqual(parse_qs(parts.query).get("q"), [data["query"]])
        self.expect(observed)

    def test_L12_breadcrumbs(self):
        """12: 홈이 아닌 화면에는 경로 표시(Home › …)가 있다."""
        observed = {url: self.screen(url).breadcrumb_items() for url in self.all_urls()}
        self.assertEqual(observed["/"], [])
        self.assertEqual(observed["/breads/bagel/"][0], ["Home", "/"])
        self.expect(observed)

    def test_L13_footer_text(self):
        """13: 아래쪽 푸터에 FooterText 스니펫 내용이 보인다."""
        FooterText = apps.get_model("base", "FooterText")
        snippet_lines = support.text_lines(support.parse_html(str(FooterText.objects.first().body)))
        observed = {}
        for url in self.all_urls():
            screen = self.screen(url)
            lines = support.text_lines(screen.footer)
            observed[url] = {"글": lines, "링크": support.links(screen.footer)}
            for line in snippet_lines:
                self.assertIn(line, lines, url)
        self.expect(observed)

    def test_L14_tab_title_and_description(self):
        """14: 브라우저 탭 제목은 SEO 제목이 있으면 그것을, 없으면 페이지 제목을 쓴다. 메타 description도 들어간다."""
        data = {"SEO 제목이 있는 화면": {"/": "Home", "/blog/": "Wagtail Bakeries Blog"}}
        observed = {}
        for url in self.all_urls():
            screen = self.screen(url)
            observed[url] = [screen.title, screen.description]
        for url, seo in data["SEO 제목이 있는 화면"].items():
            self.assertTrue(observed[url][0].endswith(seo), observed[url])
        self.expect(observed)

    def test_L15_notice_message(self):
        """15: 안내 메시지가 보인다 (예: 없는 태그로 들어가면 "There are no blog posts tagged with …")."""
        data = {"url": "/blog/tags/no-such-tag/", "message": "There are no blog posts tagged with"}
        first = self.client.get(data["url"])
        after = support.Screen(self.client.get(first["Location"]))
        observed = {"응답": [first.status_code, first["Location"]], "안내": after.alerts()}
        self.assertTrue(any(a.startswith(data["message"]) for a in observed["안내"]), observed)
        again = support.Screen(self.client.get(first["Location"]))
        observed["다시 열면"] = again.alerts()
        self.expect(observed)

    def test_L16_not_found_page(self):
        """16: 없는 주소로 가면 404 화면이 뜬다."""
        observed = {}
        for url in ["/nope/", "/breads/no-such-bread/", "/blog/no-such-post/"]:
            screen = self.screen(url)
            observed[url] = [screen.status, screen.title, screen.main_lines()]
            self.assertEqual(screen.status, 404)
        self.expect(observed)
