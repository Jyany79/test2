"""keep.md 2절 블로그 (31~37줄) — 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다."""
from django.apps import apps

from tests import support

TAGS = ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"]


def post_cards(screen):
    """블로그 목록의 글 카드: 글 화면으로 가는 링크마다 [제목, 그 아래 줄들, 주소]."""
    sections = support.sections(screen.main_lines())
    titles = {s[0]: s[1] for s in sections}
    cards = []
    for text, href in screen.main_links():
        if href.startswith("/blog/") and "/tags/" not in href and href != "/blog/":
            matches = [t for t in titles if t and text.startswith(t)]
            title = max(matches, key=len) if matches else text
            cards.append([title, titles.get(title, []), href])
    return cards


class BlogTests(support.BakeryTestCase):
    def test_L31_list_order(self):
        """31: 목록 `/blog/`: 글 6개가 발행일 최신순(`-date_published`)으로 나온다."""
        data = {"count": 6, "order_by": "-date_published"}
        BlogPage = apps.get_model("blog", "BlogPage")
        by_date = list(BlogPage.objects.live().order_by(data["order_by"]).values_list("title", flat=True))
        cards = post_cards(self.screen("/blog/"))
        observed = [[title, lines[-1] if lines else None] for title, lines, href in cards]
        self.assertEqual(len(observed), data["count"])
        self.assertEqual([title for title, date in observed], by_date)
        self.expect(observed)

    def test_L32_list_card_contents(self):
        """32: 글마다 이미지, 제목, 소개(15단어), 발행일, 저자가 보인다."""
        data = {"intro_words": 15}
        screen = self.screen("/blog/")
        cards = post_cards(screen)
        images = screen.cached["main_images"]
        observed = []
        for i, (title, lines, href) in enumerate(cards):
            observed.append({"제목": title, "주소": href, "소개와 발행일·저자": lines,
                             "이미지": images[i] if i < len(images) else None})
            intro = lines[0] if lines else ""
            self.assertLessEqual(len(intro.replace("…", " ").split()), data["intro_words"] + 1, intro)
        self.expect(observed)

    def test_L33_tag_list(self):
        """33: 목록 위쪽에 하위 글들의 태그가 알파벳순으로 모두 나온다 (baking, dessert, fermentation, fire, grain, sandwich, soda, yeast)."""
        data = {"tags": TAGS}
        screen = self.screen("/blog/")
        tag_links = [[text, href] for text, href in screen.main_links() if "/tags/" in href]
        self.assertEqual([text for text, href in tag_links], data["tags"])
        self.assertEqual(data["tags"], sorted(data["tags"]))
        self.expect(tag_links)

    def test_L34_tag_filter__legacy_bug(self):
        """[원본 버그] 34~36: 태그 필터 `/blog/tags/<slug>/`: 그 태그가 붙은 글만 남고, 어떤 태그로 걸렀는지 보여 준다.

        - 35: 태그 링크는 끝에 `/`가 없고(`/blog/tags/baking`), 301로 `/blog/tags/baking/`에 넘어간다
        - 36: 없는 태그로 가면 302로 `/blog/`에 돌아가고 안내 메시지가 뜬다
        원본 버그: 태그 화면의 글은 발행일 순이 아니라 페이지 트리 순서다. 화면 제목(h1)·소개·태그 목록·경로 표시·
        메뉴 강조가 없고, 탭 제목에 페이지 이름이 없다 (blog/models.py:194-198 — page 없이 그린다).
        """
        data = {"tags": TAGS, "example": ["/blog/tags/baking", 301, "/blog/tags/baking/"],
                "unknown": ["/blog/tags/no-such-tag/", 302, "/blog/"],
                "message": "There are no blog posts tagged with"}
        BlogPage = apps.get_model("blog", "BlogPage")
        tag_links = dict((text, href) for text, href in self.screen("/blog/").main_links() if "/tags/" in href)
        observed = {}
        for tag in data["tags"]:
            href = tag_links[tag]
            first = self.client.get(href)
            screen = self.screen(first["Location"])
            tagged = set(BlogPage.objects.live().filter(tags__slug=tag).values_list("title", flat=True))
            cards = post_cards(screen)
            observed[tag] = {
                "링크": href,
                "응답": [first.status_code, first["Location"]],
                "도착한 화면": [screen.status, screen.title],
                "글": screen.main_lines(),
                "글 링크": [[title, link] for title, lines, link in cards],
                "경로 표시": screen.breadcrumb_items(),
                "메뉴 강조": screen.menu_active(),
            }
            self.assertEqual({title for title, lines, link in cards}, tagged, tag)
        example = observed["baking"]
        self.assertEqual([example["링크"], *example["응답"]], data["example"])
        # 없는 태그, 태그 없이
        for key, url in [("없는 태그", data["unknown"][0]), ("태그 없이", "/blog/tags/")]:
            first = self.client.get(url)
            after = support.Screen(self.client.get(first["Location"]))
            observed[key] = {"응답": [first.status_code, first["Location"]], "안내": after.alerts()}
        self.assertEqual([data["unknown"][0], *observed["없는 태그"]["응답"]], data["unknown"])
        self.assertTrue(observed["없는 태그"]["안내"][0].startswith(data["message"]))
        self.expect(observed)

    def test_L37_post_detail(self):
        """37: 글 `/blog/<slug>/`: 배경 이미지와 제목, 소개, 저자(50px 아바타와 이름), 발행일, 본문(제목·문단·이미지·인용·임베드 블록), 태그 링크가 보인다."""
        data = {"avatar_px": 50}
        observed = {}
        for title, lines, href in post_cards(self.screen("/blog/")):
            screen = self.screen(href)
            observed[href] = {
                "응답": screen.status,
                "글": screen.main_lines(),
                "링크": screen.main_links(),
                "이미지": screen.cached["main_images"],
            }
            avatars = [img for img in screen.cached["main_images"]
                       if img.get("width") == data["avatar_px"] and img.get("height") == data["avatar_px"]]
            self.assertTrue(avatars, href)
        self.expect(observed)
