"""특성 테스트 — 2022 원본(Wagtail 2.16 · Django 4.0)이 실제로 내던 값을 기대값으로 고정했다.

기대값은 `golden_legacy.json`(원본 서버에서 뽑은 것)이다. 올린 뒤에도 같은 값이 나와야 통과한다.
유지할 기능 8가지(메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · 외부 연동 API · 데이터)를 각각 지킨다.
"""
import json
import re
import shutil
import tempfile
from datetime import datetime as real_datetime
from pathlib import Path
from unittest import mock

from django.apps import apps
from django.core.management import call_command
from django.test import TestCase, override_settings

GOLDEN = json.loads((Path(__file__).parent / "golden_legacy.json").read_text(encoding="utf-8"))
_MEDIA = tempfile.mkdtemp(prefix="bakery-test-media-")


def tearDownModule():
    shutil.rmtree(_MEDIA, ignore_errors=True)


def text_of(html):
    html = re.sub(r"(?s)<(script|style).*?</\1>", "", html)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


@override_settings(MEDIA_ROOT=_MEDIA, ALLOWED_HOSTS=["*"])
class BakeryTestCase(TestCase):
    """공용: 시연 데이터(fixture)를 올린 DB."""

    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data", verbosity=0)

    def get(self, url, **kw):
        return self.client.get(url, HTTP_HOST="127.0.0.1:8000", **kw)


class MenuTests(BakeryTestCase):
    def test_top_menu_reaches_every_screen(self):
        r = self.get("/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        nav = re.search(r'(?s)<nav class="collapse navbar-collapse" id="main-navigation".*?</nav>', html).group(0)
        links = [list(x) for x in re.findall(r'href="([^"]+)"[^>]*>\s*([^<]+?)\s*<', nav)]
        self.assertEqual(links, GOLDEN["menu_links"])
        self.assertIn('href="/"', html)  # 홈(로고)
        for url, _ in links:
            self.assertEqual(self.get(url).status_code, 200, url)

    def test_hamburger_button_toggles_menu(self):
        html = self.get("/").content.decode()
        button = re.search(r'<button[^>]*class="navbar-toggle[^"]*"[^>]*>', html).group(0)
        # 단추의 대상(#main-navigation)이 실제로 있고, 켜는 속성이 붙어 있다
        self.assertRegex(button, r'data-(bs-)?toggle="collapse"')
        self.assertRegex(button, r'data-(bs-)?target="#main-navigation"')
        self.assertIn('id="main-navigation"', html)
        self.assertIn("navbar-collapse", html)


class BlogTests(BakeryTestCase):
    def test_post_order_is_newest_first(self):
        r = self.get("/blog/")
        self.assertEqual([p.title for p in r.context["posts"]], GOLDEN["blog_order"])
        shown = [t for t in GOLDEN["blog_order"] if t in r.content.decode().replace("&#x27;", "'").replace("&amp;", "&")]
        self.assertEqual(shown, GOLDEN["blog_order"])

    def test_tag_shows_only_its_posts(self):
        for slug, titles in GOLDEN["blog_tags"].items():
            r = self.get(f"/blog/tags/{slug}/")
            self.assertEqual(r.status_code, 200, slug)
            self.assertEqual([p.title for p in r.context["posts"]], titles, slug)

    def test_unknown_tag_redirects_to_index(self):
        r = self.get("/blog/tags/no-such-tag/")
        self.assertEqual(r.status_code, 302)


class BreadTests(BakeryTestCase):
    def test_each_bread_shows_origin_and_type(self):
        BreadPage = apps.get_model("breads", "BreadPage")
        self.assertEqual(BreadPage.objects.count(), len(GOLDEN["breads"]))
        for slug, (origin, kind) in GOLDEN["breads"].items():
            page = BreadPage.objects.get(slug=slug)
            html = self.get(page.url).content.decode()
            self.assertIn(origin, html, slug)
            self.assertIn(kind, html, slug)


class LocationTests(BakeryTestCase):
    def _freeze(self, when):
        import bakerydemo.locations.models as mod

        class Frozen(real_datetime):
            @classmethod
            def now(cls, tz=None):
                return when

        return mock.patch.object(mod, "datetime", Frozen)

    def test_hours_and_open_status(self):
        LocationPage = apps.get_model("locations", "LocationPage")
        moments = {
            "mon10": real_datetime(2026, 12, 14, 10, 0),
            "mon20": real_datetime(2026, 12, 14, 20, 0),
            "sun03": real_datetime(2026, 12, 20, 3, 0),
        }
        for slug, hours in GOLDEN["locations_hours"].items():
            page = LocationPage.objects.get(slug=slug)
            self.assertEqual([str(h) for h in page.operating_hours], hours, slug)
            for key, when in moments.items():
                with self._freeze(when):
                    t = text_of(self.get(page.url).content.decode())
                want_open, want_closed = GOLDEN["locations_open"][slug][key]
                self.assertEqual("currently open" in t, want_open, (slug, key))
                self.assertEqual("currently closed" in t, want_closed, (slug, key))
            body = text_of(self.get(page.url).content.decode())
            self.assertIn("Opening hours", body)


class SearchTests(BakeryTestCase):
    # 원본과 달라진 두 줄(의도한 변경): 2022 원본의 검색은 pk가 같은 다른 모델의 색인 항목도 집어서
    # 「baking」에 빵 Bammy(pk 42 — 이미지 「Baking Soda」와 pk 충돌), 「bread」에 빵 Bagel(pk 39 — 이미지
    # 「Rye Bread」와 pk 충돌)이 잘못 나왔다. 현행 판은 모델을 구분하므로 그 둘은 나오지 않는다.
    def test_search_finds_posts_breads_and_locations(self):
        for q, titles in GOLDEN["search"].items():
            r = self.get("/search/", data={"q": q})
            self.assertEqual(r.status_code, 200)
            self.assertEqual([p.title for p in r.context["search_results"]], titles, q)

    def test_search_page_lists_results(self):
        t = text_of(self.get("/search/", data={"q": "reykjavik"}).content.decode())
        self.assertIn("Reykjavik", t)


class ContactTests(BakeryTestCase):
    def test_sending_shows_thank_you(self):
        page_url = "/contact-us/"
        Submission = apps.get_model("wagtailforms", "FormSubmission")
        before = Submission.objects.count()  # 시연 데이터에 이미 1건이 있다
        self.assertEqual(self.get(page_url).status_code, 200)
        r = self.client.post(page_url, data={
            "subject": "Hi", "your_name": "Tester", "your_email": "t@example.com",
            "purpose": "Comment", "body": "Hello bakery",
        }, HTTP_HOST="127.0.0.1:8000", follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertIn("Thanks! We've received your message", text_of(r.content.decode()))
        self.assertEqual(Submission.objects.count(), before + 1)

    def test_missing_field_does_not_show_thanks(self):
        r = self.client.post("/contact-us/", data={"subject": "Hi"}, HTTP_HOST="127.0.0.1:8000", follow=True)
        self.assertNotIn("Thanks!", text_of(r.content.decode()))


class ApiTests(BakeryTestCase):
    def _paged(self, url):
        items, off, total = [], 0, None
        while total is None or off < total:
            r = self.get(url + ("&" if "?" in url else "?") + f"limit=20&offset={off}")
            self.assertEqual(r.status_code, 200)
            d = r.json()
            total = d["meta"]["total_count"]
            items += d["items"]
            off += 20
        return items

    def test_pages_list_names_and_values(self):
        self.assertEqual(self._paged("/api/v2/pages/"), GOLDEN["pages_list"])

    def test_pages_all_fields(self):
        self.assertEqual(self._paged("/api/v2/pages/?fields=*"), GOLDEN["pages_all_fields"])

    def test_page_detail(self):
        for pk, want in GOLDEN["page_detail"].items():
            self.assertEqual(self.get(f"/api/v2/pages/{pk}/").json(), want, pk)

    def test_images_list(self):
        self.assertEqual(self._paged("/api/v2/images/"), GOLDEN["images_list"])

    def test_documents_endpoint_answers(self):
        self.assertEqual(self.get("/api/v2/documents/").json()["meta"]["total_count"], GOLDEN["documents_total"])


class DataTests(BakeryTestCase):
    def test_fixture_pages_and_images_loaded(self):
        Page = apps.get_model("wagtailcore", "Page")
        Image = apps.get_model("wagtailimages", "Image")
        self.assertEqual(Page.objects.count(), 31)
        self.assertEqual(Image.objects.count(), 37)
