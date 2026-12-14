# 문제 1 원인 분석 — 상품 목록이 상품 수에 비례해 느려진다

이 문서는 코드를 고치지 않고 읽기만 해서 만들었다. 근거는 `docs/request-1.md` · `docs/rules-1.md` ·
`notes/problems.md` · `harness/CONTRACT-1.md` 「문제 기록」의 측정값과, 직접 열어 본 코드(파일:줄)다.

## 1. 요청을 따라간 길

`/products/` → `catalog/urls.py:9` → `catalog/views.py:27` `product_list` → `templates/catalog/product_list.html` → `catalog/models.py` `Product`의 속성

| 단계 | 코드 | 하는 일 | 쿼리 |
|---|---|---|---|
| 뷰 | `catalog/views.py:29` | `Product.objects.filter(is_active=True).order_by("category__display_order", "name")` — **게으른 쿼리셋**. `select_related` · `prefetch_related` 없음 | (템플릿에서 실행) |
| 뷰 | `catalog/views.py:32-34` | `?category=`가 있으면 `get_object_or_404(Category, …)` | +1 (종류 선택 때만) |
| 뷰 | `catalog/views.py:37` · `9-13` | `category_nav()` — 종류별 판매 중 상품 수를 한 번에 센다 | +1 |
| 템플릿 | `product_list.html:5` | `{{ products\|length }}` — 쿼리셋을 한 번 가져와 결과를 담아 둔다(이후 `for`는 그 결과를 쓴다) | +1 (상품 목록) |
| 템플릿 | `product_list.html:20` | `{{ product.category.name }}` — 상품마다 종류를 따로 가져온다(`select_related` 없음) | 상품당 +1 |
| 템플릿 → 모델 | `product_list.html:23` → `models.py:52-57` `ingredient_names` | `self.ingredients.order_by("name")` — 상품마다 재료를 따로 가져온다 | 상품당 +1 |
| 템플릿 → 모델 | `product_list.html:24` → `models.py:60-63` `stock_total` | `self.stocks.filter(store__is_open=True).aggregate(Sum)` — 상품마다 재고 합을 따로 구한다 | 상품당 +1 |
| 템플릿 → 모델 | `product_list.html:27` → `models.py:66-72` `rating_summary` | `self.reviews.filter(is_hidden=False).aggregate(…)` — **한 줄에서 두 번 부른다**(`{% if product.rating_summary == '리뷰 없음' %}`와 `{{ product.rating_summary }}`). 속성은 결과를 기억하지 않아 부를 때마다 쿼리가 나간다 | 상품당 +2 |

그 밖에 쿼리가 나가지 않는 곳: 세션은 `signed_cookies`(`bakery/settings.py:31`)라 DB를 쓰지 않는다.
회원가 칸의 `member_price` 필터(`catalog/templatetags/member.py:14`)와 `won` 필터는 계산만 한다.

## 2. 왜 느린가 — 읽은 대로 계산한 쿼리 수 = 잰 숫자

원인: **N+1 쿼리.** 상품 한 줄을 그릴 때마다 종류 · 재료 · 재고 합 · 별점(두 번)을 각각 따로 물어서, 한 줄에 쿼리 5개가 나간다.
상품이 늘면 줄이 늘고 쿼리가 같은 비율로 늘며, 시간도 쿼리 수를 따라간다.

식: **쿼리 수 = 5 × 상품 수 + 고정 쿼리**, 고정은 종류 선택이 없으면 2(상품 목록 1 + `category_nav` 1), 종류를 고르면 3(+ 종류 조회 1).

| 화면 | 상품 수 | 읽은 대로 계산 | 잰 쿼리 수 | 같나 | 시간 중앙값(ms) | ms ÷ 상품 |
|---|---|---|---|---|---|---|
| `/products/?category=cake` | 20 | 5×20 + 3 = 103 | 103 | 같다 | 121.1 | 6.1 |
| `/products/?category=bread` | 120 | 5×120 + 3 = 603 | 603 | 같다 | 844.5 | 7.0 |
| `/products/` | 600 | 5×600 + 2 = 3,002 | 3,002 | 같다 | 4,117.5 | 6.9 |

세 화면 모두 계산이 잰 값과 정확히 맞는다 → 원인으로 본다. 상품 하나당 시간이 약 6~7ms로 거의 일정해서 시간도 상품 수에 비례한다(측정은 `harness/results/1/measure-repro.json`).

## 3. 어떻게 고칠까 — 두 방법

둘 다 쿼리 수를 상품 수와 무관한 상수(약 5~6개)로 만든다. 화면 값은 그대로여야 한다(R1~R7).
제약 1(페이지를 나누지 않는다) · 제약 2(결과를 저장해 두었다 보여 주지 않는다)가 있어 **페이지 나누기와 캐시는 쓸 수 없다.**

### 방법 A — 뷰에서 미리 가져오고, 모델 속성이 미리 가져온 값을 쓴다 (추천)

- `catalog/views.py:product_list`: `select_related("category")` · 재료 · (영업 매장) 재고 · (숨김 아닌) 리뷰를 `Prefetch(..., to_attr=...)`로 한 번에 가져온다. 상품 + 재료 + 재고 + 리뷰 4개와 `category_nav` 1개로 쿼리 약 5개(종류 선택 시 6개).
- `catalog/models.py`: `ingredient_names` · `stock_total` · `rating_summary`가 미리 가져온 값이 있으면 그것으로 계산하고, 없으면 지금처럼 쿼리한다(상품 상세는 미리 가져오지 않으므로 계속 지금 방식).
- 바꾸는 파일 2개: `catalog/views.py` · `catalog/models.py`. 템플릿은 그대로다.
- 장점: 3줄 규칙(R3 「외 N개」 · R4 합 · R5 반올림 `ROUND_HALF_UP`)을 계산하는 코드가 한 곳(모델)에 그대로 남는다. 템플릿이 안 바뀌어 `data-col` 칸 구조가 안 변한다. 요청마다 새로 가져오므로 R7(바로 반영)을 지킨다.
- 주의: `rating_summary`는 상세 화면도 쓰므로(`product_detail.html:21`) 모델을 바꾸면 상세 별점이 함께 영향을 받는다 → 테스트로 지킨다.

### 방법 B — 뷰에서 계산해 두고 템플릿이 그 값을 쓴다

- `catalog/views.py`: 재고 합 · 별점 합과 개수를 `Subquery`/`annotate`로 계산해 상품에 붙인다(여러 관계를 한 쿼리에서 `Sum`하면 행이 곱해져 값이 틀리므로 `Subquery`가 필요하다). 재료는 prefetch.
- `templates/catalog/product_list.html`: 속성 대신 붙인 값을 쓴다. 「외 N개」 · 「N.N (n)」 · 「품절」 문구 조립이 템플릿 또는 뷰로 옮겨 가 모델의 같은 규칙과 **복제**된다.
- 바꾸는 파일 2개: `catalog/views.py` · `templates/catalog/product_list.html`.
- 단점: 반올림(R5)과 3개 줄이기(R3)가 두 곳에 있어, 한쪽만 고치면 목록과 상세 별점이 어긋난다. 규칙 변경 때 두 곳을 같이 고쳐야 한다.

### 견줌

| 기준 | 방법 A | 방법 B |
|---|---|---|
| 바꾸는 파일 수 | 2 (`views.py` · `models.py`) | 2 (`views.py` · `product_list.html`) |
| 쿼리 수 | 상수 약 5~6 | 상수 약 5~6 |
| 규칙 계산 위치 | 모델 한 곳 그대로 | 모델 + 뷰/템플릿 두 곳(복제) |
| 상세 화면 영향 | 있음(`rating_summary` 공유) — 테스트로 지킨다 | 없음 |
| 위험 | 미리 가져온 값이 없을 때의 대체 경로 | `Subquery` 값이 규칙과 어긋날 위험, 규칙 복제 |

**추천: 방법 A.** 파일 수는 같지만(2개) 규칙을 계산하는 코드가 한 곳에 남아 화면 값이 그대로일 가능성이 가장 크다. 대가는 상세 별점이 함께 영향을 받는다는 점이고, 이는 테스트로 지킨다.
(요청이 「바꾸는 파일이 적은 쪽」이었으나 두 방법의 파일 수가 같아 규칙 중복이 없는 쪽을 골랐다.)

## 4. 영향 범위

| 구분 | 내용 | 근거 |
|---|---|---|
| 바꿀 파일 (방법 A) | `catalog/views.py` · `catalog/models.py` | 위 표 |
| 건드리지 않을 파일 | `templates/catalog/product_list.html` · `templates/catalog/product_detail.html` · `catalog/shop_views.py` · `catalog/templatetags/` · `catalog/context_processors.py` · `catalog/urls.py` · `reservations/` · `bakery/settings.py` · `catalog/seeding.py` · `bakery/diagnostics.py` | 템플릿은 속성 이름을 그대로 쓰므로 안 바뀐다. 나머지는 이번 원인과 무관하다 |
| 함께 영향받는 화면 | ① 상품 상세의 리뷰 머리 별점(`product_detail.html:21` → `rating_summary`) ② 상품 목록의 같은 줄에 있는 회원가 칸(`product_list.html:22`) — 같은 쿼리셋을 읽지만 가격 값은 안 바뀐다 | `models.py:66` 공용 속성, `product_list.html:22` |
| 영향 없음을 확인한 곳 | 홈(`views.py:16-24`, `category_nav` 호출만 · 바꾸지 않는 부분), 예약 화면(`reservations/views.py:21`은 `select_related("category")`만 쓰고 `ingredient_names` · `stock_total` · `rating_summary`를 쓰지 않는다), 장바구니 · 주문(`shop_views.py:62,82` `in_bulk`) | 속성 사용처를 앱 전체에서 검색(`product_list.html:23,24,27` · `product_detail.html:21`뿐) |

`ingredient_names` · `stock_total`은 목록 템플릿에서만 쓰고, `rating_summary`는 목록과 상세 두 곳에서 쓴다.

### 영향을 받는 기능 (화면의 말로)

- 상품 목록의 주요 재료 칸 — 가나다순 3개, 더 있으면 「외 N개」 (R3)
- 상품 목록의 재고 칸 — 영업 매장만 더하고 0이면 「품절」 (R4)
- 상품 목록의 별점 칸 — 숨김 리뷰를 뺀 평균 · 리뷰 수, 없으면 「리뷰 없음」 (R5)
- 상품 상세의 리뷰 머리에 보이는 별점 (R5) — **목록을 고치는데 상세가 함께 영향을 받는 기능**
- 상품 목록에 보이는 상품과 나열 순서 — 판매 중지 숨김 · 종류 순서 → 상품명순 (R1 · R2)
- 상품 목록에서 상품명을 눌러 상세로 가는 링크 (R6)
- 재고 · 리뷰를 바꾼 뒤 새로 고치면 바로 바뀐 값이 보이는 것 (R7)
- 상품 목록의 종류 칸 · 종류 필터(`?category=`) · 목록 머리의 상품 수 — 「지킬 기능」 표에 없는 **새 기능**

### 체크리스트 점검

`notes/keep-1.md`에는 지금 예시 한 줄(재고 없으면 「품절」)뿐이다. 위 기능 중 **상품 상세의 별점**, **상품 목록의 종류 칸 · 종류 필터 · 상품 수 표시**는 지킬 기능 표(R1~R7)에 없으므로 체크리스트에 ★로 더해 테스트로 지켜야 한다.
경계가 있는 기능은 경계의 양쪽을 적는다: 재료 3개와 4개(R3), 영업 매장 재고 0 대 휴업 매장에만 재고(R4), 숨김 리뷰만 있는 상품(R5), 4.25 → 4.3 반올림(R5).

## 4-1. 바꿀 파일의 근거 — 그 코드를 쓰는 곳을 검색한 결과

「왜 이 두 파일인가」를 코드를 부르는 곳 · 쓰는 곳 검색으로 보인다(검색은 앱 폴더 전체의 `.py` · `.html`).

### 검색 1 — `product_list` (뷰 함수와 주소 이름)

| 찾은 곳 | 내용 | 이번 변경과의 관계 |
|---|---|---|
| `catalog/views.py:27` | 함수 정의 — 쿼리셋을 만드는 `:29`가 여기 있다 | **바꾼다**(미리 가져오기를 여기서 한다) |
| `catalog/urls.py:9` | `path("products/", views.product_list, …)` — 주소와 함수를 잇는다 | 함수 이름 · 위치가 그대로라 안 바꾼다 |
| `base.html:54` · `home.html:11,13` · `order_complete.html:20` · `product_detail.html:5` · `product_list.html:7,9` | `{% url 'catalog:product_list' %}` — 링크 주소만 만든다 | 함수 안의 쿼리와 무관 |

쿼리셋을 만드는 곳이 `views.py:29` 하나뿐이라, 미리 가져오는 일은 여기서만 할 수 있다.

### 검색 2 — `ingredient_names` · `stock_total` · `rating_summary` (모델 속성)

| 속성 | 정의 | 쓰는 곳 (검색 결과 전부) | 속성 안에서 쿼리를 내는 줄 |
|---|---|---|---|
| `ingredient_names` | `models.py:52` | `product_list.html:23` | `models.py:54` `self.ingredients.order_by("name")` |
| `stock_total` | `models.py:60` | `product_list.html:24` | `models.py:62` `self.stocks.filter(store__is_open=True).aggregate(…)` |
| `rating_summary` | `models.py:66` | `product_list.html:27` · **`product_detail.html:21`** | `models.py:68` `self.reviews.filter(is_hidden=False).aggregate(…)` |

- `.py` 파일에서 이 세 속성을 부르는 곳은 정의 말고 없다(뷰 · 시험 도구 · `reservations/` 모두).
- 쿼리를 내는 줄이 모델 속성 안에 있다. 이 줄들은 `order_by` · `filter` · `aggregate`로 매번 새 쿼리를 내므로, 뷰가 재료 · 재고 · 리뷰를 미리 가져와도 속성이 그 값을 읽도록 고치지 않으면 쿼리가 줄지 않는다 → **`models.py`를 바꾼다.**
- 속성은 값을 대입할 수 없는 속성이라, 같은 이름으로 `annotate`해 뷰에서 덮어쓸 수 없다. 다른 이름으로 붙이면 템플릿이 그 이름을 읽게 바꿔야 한다(방법 B).
- `rating_summary`는 `product_detail.html:21`에서도 쓰므로, 모델을 바꾸면 **상품 상세의 별점이 함께 영향을 받는다**(미리 가져온 값이 없는 상세에서는 지금처럼 쿼리하는 대체 경로가 필요하다).

### 검색 3 — 같은 관계를 읽는 다른 코드(`.ingredients` · `.stocks` · `.reviews` · `.category` · `select_related`)

| 찾은 곳 | 내용 | 이번 변경과의 관계 |
|---|---|---|
| `catalog/shop_views.py:24-26` | 상품 상세용으로 재료 · 재고 · 리뷰를 뷰가 직접 쿼리 | 속성을 쓰지 않으므로 안 바뀐다 |
| `product_list.html:20` | `product.category.name` — 종류를 줄마다 쿼리(원인 1/5) | 뷰의 `select_related("category")`로 해결 → 템플릿은 그대로 |
| `reservations/views.py:21` | `Product`를 `select_related("category")`로 읽음 | 위 속성 셋을 쓰지 않으므로 안 바뀐다 |
| `catalog/seeding.py` · `catalog/tests/factories.py:48` | 데이터를 만들 때 관계를 쓴다 | 속성과 무관(수정 금지 파일) |

### 결론

- `catalog/views.py` — 미리 가져오기를 할 수 있는 곳이 여기 하나뿐이다.
- `catalog/models.py` — 쿼리를 내는 줄이 속성 안이라 속성이 미리 가져온 값을 읽어야 한다.
- 이 두 파일 밖(템플릿 · `shop_views.py` · `reservations/`)은 위 검색에서 바꿀 이유가 나오지 않았다.

참고: 검색에서 `harness/problems/p1_product_list.py` 등이 함께 나왔지만 검증 도구가 쓰는 설정이므로 이 근거로 쓰지 않았다.

## 5. 직접 확인하지 못한 것 (추측)

- 방법 A의 쿼리 수 「약 5~6개」는 코드 구조에서 센 값이다. 고친 뒤 `check.py 1 --label after`로 확인한다.
- `harness/problems/p1_product_list.py`는 읽지 않았다(검증 도구).
