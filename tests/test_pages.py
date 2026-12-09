"""keep.md 1절 그 밖의 화면 (25~28줄)."""
import importlib
import re

from django.conf import settings
from django.contrib.staticfiles import finders
from django.test import override_settings
from django.urls import clear_url_caches

from tests import support


class OtherPageTests(support.BakeryTestCase):
    def test_L25_gallery(self):
        """25: 갤러리 `/gallery/`: 배경 이미지, 소개, 지정한 컬렉션의 이미지를 썸네일과 제목으로 보여 준다."""
        screen = self.screen("/gallery/")
        observed = {
            "응답": screen.status,
            "글": screen.main_lines(),
            "이미지": screen.cached["main_images"],
        }
        self.expect(observed)

    def test_L26_about__legacy_bug(self):
        """[원본 버그] 26: About `/about/`: 배경 이미지, 소개, 본문이 보인다.

        원본은 소개(introduction)를 화면에 내지 않고, 배경 대신 폭 500px 그림을 낸다
        (templates/base/standard_page.html). 기대값은 원본 그대로다.
        """
        screen = self.screen("/about/")
        observed = {
            "응답": screen.status,
            "글": screen.main_lines(),
            "링크": screen.main_links(),
            "이미지": screen.cached["main_images"],
        }
        self.expect(observed)

    def test_L27_sitemap(self):
        """27: `/sitemap.xml`이 200으로 응답한다."""
        data = {"status": 200}
        response = self.client.get("/sitemap.xml")
        if hasattr(response, "render"):
            response.render()
        body = response.content.decode("utf-8")
        observed = {
            "응답": response.status_code,
            "주소": re.findall(r"<loc>\s*([^<]+?)\s*</loc>", body),
            "수정일": re.findall(r"<lastmod>\s*([^<]+?)\s*</lastmod>", body),
        }
        self.assertEqual(observed["응답"], data["status"])
        self.expect(observed)

    def test_L28_favicon_in_dev_mode(self):
        """28: 개발 모드에서 `/favicon.ico`가 빵 아이콘으로 넘어간다.

        개발 모드(DEBUG=True)일 때만 생기는 주소라, 이 테스트 안에서만 DEBUG를 켜고 주소 설정을 다시 읽는다.
        """
        data = {"debug": True, "icon": "bread-favicon.ico"}
        urls = importlib.import_module(settings.ROOT_URLCONF)
        try:
            with override_settings(DEBUG=data["debug"]):
                importlib.reload(urls)
                clear_url_caches()
                response = self.client.get("/favicon.ico")
        finally:
            importlib.reload(urls)
            clear_url_caches()
        location = response.get("Location", "")
        icon_path = location[len(settings.STATIC_URL):] if location.startswith(settings.STATIC_URL) else location
        observed = {
            "응답": [response.status_code, location],
            "아이콘 파일이 있다": bool(finders.find(icon_path)),
        }
        self.assertTrue(location.endswith(data["icon"]), location)
        self.expect(observed)
