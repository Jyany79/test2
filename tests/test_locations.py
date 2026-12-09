"""keep.md 4절 매장 (46~49줄) — 영업시간과 영업 상태 문구가 보인다."""
import datetime as dt
import re
from urllib.parse import urlsplit

from django.apps import apps

from tests import support

OPEN_TEXT = "This location is currently open"
CLOSED_TEXT = "Sorry, this location is currently closed"

# 영업 상태를 볼 고정 시각(UTC). 2026-12-07은 월요일이다.
FIXED_TIMES = {
    "월 10:00": dt.datetime(2026, 12, 7, 10, 0),
    "월 23:30": dt.datetime(2026, 12, 7, 23, 30),
    "화 10:00": dt.datetime(2026, 12, 8, 10, 0),
    "수 10:00": dt.datetime(2026, 12, 9, 10, 0),
    "목 10:00": dt.datetime(2026, 12, 10, 10, 0),
    "금 10:00": dt.datetime(2026, 12, 11, 10, 0),
    "토 10:00": dt.datetime(2026, 12, 12, 10, 0),
    "일 10:00": dt.datetime(2026, 12, 13, 10, 0),
    "수 05:59": dt.datetime(2026, 12, 9, 5, 59),
    "수 06:00": dt.datetime(2026, 12, 9, 6, 0),
}


def location_urls():
    """매장 상세 화면 주소 6개(트리 순서)."""
    return [url for url in support.page_urls() if url.startswith("/locations/") and url != "/locations/"]


def section(lines, heading):
    """제목 줄 아래부터 다음 제목 줄 앞까지."""
    if "# " + heading not in lines:
        return None
    start = lines.index("# " + heading) + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("# ")), len(lines))
    return lines[start:end]


class LocationTests(support.BakeryTestCase):
    def test_L46_list(self):
        """46: 목록 `/locations/`: 매장 6개가 이름순으로 나오고, 매장마다 이미지, 이름, 주소, 위경도가 보인다."""
        data = {"count": 6, "order_by": "title"}
        LocationPage = apps.get_model("locations", "LocationPage")
        by_name = list(LocationPage.objects.live().order_by(data["order_by"]).values_list("title", flat=True))
        screen = self.screen("/locations/")
        lines = screen.main_lines()
        names = [line[2:] for line in lines[1:] if line.startswith("# ")]
        observed = {
            "응답": screen.status,
            "매장 이름": names,
            "글": lines,
            "링크": screen.main_links(),
            "이미지": screen.cached["main_images"],
        }
        self.assertEqual(names, by_name)
        self.assertEqual(len(names), data["count"])
        self.expect(observed)

    def test_L47_open_status__legacy_bug(self):
        """[원본 버그] 47: 상세 영업 상태 문구: 지금 요일·시각이 영업시간 안이면 "This location is currently open", 아니면 "Sorry, this location is currently closed".

        시각을 FIXED_TIMES로 고정해 본다. 원본 버그: 화요일·목요일은 영업시간 안이어도 늘 closed다
        (요일 코드가 TUES/THUR인데 비교하는 값은 TUE/THU — locations/models.py:189, choices.py:4·6).
        """
        data = {"open": OPEN_TEXT, "closed": CLOSED_TEXT, "times": FIXED_TIMES}
        observed = {}
        for url in location_urls():
            observed[url] = {}
            for label, when in data["times"].items():
                with support.frozen_time(when):
                    screen = self.screen(url, cache=False)
                status = [line for line in screen.main_lines() if line in (data["open"], data["closed"])]
                self.assertEqual(len(status), 1, (url, label))
                observed[url][label] = "open" if status[0] == data["open"] else "closed"
        # 시각 고정이 듣는지: 시각에 따라 open과 closed가 모두 나와야 한다
        self.assertEqual({v for times in observed.values() for v in times.values()}, {"open", "closed"})
        self.expect(observed)

    def test_L48_opening_hours(self):
        """48: 상세 영업시간: 요일마다 열고 닫는 시각, 휴무일이면 휴무 표시."""
        observed = {}
        for url in location_urls():
            hours = section(self.screen(url).main_lines(), "Opening hours")
            self.assertTrue(hours, url)
            observed[url] = hours
        self.expect(observed)

    def test_L49_address_body_map(self):
        """49: 상세 주소(줄바꿈 유지), 본문, Google 지도(위경도에 마커)."""
        observed = {}
        for url in location_urls():
            screen = self.screen(url)
            lines = screen.main_lines()
            maps = [urlsplit(n.attrs["src"]) for n in screen.root.find_all(
                lambda n: n.tag == "script" and "maps" in n.attrs.get("src", ""))]
            observed[url] = {
                "주소": section(lines, "Address"),
                "글 전체": lines,
                "지도 위경도": re.findall(r"lat:\s*(-?[\d.]+),\s*lng:\s*(-?[\d.]+)", screen.html),
                "지도 표시 이름": re.findall(r"title:\s*'([^']*)'", screen.html),
                "지도 스크립트": [m.netloc + m.path for m in maps],
            }
            self.assertTrue(observed[url]["지도 위경도"], url)
        self.expect(observed)
