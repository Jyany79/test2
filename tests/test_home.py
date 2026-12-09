"""keep.md 1절 홈 `/` (19~22줄)."""
from tests import support

# 홈 추천 영역: 제목, 연결된 목록 화면, 최대 개수 (keep.md 21줄)
FEATURED = [
    {"title": "Breads", "index": "/breads/", "max": 4},
    {"title": "Locations", "index": "/locations/", "max": 3, "intro_words": 15},
    {"title": "Blog", "index": "/blog/", "max": 6},
]


def child_links(links, index):
    """목록 화면(index) 아래 화면으로 가는 링크를 나온 순서대로, 겹치지 않게 [글, 주소]로."""
    out = []
    for text, href in links:
        if href.startswith(index) and href != index:
            if out and out[-1][1] == href:
                if text and not out[-1][0]:
                    out[-1][0] = text
                continue
            out.append([text, href])
    return out


def featured_ranges(lines):
    """메인 글 줄에서 추천 영역 제목 줄의 위치 — {제목: (시작, 끝)}."""
    starts = [(i, line[2:]) for i, line in enumerate(lines)
              if line.startswith("# ") and line[2:] in [f["title"] for f in FEATURED]]
    out = {}
    for k, (i, title) in enumerate(starts):
        end = starts[k + 1][0] if k + 1 < len(starts) else len(lines)
        out[title] = (i, end)
    return out


class HomeTests(support.BakeryTestCase):
    def test_L19_hero_and_cta(self):
        """19: 큰 배경 이미지 위에 제목, hero 문구, CTA 단추가 있다. CTA를 누르면 `/about/`으로 간다."""
        data = {"cta_goes_to": "/about/"}
        screen = self.screen("/")
        hero_heading, hero_lines = support.sections(screen.main_lines())[0]
        cta = [[text, href] for text, href in screen.main_links() if href == data["cta_goes_to"]]
        backgrounds = [img for img in screen.cached["main_images"] if img.get("background")]
        target = self.screen(cta[0][1])
        observed = {
            "제목": hero_heading,
            "문구와 CTA": hero_lines,
            "CTA 링크": cta,
            "배경 이미지": backgrounds,
            "CTA를 누른 결과": [target.status, target.title],
        }
        self.assertTrue(cta, "CTA 링크가 없다")
        self.expect(observed)

    def test_L20_promo(self):
        """20: 프로모션 영역에 이미지, 제목, 본문이 보인다."""
        screen = self.screen("/")
        promo_heading, promo_lines = support.sections(screen.main_lines())[1]
        not_background = [img for img in screen.cached["main_images"] if not img.get("background")]
        observed = {"제목": promo_heading, "본문": promo_lines, "이미지": not_background[0]}
        self.expect(observed)

    def test_L21_featured_sections(self):
        """21: 추천 영역 1은 자식 페이지 최대 4개(이미지·제목), 2는 최대 3개(이미지·제목·소개 15단어), 3은 최대 6개를 보여 준다 (지금은 빵·매장·블로그가 연결됨)."""
        screen = self.screen("/")
        lines = screen.main_lines()
        ranges = featured_ranges(lines)
        links = screen.main_links()
        images = [img for img in screen.cached["main_images"] if not img.get("background")][1:]
        observed = {}
        position = 0
        for feature in FEATURED:
            self.assertIn(feature["title"], ranges, "추천 영역 제목이 없다")
            start, end = ranges[feature["title"]]
            children = child_links(links, feature["index"])
            self.assertLessEqual(len(children), feature["max"])
            section_lines = lines[start + 1:end]
            entry = {
                "자식 페이지": children,
                "자식 페이지 제목": [line[2:] for line in section_lines if line.startswith("# ")],
                "이미지": images[position:position + len(children)],
            }
            position += len(children)
            if feature.get("intro_words"):
                intros = [line for line in section_lines if not line.startswith("# ")]
                entry["소개"] = intros
                for intro in intros:
                    self.assertLessEqual(len(intro.replace("…", " ").split()), feature["intro_words"] + 1)
            observed[feature["title"]] = entry
        self.expect(observed)

    def test_L22_body(self):
        """22: 본문(StreamField)이 보인다.

        원본 화면에서 본문은 추천 영역 1(Breads) 아래에 놓인다. 추천 영역 1의 항목은 제목만 있으므로,
        그 범위의 제목이 아닌 줄이 본문이다.
        """
        screen = self.screen("/")
        lines = screen.main_lines()
        start, end = featured_ranges(lines)["Breads"]
        body = [line for line in lines[start + 1:end] if not line.startswith("# ")]
        external = [[text, href] for text, href in screen.main_links() if href.startswith("http")]
        observed = {"본문": body, "본문 링크": external}
        self.assertTrue(body)
        self.expect(observed)
