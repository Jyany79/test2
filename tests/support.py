"""기능 테스트 공통 도구.

- 예제 데이터: 원본 서버를 만든 `load_initial_data`와 같은 일을 테스트 DB에 한다
  (기본 Site·Page 지우기 → bakerydemo.json 넣기 → update_index).
  그림은 임시 폴더에 복사해 쓰므로 실제 bakerydemo/media는 건드리지 않는다.
- 시각: 모든 테스트에서 FROZEN_NOW로 고정한다. 매장 영업 상태처럼 시각에 따라 바뀌는 화면은
  테스트가 frozen_time()으로 시각을 따로 정한다.
- 화면 읽기: HTML의 태그·class는 보지 않고, 유저가 보는 글(줄 단위, 제목은 "# "), 링크(글과 주소),
  그림(이미지 제목과 크기)만 꺼낸다.
- 기대값: tests/expected/<모듈>/<테스트>.json. 2022년 원본(태그 legacy-start, .venv)이 낸 출력이다.
  테스트는 기대값을 읽기만 한다. 파일이 없으면 실패한다.
"""
import atexit
import datetime as _dt
import json
import re
import shutil
import sys
import tempfile
from contextlib import contextmanager
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED_DIR = Path(__file__).resolve().parent / "expected"
FIXTURES_DIR = Path(settings.PROJECT_DIR) / "base" / "fixtures"

# 고정 시각: 2026-12-09(수) 12:00 UTC
FROZEN_NOW = _dt.datetime(2026, 12, 9, 12, 0, 0, tzinfo=_dt.timezone.utc)

# ---------------------------------------------------------------------------
# 그림: 실제 media 대신 임시 폴더 (load_initial_data가 media를 복사하는 것과 같다)
# ---------------------------------------------------------------------------
MEDIA_ROOT = tempfile.mkdtemp(prefix="bakerydemo-test-media-")
shutil.copytree(FIXTURES_DIR / "media", MEDIA_ROOT, dirs_exist_ok=True)
atexit.register(shutil.rmtree, MEDIA_ROOT, True)


def load_example_data():
    """원본 서버의 예제 데이터를 넣는다 — load_initial_data.py:34-42와 같은 순서."""
    Site = apps.get_model("wagtailcore", "Site")
    Page = apps.get_model("wagtailcore", "Page")
    if Site.objects.filter(hostname="localhost").exists():
        Site.objects.get(hostname="localhost").delete()
    if Page.objects.filter(title="Welcome to your new Wagtail site!").exists():
        Page.objects.get(title="Welcome to your new Wagtail site!").delete()
    call_command("loaddata", str(FIXTURES_DIR / "bakerydemo.json"), verbosity=0)
    call_command("update_index", verbosity=0, stdout=StringIO(), stderr=StringIO())


# ---------------------------------------------------------------------------
# 시각 고정
# ---------------------------------------------------------------------------
def _frozen_datetime_class(aware_now):
    naive_now = aware_now.astimezone(_dt.timezone.utc).replace(tzinfo=None)

    class FrozenDateTime(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            if tz is None:
                return _dt.datetime.combine(naive_now.date(), naive_now.time())
            return aware_now.astimezone(tz)

        @classmethod
        def utcnow(cls):
            return _dt.datetime.combine(naive_now.date(), naive_now.time())

        @classmethod
        def today(cls):
            return cls.now()

    FrozenDateTime.frozen = True
    return FrozenDateTime


def _is_datetime_class(value):
    """고정 전의 datetime이거나, 이미 고정해 둔 datetime(겹쳐 고정할 때)."""
    return value is _dt.datetime or getattr(value, "frozen", False) is True


@contextmanager
def frozen_time(when):
    """시각을 when(UTC)으로 고정한다.

    django.utils.timezone.now와, 앱 모듈이 `from datetime import datetime`으로 가져온
    datetime.now()를 함께 고정한다(원본의 매장 영업 상태는 datetime.now()를 쓴다:
    bakerydemo/locations/models.py:187).
    """
    if when.tzinfo is None:
        when = when.replace(tzinfo=_dt.timezone.utc)
    frozen_cls = _frozen_datetime_class(when)
    patches = [mock.patch("django.utils.timezone.now", lambda: when)]
    for name, module in list(sys.modules.items()):
        if name.startswith("bakerydemo") and module is not None:
            if _is_datetime_class(getattr(module, "datetime", None)):
                patches.append(mock.patch.object(module, "datetime", frozen_cls))
    for p in patches:
        p.start()
    try:
        yield
    finally:
        for p in reversed(patches):
            p.stop()


# ---------------------------------------------------------------------------
# 화면 읽기
# ---------------------------------------------------------------------------
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param",
        "source", "track", "wbr"}
BLOCK = {"address", "article", "aside", "blockquote", "br", "button", "caption", "dd", "div", "dl",
         "dt", "fieldset", "figcaption", "figure", "footer", "form", "h1", "h2", "h3", "h4", "h5",
         "h6", "header", "hr", "iframe", "label", "legend", "li", "main", "nav", "ol", "option", "p",
         "pre", "section", "select", "table", "tbody", "td", "textarea", "tfoot", "th", "thead",
         "tr", "ul"}
SKIP = {"script", "style", "noscript", "template", "svg"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children = []

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def find_all(self, pred):
        return [n for n in self.walk() if pred(n)]

    def find(self, pred):
        for n in self.walk():
            if pred(n):
                return n
        return None

    def ancestors(self):
        node = self.parent
        while node is not None:
            yield node
            node = node.parent


class _TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {})
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, [(k, v if v is not None else "") for k, v in attrs], self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, [(k, v if v is not None else "") for k, v in attrs], self.stack[-1])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def parse_html(html):
    builder = _TreeBuilder()
    builder.feed(html)
    builder.close()
    return builder.root


def norm(text):
    return re.sub(r"\s+", " ", text or "").strip()


def text_of(node):
    parts = []

    def rec(n):
        for child in n.children:
            if isinstance(child, str):
                parts.append(child)
            elif child.tag not in SKIP:
                rec(child)

    if node is not None:
        rec(node)
    return norm(" ".join(parts))


def text_lines(node):
    """유저가 보는 글을 줄 단위로 꺼낸다. 블록이 바뀌면 줄이 바뀐다. 제목 줄은 "# "로 시작한다."""
    lines = []
    buf = []
    heading = [False]

    def flush():
        line = norm("".join(buf))
        if line:
            lines.append(("# " + line) if heading[0] else line)
        buf.clear()

    def rec(n):
        for child in n.children:
            if isinstance(child, str):
                buf.append(child)
                continue
            if child.tag in SKIP:
                continue
            if child.tag in BLOCK:
                flush()
                was = heading[0]
                if child.tag in HEADINGS:
                    heading[0] = True
                rec(child)
                flush()
                heading[0] = was
            else:
                rec(child)

    if node is not None:
        rec(node)
        flush()
    return lines


def links(node):
    """링크를 [글, 주소] 목록으로 꺼낸다(나온 순서)."""
    if node is None:
        return []
    return [[text_of(a), a.attrs.get("href", "")] for a in node.find_all(
        lambda n: n.tag == "a" and "href" in n.attrs)]


def has_class(node, token):
    return token in (node.attrs.get("class") or "").split()


def by_label(root, tag, label_part):
    """aria-label(접근성 이름)로 영역을 찾는다."""
    return root.find(lambda n: n.tag == tag and label_part.lower() in n.attrs.get("aria-label", "").lower())


def region_main(root):
    return root.find(lambda n: n.tag == "main" or n.attrs.get("role") == "main")


def region_menu(root):
    return by_label(root, "nav", "primary")


def region_breadcrumb(root):
    return by_label(root, "nav", "breadcrumb")


def region_footer(root):
    """사이트 푸터: 본문(main) 밖의 footer — 본문 인용문의 footer(출처)는 뺀다."""
    candidates = [n for n in root.find_all(lambda n: n.tag == "footer" or n.attrs.get("role") == "contentinfo")
                  if not any(a.tag == "main" or a.attrs.get("role") == "main" for a in n.ancestors())]
    return candidates[0] if candidates else None


def sections(lines):
    """제목 줄("# ")마다 나눈다: [[제목, [줄…]], …] — 첫 제목 앞 줄은 제목 ""에 둔다."""
    out = [["", []]]
    for line in lines:
        if line.startswith("# "):
            out.append([line[2:], []])
        else:
            out[-1][1].append(line)
    return [s for s in out if s[0] or s[1]]


# ---------------------------------------------------------------------------
# 그림: 화면의 그림을 「이미지 제목과 크기」로 바꾼다 (파일 이름의 해시는 보지 않는다)
# ---------------------------------------------------------------------------
_BG_URL = re.compile(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)")


def _image_from_src(src):
    from wagtail.images import get_image_model

    Image = get_image_model()
    Rendition = Image.get_rendition_model()
    path = urlsplit(src).path
    media_url = settings.MEDIA_URL
    if path.startswith(media_url):
        name = path[len(media_url):]
        rendition = Rendition.objects.filter(file=name).select_related("image").first()
        if rendition is not None:
            return {"image": rendition.image.title, "width": rendition.width, "height": rendition.height}
        image = Image.objects.filter(file=name).first()
        if image is not None:
            return {"image": image.title, "width": image.width, "height": image.height, "original": True}
    return {"src": src}


def images(node):
    """<img>와 배경 그림(style의 url())을 나온 순서대로 꺼낸다."""
    out = []
    if node is None:
        return out
    for n in node.walk():
        if n.tag == "img" and n.attrs.get("src"):
            item = _image_from_src(n.attrs["src"])
            alt = n.attrs.get("alt")
            if alt:
                item["alt"] = alt
            out.append(item)
        style = n.attrs.get("style", "")
        for url in _BG_URL.findall(style):
            item = _image_from_src(url)
            item["background"] = True
            out.append(item)
    return out


# ---------------------------------------------------------------------------
# 화면 한 장을 읽은 결과
# ---------------------------------------------------------------------------
class Screen:
    def __init__(self, response):
        self.status = response.status_code
        self.location = response.get("Location")
        content = response.content.decode("utf-8") if response.content else ""
        self.html = content
        self.root = parse_html(content)
        title = self.root.find(lambda n: n.tag == "title")
        self.title = text_of(title)
        desc = self.root.find(lambda n: n.tag == "meta" and n.attrs.get("name") == "description")
        self.description = desc.attrs.get("content", "") if desc is not None else None
        self.main = region_main(self.root)
        self.menu = region_menu(self.root)
        self.breadcrumb = region_breadcrumb(self.root)
        self.footer = region_footer(self.root)

    # 영역별 보이는 것
    def main_lines(self):
        return text_lines(self.main)

    def main_links(self):
        return links(self.main)

    def main_images(self):
        return images(self.main)

    def breadcrumb_items(self):
        if self.breadcrumb is None:
            return []
        return [[text_of(li), next((a.attrs.get("href") for a in li.walk() if a.tag == "a"), None)]
                for li in self.breadcrumb.find_all(lambda n: n.tag == "li")]

    def menu_items(self):
        """위 메뉴의 링크를 [깊이, 글, 주소]로 — 깊이는 메뉴 안 목록의 겹 수(1 = 맨 위 항목)."""
        if self.menu is None:
            return []
        out = []
        for a in self.menu.find_all(lambda n: n.tag == "a" and "href" in n.attrs):
            depth = 0
            for anc in a.ancestors():
                if anc is self.menu:
                    break
                if anc.tag in ("ul", "ol"):
                    depth += 1
            label = text_of(a)
            if label:
                out.append([depth, label, a.attrs["href"]])
        return out

    def menu_active(self):
        """강조된 메뉴 항목의 글 — 항목이나 그 위 요소에 active 표시(class 또는 aria-current)가 있는 것."""
        if self.menu is None:
            return []
        out = []
        for a in self.menu.find_all(lambda n: n.tag == "a" and "href" in n.attrs):
            label = text_of(a)
            if not label:
                continue
            chain = [a]
            for anc in a.ancestors():
                if anc is self.menu:
                    break
                chain.append(anc)
            if any(has_class(n, "active") or n.attrs.get("aria-current") for n in chain):
                out.append(label)
        return out

    def alerts(self):
        """안내 · 오류 문구: role이 alert/alertdialog/status인 영역의 글."""
        nodes = self.root.find_all(lambda n: n.attrs.get("role") in ("alert", "status"))
        return [text_of(n) for n in nodes]


# 같은 주소의 GET 화면은 한 번만 읽는다 (데이터를 바꾸지 않는 화면만)
_SCREEN_CACHE = {}


class BakeryTestCase(TestCase):
    """예제 데이터를 넣고 시각을 고정한 테스트. expect()로 원본 출력과 비교한다."""

    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls._media_override = override_settings(MEDIA_ROOT=MEDIA_ROOT)
        cls._media_override.enable()
        try:
            super().setUpClass()
        except Exception:
            cls._media_override.disable()
            raise

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._media_override.disable()

    @classmethod
    def setUpTestData(cls):
        with frozen_time(FROZEN_NOW):
            load_example_data()

    def setUp(self):
        super().setUp()
        cm = frozen_time(FROZEN_NOW)
        cm.__enter__()
        self.addCleanup(cm.__exit__, None, None, None)

    # 화면
    def screen(self, url, cache=True):
        if cache and url in _SCREEN_CACHE:
            return _SCREEN_CACHE[url]
        screen = Screen(self.client.get(url))
        # 그림 크기는 화면을 읽은 그 테스트 안에서 꺼내 둔다(썸네일 기록은 테스트가 끝나면 지워진다)
        screen.cached = {
            "main_images": screen.main_images(),
            "all_images": images(screen.root),
        }
        if cache:
            _SCREEN_CACHE[url] = screen
        return screen

    def get_json(self, url):
        response = self.client.get(url)
        try:
            body = json.loads(response.content.decode("utf-8"))
        except ValueError:
            body = response.content.decode("utf-8")
        return {"status": response.status_code, "body": body}

    # 기대값
    def expected_path(self):
        module = type(self).__module__.rsplit(".", 1)[-1]
        return EXPECTED_DIR / module / f"{self._testMethodName}.json"

    def expect(self, observed):
        """observed가 2022년 원본의 출력(tests/expected/…)과 같은지 본다."""
        observed = json.loads(json.dumps(observed, ensure_ascii=False, default=str))
        path = self.expected_path()
        if not path.exists():
            self.fail(f"기대값 파일이 없다: {path.relative_to(EXPECTED_DIR.parent.parent)}")
        expected = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(observed, expected, f"원본 출력과 다르다: {path.name}")


def page_urls():
    """예제 데이터의 화면 주소 30개(트리 순서) — 루트 페이지는 화면이 없어 뺀다."""
    Page = apps.get_model("wagtailcore", "Page")
    out = []
    for page in Page.objects.filter(depth__gt=1).order_by("path"):
        url_path = page.url_path
        out.append("/" + url_path.split("/", 2)[2] if url_path.count("/") > 2 else "/")
    return out
