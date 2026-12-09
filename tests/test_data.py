"""keep.md 8절 데이터 (77~78줄) — DB의 페이지와 이미지가 그대로다.

테스트 DB는 예제 데이터(bakerydemo.json)를 마이그레이션한 스키마에 넣은 것이다.
실제 DB(bakerydemodb)를 마이그레이션한 결과는 harness/CONTRACT.md E4 · E10으로 따로 확인한다.
"""
import json
import os

from django.apps import apps
from PIL import Image as PILImage

from tests import support


def rows(label, model, fields, order="pk"):
    Model = apps.get_model(label, model)
    return [[str(getattr(obj, f)) if getattr(obj, f) is not None else None for f in fields]
            for obj in Model.objects.order_by(order)]


class DataTests(support.BakeryTestCase):
    def test_L77_records_kept(self):
        """77: 페이지 30개, 이미지 37개, 스니펫(People, FooterText, Country, BreadType, BreadIngredient), 블로그 태그, 매장 영업시간, 문의 제출 기록이 마이그레이션 뒤에도 그대로다."""
        data = {"pages": 30, "images": 37,
                "snippets": ["People", "FooterText", "Country", "BreadType", "BreadIngredient"]}
        Page = apps.get_model("wagtailcore", "Page")
        from wagtail.images import get_image_model

        Image = get_image_model()
        pages = [[p.id, p.title, p.slug, p.url_path, p.live, p.show_in_menus, p.specific_class.__name__]
                 for p in Page.objects.filter(depth__gt=1).order_by("path")]
        images = [[i.id, i.title, i.file.name, i.width, i.height, i.collection.name]
                  for i in Image.objects.order_by("pk")]
        FormSubmission = apps.get_model("wagtailforms", "FormSubmission")
        submissions = []
        for sub in FormSubmission.objects.order_by("pk"):
            form_data = sub.form_data if not isinstance(sub.form_data, str) else json.loads(sub.form_data)
            submissions.append([sub.page_id, form_data, sub.submit_time.isoformat()])
        BlogPageTag = apps.get_model("blog", "BlogPageTag")
        observed = {
            "페이지": pages,
            "이미지": images,
            "People": rows("base", "People", ["first_name", "last_name", "job_title"]),
            "FooterText": rows("base", "FooterText", ["body"]),
            "Country": rows("breads", "Country", ["title"]),
            "BreadType": rows("breads", "BreadType", ["title"]),
            "BreadIngredient": rows("breads", "BreadIngredient", ["name"]),
            "태그": rows("taggit", "Tag", ["name", "slug"]),
            "블로그 글의 태그": sorted([t.content_object.slug, t.tag.slug] for t in BlogPageTag.objects.all()),
            "매장 영업시간": [[h.location.slug, h.day, str(h.opening_time) if h.opening_time else None,
                         str(h.closing_time) if h.closing_time else None, h.closed]
                        for h in apps.get_model("locations", "LocationOperatingHours").objects.order_by(
                            "location__path", "sort_order", "pk")],
            "문의 제출": submissions,
        }
        self.assertEqual(len(pages), data["pages"])
        self.assertEqual(len(images), data["images"])
        for snippet in data["snippets"]:
            self.assertTrue(observed[snippet], snippet)
        self.expect(observed)

    def test_L78_image_and_thumbnail_sizes(self):
        """78: 이미지 원본(media)과 이미 만든 썸네일 크기가 그대로 나온다.

        원본 파일의 실제 크기와 DB에 적힌 크기, 화면마다 나오는 그림(썸네일)의 이미지 제목·크기를 본다.
        예제 데이터에는 실제 파일 크기와 DB의 크기가 다른 이미지가 있다(원본 그대로 기록한다).
        """
        from django.conf import settings
        from wagtail.images import get_image_model

        Image = get_image_model()
        originals = {}
        for image in Image.objects.order_by("pk"):
            path = os.path.join(settings.MEDIA_ROOT, image.file.name)
            with PILImage.open(path) as f:
                originals[image.title] = {"파일": image.file.name, "실제 크기": list(f.size),
                                          "DB의 크기": [image.width, image.height]}
        screens = {}
        for url in support.page_urls():
            screens[url] = [[img.get("image", img.get("src")), img.get("width"), img.get("height")]
                            for img in self.screen(url).cached["all_images"]]
        self.expect({"원본": originals, "화면의 그림": screens})
