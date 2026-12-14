"""문제 1 상품 목록 — 지킬 기능(회귀 테스트). 고치기 전후 모두 통과해야 한다.

맞다고 볼 값은 업무 규칙(docs/rules-1.md)과 체크리스트의 정답 데이터셋(notes/keep-1.md)으로 계산한 값이다.
지금 화면 값을 베끼지 않았다. 화면에 보이는 글자(표의 칸 · 숫자)로 확인하고 쿼리 모양 · 함수 이름은 보지 않는다.
테스트 이름의 첫 토막(r1 · c1 …)이 검증 기준(harness/CONTRACT-1.md)의 번호다.
"""

import re

from django.test import TestCase

from catalog.models import Review, Stock
from catalog.tests.factories import make_category, make_product, make_store
from catalog.tests.pages import by_name, names, read_rows

DETAIL_RATING = re.compile(r"<h2>리뷰\s*<span[^>]*>(.*?)</span>", re.S)
ROW_COUNT = re.compile(r'id="row-count">\s*(.*?)\s*</span>', re.S)


class ProductListFeatures(TestCase):
    def rows(self, url="/products/"):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, f"{url} 응답 {response.status_code}(200이어야 한다)")
        return read_rows(response.content)

    def detail_rating(self, slug):
        html = self.client.get(f"/products/{slug}/").content.decode("utf-8")
        found = DETAIL_RATING.search(html)
        return " ".join(found.group(1).split()) if found else None

    # ---- R1 -------------------------------------------------------------------------------------------------

    # 기능: 판매 중인 상품만 목록에 보인다
    def test_r1_only_active_products(self):
        cake = make_category("케이크", "cake", 1)
        active = ["가 케이크", "나 케이크", "다 케이크", "라 케이크", "마 케이크"]
        for name in active:
            make_product(name, cake)
        make_product("판매중지 케이크", cake, is_active=False)
        shown = names(self.rows())
        self.assertEqual(len(shown), 5, f"판매 중 5개 + 판매 중지 1개 → 목록 {len(shown)}줄(5줄이어야 한다)")
        self.assertNotIn("판매중지 케이크", shown, "판매 중지 상품이 목록에 보인다")

    # ---- R2 -------------------------------------------------------------------------------------------------

    # 기능: 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다
    def test_r2_category_order_then_name(self):
        # 등록 순서 · 종류 이름순 · 상품명순과 모두 다르게 만든다(식빵이 이름순으로는 먼저, 쿠키가 상품명순으로는 먼저)
        bread = make_category("식빵", "bread", 2)
        cake = make_category("케이크", "cake", 1)
        cookie = make_category("쿠키", "cookie", 3)
        make_product("우유 식빵", bread)
        make_product("호두 롤", cake)
        make_product("가 쿠키", cookie)
        make_product("녹차 롤", cake)
        shown = names(self.rows())
        self.assertEqual(shown, ["녹차 롤", "호두 롤", "우유 식빵", "가 쿠키"], f"나열 순서 {shown}")

    # ---- R3 -------------------------------------------------------------------------------------------------

    # 기능: 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_three_ingredients_all_shown(self):
        cake = make_category("케이크", "cake", 1)
        make_product("재료3 상품", cake, ingredients=["호두", "달걀", "버터"])  # 가나다순과 다르게 넣는다
        got = by_name(self.rows())["재료3 상품"]["ingredients"]
        self.assertEqual(got, "달걀, 버터, 호두", f"재료 3개 → 「{got}」(3개 모두 가나다순이어야 한다)")

    # 기능: 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_four_ingredients_cut_to_three(self):
        cake = make_category("케이크", "cake", 1)
        make_product("재료4 상품", cake, ingredients=["호두", "버터", "밀가루", "설탕"])
        got = by_name(self.rows())["재료4 상품"]["ingredients"]
        self.assertEqual(got, "밀가루, 버터, 설탕 외 1개", f"재료 4개 → 「{got}」(3개 + 「외 1개」여야 한다)")

    # 기능: 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_five_ingredients_sorted(self):
        cake = make_category("케이크", "cake", 1)
        make_product("재료5 상품", cake, ingredients=["호두", "버터", "밀가루", "설탕", "달걀"])
        got = by_name(self.rows())["재료5 상품"]["ingredients"]
        self.assertEqual(got, "달걀, 밀가루, 버터 외 2개", f"재료 5개 → 「{got}」(가나다순 3개 + 「외 2개」여야 한다)")

    # 기능: 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_ingredients_not_mixed_between_products(self):
        cake = make_category("케이크", "cake", 1)
        make_product("가 상품", cake, ingredients=["호두", "달걀"])
        make_product("나 상품", cake, ingredients=["설탕", "버터", "밀가루", "소금"])
        rows = by_name(self.rows())
        self.assertEqual(rows["가 상품"]["ingredients"], "달걀, 호두", f"가 상품 재료 「{rows['가 상품']['ingredients']}」")
        self.assertEqual(
            rows["나 상품"]["ingredients"], "밀가루, 버터, 설탕 외 1개", f"나 상품 재료 「{rows['나 상품']['ingredients']}」"
        )

    # ---- R4 -------------------------------------------------------------------------------------------------

    # 기능: 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_stock_only_open_stores(self):
        cake = make_category("케이크", "cake", 1)
        main, gangnam, suwon = make_store("본점"), make_store("강남점"), make_store("수원점", is_open=False)
        # 리뷰도 함께 둔다(재고 합과 리뷰를 한꺼번에 읽을 때 합이 부풀려지는 실수를 잡으려고)
        make_product("재고 상품", cake, stocks=[(main, 3), (gangnam, 4), (suwon, 10)], reviews=[4, 5, 3])
        got = by_name(self.rows())["재고 상품"]["stock"]
        self.assertEqual(got, "7개", f"영업 매장 3개 + 4개, 휴업 매장 10개 → 「{got}」(「7개」여야 한다)")

    # 기능: 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_only_closed_store_is_soldout(self):
        cake = make_category("케이크", "cake", 1)
        suwon = make_store("수원점", is_open=False)
        make_product("휴업재고 상품", cake, stocks=[(suwon, 5)])
        got = by_name(self.rows())["휴업재고 상품"]["stock"]
        self.assertEqual(got, "품절", f"휴업 매장에만 재고 5개 → 「{got}」(「품절」이어야 한다)")

    # 기능: 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_zero_and_one_boundary(self):
        cake = make_category("케이크", "cake", 1)
        main = make_store("본점")
        make_product("가 재고0", cake, stocks=[(main, 0)])
        make_product("나 재고1", cake, stocks=[(main, 1)])
        make_product("다 재고행없음", cake)
        rows = by_name(self.rows())
        self.assertEqual(rows["가 재고0"]["stock"], "품절", f"영업 매장 재고 0개 → 「{rows['가 재고0']['stock']}」(「품절」이어야 한다)")
        self.assertEqual(rows["나 재고1"]["stock"], "1개", f"영업 매장 재고 1개 → 「{rows['나 재고1']['stock']}」(「1개」여야 한다)")
        self.assertEqual(
            rows["다 재고행없음"]["stock"], "품절", f"재고 기록 없음 → 「{rows['다 재고행없음']['stock']}」(합이 0이므로 「품절」이어야 한다)"
        )

    # 기능: 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_stock_not_mixed_between_products(self):
        cake = make_category("케이크", "cake", 1)
        main, gangnam = make_store("본점"), make_store("강남점")
        make_product("가 상품", cake, stocks=[(main, 2)])
        make_product("나 상품", cake, stocks=[(main, 6), (gangnam, 1)])
        rows = by_name(self.rows())
        self.assertEqual(rows["가 상품"]["stock"], "2개", f"가 상품 재고 「{rows['가 상품']['stock']}」(「2개」여야 한다)")
        self.assertEqual(rows["나 상품"]["stock"], "7개", f"나 상품 재고 「{rows['나 상품']['stock']}」(「7개」여야 한다)")

    # ---- R5 -------------------------------------------------------------------------------------------------

    # 기능: 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_average_without_hidden_rounds_half_up(self):
        cake = make_category("케이크", "cake", 1)
        main = make_store("본점")
        # 보이는 4 · 4 · 5 · 4 → 평균 17 ÷ 4 = 4.25 → 소수 둘째 자리 반올림 4.3, 숨김 1점은 뺀다. 재고도 함께 둔다.
        make_product("별점 상품", cake, stocks=[(main, 3)], reviews=[4, 4, 5, 4, (1, True)])
        got = by_name(self.rows())["별점 상품"]["rating"]
        self.assertEqual(got, "4.3 (4)", f"보이는 리뷰 4 · 4 · 5 · 4점 + 숨김 1점 → 「{got}」(「4.3 (4)」여야 한다)")

    # 기능: 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_rounds_down_below_half(self):
        cake = make_category("케이크", "cake", 1)
        # 5 + 4 × 6 = 29, 29 ÷ 7 = 4.142… → 4.1 (올림이 아니라 반올림이다)
        make_product("내림 상품", cake, reviews=[5, 4, 4, 4, 4, 4, 4])
        got = by_name(self.rows())["내림 상품"]["rating"]
        self.assertEqual(got, "4.1 (7)", f"리뷰 5 · 4 × 6점 → 「{got}」(「4.1 (7)」이어야 한다)")

    # 기능: 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_no_review_and_hidden_only(self):
        cake = make_category("케이크", "cake", 1)
        make_product("가 리뷰0", cake)
        make_product("나 숨김만", cake, reviews=[(1, True), (2, True)])
        rows = by_name(self.rows())
        self.assertEqual(rows["가 리뷰0"]["rating"], "리뷰 없음", f"리뷰 0개 → 「{rows['가 리뷰0']['rating']}」(「리뷰 없음」이어야 한다)")
        self.assertEqual(
            rows["나 숨김만"]["rating"], "리뷰 없음", f"숨김 리뷰만 2개 → 「{rows['나 숨김만']['rating']}」(「리뷰 없음」이어야 한다)"
        )

    # 기능: 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_single_review(self):
        cake = make_category("케이크", "cake", 1)
        make_product("리뷰1 상품", cake, reviews=[5])
        got = by_name(self.rows())["리뷰1 상품"]["rating"]
        self.assertEqual(got, "5.0 (1)", f"리뷰 1개(5점) → 「{got}」(「5.0 (1)」이어야 한다)")

    # 기능: 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_rating_not_mixed_between_products(self):
        cake = make_category("케이크", "cake", 1)
        make_product("가 상품", cake, reviews=[4, 4, 5, 4, (1, True)])
        make_product("나 상품", cake)
        make_product("다 상품", cake, reviews=[5])
        rows = by_name(self.rows())
        want = {"가 상품": "4.3 (4)", "나 상품": "리뷰 없음", "다 상품": "5.0 (1)"}
        got = {name: rows[name]["rating"] for name in want}
        self.assertEqual(got, want, f"상품별 별점 {got}")

    # ---- R6 -------------------------------------------------------------------------------------------------

    # 기능: 상품명을 누르면 그 상품의 상세 화면으로 간다
    def test_r6_name_links_to_detail(self):
        cake = make_category("케이크", "cake", 1)
        make_product("가 케이크", cake, slug="cake-001")
        make_product("나 케이크", cake, slug="cake-002")
        rows = by_name(self.rows())
        self.assertEqual(rows["가 케이크"]["href"], "/products/cake-001/", f"가 케이크 링크 {rows['가 케이크']['href']}")
        self.assertEqual(rows["나 케이크"]["href"], "/products/cake-002/", f"나 케이크 링크 {rows['나 케이크']['href']}")
        response = self.client.get(rows["나 케이크"]["href"])
        self.assertEqual(response.status_code, 200, f"상세 화면 응답 {response.status_code}(200이어야 한다)")
        self.assertContains(response, "나 케이크")

    # ---- R7 -------------------------------------------------------------------------------------------------

    # 기능: 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_stock_change_shows_next_request(self):
        cake = make_category("케이크", "cake", 1)
        main, gangnam = make_store("본점"), make_store("강남점")
        product = make_product("재고 상품", cake, stocks=[(main, 3), (gangnam, 4)])
        before = by_name(self.rows())["재고 상품"]["stock"]
        self.assertEqual(before, "7개", f"처음 재고(3 + 4) 「{before}」(「7개」여야 한다)")
        Stock.objects.filter(product=product, store=main).update(quantity=8)
        after = by_name(self.rows())["재고 상품"]["stock"]
        self.assertEqual(after, "12개", f"본점 재고 3 → 8로 바꾼 뒤 새로 고침 → 「{after}」(「12개」여야 한다)")

    # 기능: 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_review_change_shows_next_request(self):
        cake = make_category("케이크", "cake", 1)
        product = make_product("리뷰 상품", cake, reviews=[4])
        before = by_name(self.rows())["리뷰 상품"]["rating"]
        self.assertEqual(before, "4.0 (1)", f"처음 별점 「{before}」(「4.0 (1)」이어야 한다)")
        Review.objects.create(product=product, rating=5)  # (4 + 5) ÷ 2 = 4.5
        after = by_name(self.rows())["리뷰 상품"]["rating"]
        self.assertEqual(after, "4.5 (2)", f"리뷰 5점을 더한 뒤 새로 고침 → 「{after}」(「4.5 (2)」여야 한다)")

    # ---- C1 · C2 · C3 (원인 분석의 「영향 범위」에서 더한 기능) ------------------------------------------------

    # 기능: 상품 상세의 별점도 목록과 같게 보인다
    def test_c1_detail_rating_matches_list(self):
        cake = make_category("케이크", "cake", 1)
        main = make_store("본점")
        make_product("가 상품", cake, slug="rated", stocks=[(main, 3)], reviews=[4, 4, 5, 4, (1, True)])
        make_product("나 상품", cake, slug="none")
        make_product("다 상품", cake, slug="single", reviews=[5])
        make_product("라 상품", cake, slug="hidden", reviews=[(2, True)])
        want = {"rated": "4.3 (4)", "none": "리뷰 없음", "single": "5.0 (1)", "hidden": "리뷰 없음"}
        got = {slug: self.detail_rating(slug) for slug in want}
        self.assertEqual(got, want, f"상세 화면의 별점 {got}")

    # 기능: 상품 목록의 종류 칸에 상품의 종류가 보인다
    def test_c2_category_column(self):
        bread = make_category("식빵", "bread", 2)
        cake = make_category("케이크", "cake", 1)
        make_product("우유 식빵", bread)
        make_product("호두 롤", cake)
        rows = by_name(self.rows())
        self.assertEqual(rows["우유 식빵"]["category"], "식빵", f"우유 식빵의 종류 「{rows['우유 식빵']['category']}」")
        self.assertEqual(rows["호두 롤"]["category"], "케이크", f"호두 롤의 종류 「{rows['호두 롤']['category']}」")

    # 기능: 종류 필터를 고르면 그 종류의 판매 중 상품만 보이고, 목록 머리의 상품 수가 보이는 줄 수와 같다
    def test_c3_category_filter_and_row_count(self):
        cake = make_category("케이크", "cake", 1)
        bread = make_category("식빵", "bread", 2)
        make_product("호두 롤", cake)
        make_product("녹차 롤", cake)
        make_product("판매중지 롤", cake, is_active=False)
        for name in ["가 식빵", "나 식빵", "다 식빵"]:
            make_product(name, bread)
        expected = {
            "/products/": (5, "5개"),
            "/products/?category=cake": (2, "2개"),
            "/products/?category=bread": (3, "3개"),
        }
        for url, (lines, count) in expected.items():
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                rows = read_rows(response.content)
                found = ROW_COUNT.search(response.content.decode("utf-8"))
                head = found.group(1) if found else None
                self.assertEqual(len(rows), lines, f"{url} → {len(rows)}줄({lines}줄이어야 한다)")
                self.assertEqual(head, count, f"{url} 머리의 상품 수 「{head}」(「{count}」여야 한다)")
        cake_only = names(self.rows("/products/?category=cake"))
        self.assertEqual(cake_only, ["녹차 롤", "호두 롤"], f"케이크 필터 목록 {cake_only}")
        self.assertEqual(self.client.get("/products/?category=nothing").status_code, 404, "없는 종류는 404여야 한다")
