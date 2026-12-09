"""keep.md 3절 빵 (40~43줄) — 빵마다 원산지와 종류가 보인다."""
from django.apps import apps

from tests import support


def bread_cards(screen):
    """빵 목록의 카드: [이름, 그 아래 줄들(Origin · Type), 주소]."""
    sections = {s[0]: s[1] for s in support.sections(screen.main_lines())}
    cards = []
    for text, href in screen.main_links():
        if href.startswith("/breads/") and href != "/breads/":
            matches = [t for t in sections if t and text.startswith(t)]
            title = max(matches, key=len) if matches else text
            cards.append([title, sections.get(title, []), href])
    return cards


def pagination_lines(screen):
    """목록 아래 쪽 넘김 글(previous · 쪽 번호 · next)."""
    lines = screen.main_lines()
    if "previous" in lines:
        return lines[lines.index("previous"):]
    return []


class BreadTests(support.BakeryTestCase):
    def test_L40_list_order_and_paging(self):
        """40~41: 목록 `/breads/`: 빵 11개가 처음 발행된 시각 최신순(`-first_published_at`)으로, 한 쪽에 12개씩 나온다.

        - 41: 쪽 넘김은 `?page=`. 잘못된 값이면 1쪽, 범위를 넘으면 마지막 쪽
        예제 데이터는 11개라 한 쪽뿐이다. 잘못된 값과 범위 밖 값도 1쪽(= 마지막 쪽)이 나온다.
        """
        data = {"count": 11, "order_by": "-first_published_at", "per_page": 12,
                "pages": ["/breads/", "/breads/?page=1", "/breads/?page=abc", "/breads/?page=99"]}
        BreadPage = apps.get_model("breads", "BreadPage")
        by_date = list(BreadPage.objects.live().order_by(data["order_by"]).values_list("title", flat=True))
        observed = {}
        for url in data["pages"]:
            screen = self.screen(url)
            names = [title for title, lines, href in bread_cards(screen)]
            observed[url] = {"응답": screen.status, "빵": names, "쪽 넘김": pagination_lines(screen),
                             "쪽 링크": [[t, h] for t, h in screen.main_links() if "page=" in h]}
            self.assertEqual(names, by_date[:data["per_page"]], url)
        self.assertEqual(len(by_date), data["count"])
        self.expect(observed)

    def test_L42_list_origin_and_type(self):
        """42: 목록의 빵마다 이미지, 이름, 원산지, 종류가 보인다."""
        screen = self.screen("/breads/")
        images = screen.cached["main_images"]
        observed = []
        for i, (title, lines, href) in enumerate(bread_cards(screen)):
            observed.append({"이름": title, "원산지와 종류": lines, "주소": href,
                             "이미지": images[i] if i < len(images) else None})
            self.assertTrue(any(line.startswith("Origin") for line in lines), title)
            self.assertTrue(any(line.startswith("Type") for line in lines), title)
        self.expect(observed)

    def test_L43_detail(self):
        """43: 상세 `/breads/<slug>/`: 이름, 이미지, 소개, 본문, 원산지(Origin), 종류(Bread type), 재료 목록이 보인다.

        원본 화면의 종류 제목은 "Bread type"이 아니라 "Type"이다. 예제 데이터의 빵에는 재료가 없어 재료 목록이 나오지 않는다.
        """
        data = {"labels": ["Origin", "Bread type"], "shown_labels": ["Origin", "Type"]}
        observed = {}
        for title, lines, href in bread_cards(self.screen("/breads/")):
            screen = self.screen(href)
            main = screen.main_lines()
            observed[href] = {"응답": screen.status, "글": main, "이미지": screen.cached["main_images"]}
            for label in data["shown_labels"]:
                self.assertIn("# " + label, main, href)
        self.expect(observed)
