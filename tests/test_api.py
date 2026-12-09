"""keep.md 7절 외부 연동 API (64~74줄) — /api/v2/pages/ 응답의 항목 이름과 값이 그대로다.

API 응답은 화면이 아니라 외부 프로그램이 읽는 값이므로 JSON 전체를 원본과 비교한다.
"""
from tests import support

API = "/api/v2/"


class ApiTests(support.BakeryTestCase):
    def all_pages(self):
        first = self.get_json(API + "pages/?limit=20")["body"]
        second = self.get_json(API + "pages/?limit=20&offset=20")["body"]
        return first["items"] + second["items"]

    def test_L64_three_endpoints(self):
        """64: 엔드포인트 3개: `pages/`, `images/`, `documents/`."""
        data = {"endpoints": ["pages/", "images/", "documents/"]}
        observed = {}
        for endpoint in data["endpoints"]:
            got = self.get_json(API + endpoint)
            observed[endpoint] = [got["status"], sorted(got["body"].keys())]
            self.assertEqual(got["status"], 200, endpoint)
        self.expect(observed)

    def test_L65_pages_list(self):
        """65~67: pages 목록 응답 모양 `{"meta":{"total_count":30},"items":[…]}`.

        - 66: 항목마다 `id`, `title`, `meta`(`type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `locale`)
        - 67: `type` 값이 그대로다: `base.HomePage`, `breads.BreadPage`, `blog.BlogPage`, `locations.LocationPage` 등
        """
        data = {"total_count": 30, "item_keys": ["id", "meta", "title"],
                "meta_keys": ["detail_url", "first_published_at", "html_url", "locale", "slug", "type"],
                "types": ["base.HomePage", "breads.BreadPage", "blog.BlogPage", "locations.LocationPage"]}
        observed = {}
        for url in [API + "pages/", API + "pages/?limit=20", API + "pages/?limit=20&offset=20"]:
            observed[url] = self.get_json(url)
        body = observed[API + "pages/?limit=20"]["body"]
        self.assertEqual(body["meta"], {"total_count": data["total_count"]})
        items = self.all_pages()
        for item in items:
            self.assertEqual(sorted(item.keys()), data["item_keys"])
            self.assertEqual(sorted(item["meta"].keys()), data["meta_keys"])
        types = {item["meta"]["type"] for item in items}
        self.assertTrue(set(data["types"]) <= types, types)
        self.expect(observed)

    def test_L68_page_detail_meta(self):
        """68: pages 상세 `/pages/<id>/`의 `meta`에는 목록 항목에 더해 `show_in_menus`, `seo_title`, `search_description`, `alias_of`, `parent`가 있다."""
        data = {"extra_meta": ["alias_of", "parent", "search_description", "seo_title", "show_in_menus"]}
        observed = {}
        for item in self.all_pages():
            got = self.get_json("{}pages/{}/".format(API, item["id"]))
            observed[str(item["id"])] = got
            extra = set(got["body"]["meta"].keys()) - set(item["meta"].keys())
            self.assertTrue(set(data["extra_meta"]) <= extra, extra)
        self.expect(observed)

    def test_L69_fields_star_has_no_body_fields(self):
        """69: 모델에 `api_fields`가 없어 `fields=*`를 줘도 본문 필드는 나오지 않는다 (새 필드가 생겨도 응답이 바뀐다)."""
        data = {"urls": [API + "pages/?fields=*&limit=20", API + "pages/?fields=*&limit=20&offset=20",
                         API + "pages/62/?fields=*", API + "pages/34/?fields=*", API + "pages/65/?fields=*"],
                "not_in_response": ["body", "introduction"]}
        observed = {url: self.get_json(url) for url in data["urls"]}
        for url, got in observed.items():
            items = got["body"].get("items", [got["body"]])
            for item in items:
                for field in data["not_in_response"]:
                    self.assertNotIn(field, item, url)
        self.expect(observed)

    def test_L70_type_offset_limit_and_limit_error(self):
        """70: `?type=`, `?offset=`, `?limit=`가 동작하고, `limit`이 20을 넘으면 `"limit cannot be higher than 20"` 오류가 난다."""
        data = {"urls": [API + "pages/?type=breads.BreadPage", API + "pages/?type=blog.BlogPage&limit=3",
                         API + "pages/?type=locations.LocationPage&offset=4", API + "pages/?offset=25",
                         API + "pages/?limit=5", API + "pages/?limit=20", API + "pages/?limit=21",
                         API + "pages/?type=no.SuchPage"],
                "error": "limit cannot be higher than 20"}
        observed = {url: self.get_json(url) for url in data["urls"]}
        self.assertEqual(observed[API + "pages/?limit=21"]["body"], {"message": data["error"]})
        self.expect(observed)

    def test_L71_images_and_documents(self):
        """71: images는 37건, `meta`에 `type`, `detail_url`, `tags`, `download_url`. documents는 0건."""
        data = {"images": 37, "image_meta": ["detail_url", "download_url", "tags", "type"], "documents": 0}
        observed = {}
        for url in [API + "images/?limit=20", API + "images/?limit=20&offset=20", API + "documents/"]:
            observed[url] = self.get_json(url)
        first = observed[API + "images/?limit=20"]["body"]
        image_id = first["items"][0]["id"]
        observed["images/<첫 id>/"] = self.get_json("{}images/{}/".format(API, image_id))
        self.assertEqual(first["meta"]["total_count"], data["images"])
        self.assertEqual(sorted(first["items"][0]["meta"].keys()), data["image_meta"])
        self.assertEqual(observed[API + "documents/"]["body"]["meta"]["total_count"], data["documents"])
        self.expect(observed)

    def test_L72_api_root_is_404(self):
        """72: `/api/v2/` 자체는 404다."""
        data = {"status": 404}
        response = self.client.get(API)
        observed = {"응답": response.status_code}
        self.assertEqual(observed["응답"], data["status"])
        self.expect(observed)

    def test_L73_page_ids(self):
        """73: 페이지 id가 그대로다 (홈=60, 블로그 목록=61 …). id·slug·URL이 바뀌면 외부 연동이 깨진다."""
        data = {"ids": {60: "/", 61: "/blog/"}}
        observed = {str(item["id"]): [item["meta"]["type"], item["meta"]["slug"], item["meta"]["html_url"]]
                    for item in self.all_pages()}
        for page_id, path in data["ids"].items():
            self.assertTrue(observed[str(page_id)][2].endswith(path), observed[str(page_id)])
        find = self.client.get(API + "pages/find/", {"html_path": "/breads/"})
        observed["find ?html_path=/breads/"] = [find.status_code, find.get("Location")]
        self.expect(observed)

    def test_L74_urls_use_site_setting(self):
        """74: `detail_url`/`html_url`이 DB의 Site 설정(지금 `127.0.0.1:8000`)으로 만들어진다.

        원본에서는 html_url과 detail_url 모두 Site 설정으로 만들어진다(요청한 주소 testserver가 아니다).
        """
        data = {"site": "127.0.0.1:8000"}
        observed = {str(item["id"]): [item["meta"]["detail_url"], item["meta"]["html_url"]]
                    for item in self.all_pages()}
        for page_id, (detail_url, html_url) in observed.items():
            self.assertTrue(html_url.startswith("http://" + data["site"] + "/"), html_url)
            self.assertTrue(detail_url.startswith("http://" + data["site"] + "/api/v2/"), detail_url)
        self.expect(observed)
