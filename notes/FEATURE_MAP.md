# 기능 · 코드 · 테스트 매핑

고친 파일에서 다시 돌릴 테스트를 바로 찾기 위한 표다. 한 행 = 기능 하나.

- 코드 칸: `파일:함수`. 모든 화면이 실행하는 코드(예: `catalog/context_processors.py`, `templates/base.html`)는 「공용」을 붙인다 — 공용이 바뀌면 테스트를 전부 돌린다.
- 테스트 칸: `테스트 ID → 테스트 이름`을 ` · `로 잇는다. 테스트 전 기능은 비워 둔다(ID 검사가 건너뛴다).
- 문제 1 테스트는 baseline-1 커밋에 묶여 있어 파일 안에 ID 주석이 없다. ID는 이 표에만 있다.
- 선별: 바뀐 파일을 코드 칸에서 찾아 그 기능의 테스트만 먼저 돌린다. 표에 없거나 「공용」이면 전부 돌린다. 끝에는 늘 `check.py all`.
- ID: `F-{DOMAIN}-{NNN}` · `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` (CLAUDE.md 「이름 규칙」).

| 기능 ID | 기능 | 코드(파일:함수) | 테스트(ID → 이름) | 검증 기준 번호 |
|---|---|---|---|---|
| F-CATALOG-001 | 판매 중인 상품만 목록에 보인다 | catalog/views.py:product_list | T-CATALOG-001-FUNC-001 → test_r1_only_active_products | R1 |
| F-CATALOG-002 | 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다 | catalog/views.py:product_list | T-CATALOG-002-FUNC-001 → test_r2_category_order_then_name | R2 |
| F-CATALOG-003 | 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다 | catalog/models.py:Product.ingredient_names | T-CATALOG-003-FUNC-001 → test_r3_three_ingredients_all_shown · T-CATALOG-003-FUNC-002 → test_r3_four_ingredients_cut_to_three · T-CATALOG-003-FUNC-003 → test_r3_five_ingredients_sorted · T-CATALOG-003-FUNC-004 → test_r3_ingredients_not_mixed_between_products | R3 |
| F-CATALOG-004 | 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다 | catalog/models.py:Product.stock_total | T-CATALOG-004-FUNC-001 → test_r4_stock_only_open_stores · T-CATALOG-004-FUNC-002 → test_r4_only_closed_store_is_soldout · T-CATALOG-004-FUNC-003 → test_r4_zero_and_one_boundary · T-CATALOG-004-FUNC-004 → test_r4_stock_not_mixed_between_products | R4 |
| F-CATALOG-005 | 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다 | catalog/models.py:Product.rating_summary | T-CATALOG-005-FUNC-001 → test_r5_average_without_hidden_rounds_half_up · T-CATALOG-005-FUNC-002 → test_r5_rounds_down_below_half · T-CATALOG-005-FUNC-003 → test_r5_no_review_and_hidden_only · T-CATALOG-005-FUNC-004 → test_r5_single_review · T-CATALOG-005-FUNC-005 → test_r5_rating_not_mixed_between_products | R5 |
| F-CATALOG-006 | 상품명을 누르면 그 상품의 상세 화면으로 간다 | catalog/views.py:product_list | T-CATALOG-006-FUNC-001 → test_r6_name_links_to_detail | R6 |
| F-CATALOG-007 | 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다 | catalog/views.py:product_list | T-CATALOG-007-FUNC-001 → test_r7_stock_change_shows_next_request · T-CATALOG-007-FUNC-002 → test_r7_review_change_shows_next_request | R7 |
| F-CATALOG-008 | 상품 상세의 별점도 목록과 같게 보인다 | catalog/models.py:Product.rating_summary | T-CATALOG-008-FUNC-001 → test_c1_detail_rating_matches_list | C1 |
| F-CATALOG-009 | 상품 목록의 종류 칸에 상품의 종류가 보인다 | catalog/views.py:product_list | T-CATALOG-009-FUNC-001 → test_c2_category_column | C2 |
| F-CATALOG-010 | 종류 필터를 고르면 그 종류의 판매 중 상품만 보이고, 목록 머리의 상품 수가 보이는 줄 수와 같다 | catalog/views.py:product_list | T-CATALOG-010-FUNC-001 → test_c3_category_filter_and_row_count | C3 |
| F-CATALOG-011 | 목록을 여는 쿼리 수가 상품 수와 무관하다 | catalog/views.py:product_list · catalog/models.py:Product.ingredient_names · catalog/models.py:Product.stock_total · catalog/models.py:Product.rating_summary | T-CATALOG-011-PERF-001 → test_g1_query_count_independent_of_product_count | G1 |
| F-PRICING-001 | 일반 등급에는 모든 화면에서 정가가 보이고, 헤더 배너가 없다 | catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · templates/partials/header_extra.html (공용) | | P1 |
| F-PRICING-002 | 골드 회원가는 할인율만큼 깎고 10원 미만을 버린 값이다 | catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · catalog/templatetags/member.py:member_price | | P2 |
| F-PRICING-003 | 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 | catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create | | P3 |
| F-PRICING-004 | 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다 | templates/partials/header_extra.html (공용) · catalog/templatetags/member.py | | P4 |
| F-PRICING-005 | 장바구니 단가도 상세 화면의 회원가와 같다 | catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create | | C1 |
| F-PRICING-006 | 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다 | catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · catalog/templatetags/member.py:member_price · templates/partials/header_extra.html (공용) | | G1 |
| F-PRICING-007 | 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다 | catalog/shop_views.py · catalog/templatetags/member.py · templates/partials/header_extra.html (공용) | | G2 |
| F-PICKUP-001 | 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다 | reservations/views.py:reservation_new (저장 · 알림 78~84줄) | | OK |
| F-PICKUP-002 | 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다 | reservations/views.py:reservation_new (54~59줄) | | RP2 |
| F-PICKUP-003 | 픽업은 지금부터 2시간 뒤부터 받는다 | reservations/views.py:reservation_new (60~61줄) | | RP3 |
| F-PICKUP-004 | 픽업 날짜는 오늘부터 7일 이내만 받는다 | reservations/views.py:reservation_new (49~50줄) | | RP4 |
| F-PICKUP-005 | 한 번에 1~10개만 받는다 | reservations/views.py:reservation_new (47~48줄) | | RP5 |
| F-PICKUP-006 | 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다 | reservations/views.py:reservation_new (63~70줄) | | RP6 |
| F-PICKUP-007 | 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 보인다 | reservations/views.py:reservation_new (47~70줄 elif 체인) | | PRIO |
| F-PICKUP-008 | 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다 | reservations/views.py:reservation_new (51~52줄) | | C1 |
| F-PICKUP-009 | 하루 한도는 시각이 달라도 그날 합계로 센다 | reservations/views.py:reservation_new (63~70줄) | | C2 |
